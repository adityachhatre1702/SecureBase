import hashlib
import json
from io import BytesIO
from itertools import islice

from django.conf import settings
from django.core.cache import cache
from django.db import transaction
from django.http import FileResponse, Http404, JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST

from .models import Contract, FileSecurityScan
from .services.document_type_detector import DocumentTypeDetector
from .services.file_validator import validation_error
from .services.malware_scanner import MalwareScanner
from .services.pdf_policy_checker import PDFPolicyChecker


TYPE_LABELS = {
    'NDA': 'Non-Disclosure Agreement',
    'MSA': 'Master Service Agreement',
    'SOW': 'Statement of Work',
    'UNKNOWN': 'Unknown document type',
}


def type_label(code):
    return TYPE_LABELS.get(code, code.replace('_', ' ').title())


def scan_data(scan):
    return {
        'scan_id': scan.pk,
        'sha256': scan.sha256,
        'verdict': scan.verdict,
        'engine': scan.engine,
        'engine_version': scan.engine_version,
        'policy_flags': scan.policy_flags,
        'scanned_at': scan.created_at.isoformat(),
        'filename': scan.file_name,
    }


def contract_data(contract):
    return {
        'id': contract.pk,
        'filename': contract.scan.file_name,
        'type': contract.document_type,
        'display_name': type_label(contract.document_type),
        'scanned_at': contract.scan.created_at.isoformat(),
    }


def failure(code, message, status=400, scan=None):
    payload = {'success': False, 'error_code': code, 'message': message}
    if scan:
        payload['scan'] = scan_data(scan)
    return JsonResponse(payload, status=status)


@require_GET
@ensure_csrf_cookie
def workspace(request):
    if not request.user.is_authenticated:
        return failure('AUTH_REQUIRED', 'Sign in to open SecureBase.', 401)
    owner = str(request.user.pk)
    response = JsonResponse({
        'contracts': [
            contract_data(contract) for contract in Contract.objects.filter(
                scan__user_id=owner,
            ).select_related('scan').defer('content').order_by('-pk')[:100]
        ],
        'scans': [
            scan_data(scan) for scan in FileSecurityScan.objects.filter(
                user_id=owner,
            ).order_by('-pk')[:20]
        ],
        'types': [
            {'code': code, 'display_name': type_label(code)}
            for code in ('UNKNOWN', *DocumentTypeDetector().RULES)
        ],
        'max_file_mb': settings.UPLOAD_MAX_FILE_MB,
        'enabled': settings.ENABLE_UPLOAD_SECURITY_SCAN,
    })
    response['Cache-Control'] = 'no-store'
    return response


@require_POST
def scan_upload(request):
    if not request.user.is_authenticated:
        return failure('AUTH_REQUIRED', 'Sign in to upload a PDF.', 401)
    if not settings.ENABLE_UPLOAD_SECURITY_SCAN:
        return failure('UPLOAD_DISABLED', 'Secure uploads are currently disabled.', 503)
    rate_key = f'upload-rate:{request.user.pk}'
    cache.add(rate_key, 0, timeout=60)
    try:
        attempts = cache.incr(rate_key)
    except ValueError:
        cache.add(rate_key, 1, timeout=60)
        attempts = 1
    if attempts > settings.UPLOAD_SCANS_PER_MINUTE:
        return failure('RATE_LIMITED', 'Too many uploads. Please try again in a minute.', 429)
    uploaded_file = request.FILES.get('file')
    if uploaded_file is None:
        return failure('MISSING_FILE', 'Choose a PDF to upload.')

    digest = hashlib.sha256()
    for chunk in uploaded_file.chunks():
        digest.update(chunk)
    uploaded_file.seek(0)
    scan = FileSecurityScan(
        user_id=str(request.user.pk),
        file_name=uploaded_file.name,
        sha256=digest.hexdigest(),
    )
    error = validation_error(
        uploaded_file.name, uploaded_file.size, uploaded_file.read(5), uploaded_file.content_type,
    )
    if error:
        scan.verdict = 'rejected'
        scan.save()
        return failure(*error, status=413 if error[0] == 'FILE_TOO_LARGE' else 400, scan=scan)

    uploaded_file.seek(0)
    content = uploaded_file.read()
    result = MalwareScanner().scan(content, uploaded_file.name)
    scan.verdict = result['verdict']
    scan.engine = result['engine']
    scan.engine_version = result['engine_version'][:64]
    if scan.verdict != 'clean':
        scan.threat_name = (result['threat_name'] or '')[:255]
        scan.save()
        if scan.verdict == 'malicious':
            return failure('THREAT_DETECTED', 'This file was blocked for security reasons.', 422, scan)
        return failure('SCANNER_UNAVAILABLE', 'We could not verify this file. Please try again.', 503, scan)

    policy = PDFPolicyChecker().check(content, uploaded_file.name)
    if not policy['allowed']:
        code = policy['error_code']
        scan.verdict = 'suspicious' if code == 'THREAT_DETECTED' else 'rejected'
        scan.threat_name = policy['reason']
        scan.policy_flags = [policy['reason']] if code == 'THREAT_DETECTED' else [code]
        scan.save()
        message = 'This file was blocked for security reasons.' if code == 'THREAT_DETECTED' else policy['reason']
        return failure(code, message, 422, scan)

    document_type = classify(policy['reader'])
    scan.document_type = document_type['code']
    scan.confidence_score = round(document_type['confidence'] * 100)
    with transaction.atomic():
        scan.save()
        contract = Contract.objects.create(scan=scan, content=content, document_type=scan.document_type)
    return JsonResponse({
        'success': True,
        'message': 'Scan passed. The PDF was saved to your repository.',
        'scan': scan_data(scan),
        'document_type': document_type,
        'contract': contract_data(contract),
        'filename': scan.file_name,
        'sha256': scan.sha256,
        'scan_verdict': scan.verdict,
        'policy_status': policy['reason'],
        'contract_type': scan.document_type,
        'confidence': scan.confidence_score,
    }, status=201)


def classify(reader):
    text = ''
    reason = None
    try:
        for page in islice(reader.pages, 5):
            text += (page.extract_text() or '')[:50000 - len(text)]
            if len(text) >= 50000:
                break
        if not text.strip():
            reason = 'ocr_required'
    except Exception:
        text = ''
        reason = 'classification_failed'
    result = DocumentTypeDetector().detect(text)
    confidence = result['confidence'] / 100
    code = result['contract_type'] if confidence >= 0.4 else 'UNKNOWN'
    return {
        'code': code, 'display_name': type_label(code),
        'confidence': confidence,
        'method': 'heuristic_v1', 'signals': result['matched_keywords'],
        'reason': reason,
    }


def owned_contract(request, contract_id, include_content=False):
    if not request.user.is_authenticated:
        raise Http404
    contracts = Contract.objects.select_related('scan').filter(scan__user_id=str(request.user.pk))
    if not include_content:
        contracts = contracts.defer('content')
    return get_object_or_404(contracts, pk=contract_id)


@require_POST
def update_type(request, contract_id):
    if not request.user.is_authenticated:
        return failure('AUTH_REQUIRED', 'Sign in to update contract types.', 401)
    contract = owned_contract(request, contract_id)
    try:
        code = json.loads(request.body)['type']
    except (ValueError, TypeError, KeyError):
        return failure('INVALID_DOCUMENT_TYPE', 'Choose a document type.')
    if not isinstance(code, str) or (code != 'UNKNOWN' and code not in DocumentTypeDetector().RULES):
        return failure('INVALID_DOCUMENT_TYPE', 'Choose a document type.')
    contract.document_type = code
    contract.save(update_fields=['document_type'])
    return JsonResponse({'contract': contract_data(contract)})


@require_GET
def download_contract(request, contract_id):
    contract = owned_contract(request, contract_id, include_content=True)
    response = FileResponse(
        BytesIO(contract.content), as_attachment=True,
        filename=contract.scan.file_name, content_type='application/pdf',
    )
    response['Cache-Control'] = 'no-store'
    response['X-Content-Type-Options'] = 'nosniff'
    return response
