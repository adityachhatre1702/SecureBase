from io import BytesIO
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, SimpleTestCase, TestCase, override_settings
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from uploads.models import Contract, FileSecurityScan

from uploads.services.document_type_detector import DocumentTypeDetector
from uploads.services.file_validator import validate_file
from uploads.services.malware_scanner import MalwareScanner
from uploads.services.pdf_policy_checker import PDFPolicyChecker


def make_safe_pdf_bytes():
    return b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF"


def make_nda_text():
    return b"NON-DISCLOSURE AGREEMENT\nThis agreement protects confidential information. The receiving party shall not disclose any confidential information to third parties."


def make_msa_text():
    return b"MASTER SERVICE AGREEMENT\nThe service provider will provide services under this master service agreement and statement of work."


class UploadSecurityServiceTests(SimpleTestCase):
    def test_validate_file_accepts_clean_pdf(self):
        is_valid, message = validate_file("sample.pdf", make_safe_pdf_bytes())

        self.assertTrue(is_valid)
        self.assertIn("Valid", message)

    def test_clamav_requires_a_complete_exact_clean_response(self):
        scanner = MalwareScanner(enabled=True)
        responses = ['ClamAV 1.4.0/database', 'stream: OK']
        with patch.object(scanner, 'command', side_effect=responses):
            self.assertEqual(scanner.scan(make_safe_pdf_bytes(), 'sample.pdf')['verdict'], 'clean')

        responses = ['ClamAV 1.4.0/database', 'stream: OK_SIGNATURE FOUND']
        with patch.object(scanner, 'command', side_effect=responses):
            self.assertEqual(scanner.scan(make_safe_pdf_bytes(), 'sample.pdf')['verdict'], 'malicious')

    def test_malware_scanner_fails_closed_when_clamav_is_unavailable(self):
        scanner = MalwareScanner(enabled=True)
        with patch.object(scanner, 'command', side_effect=ConnectionError):
            result = scanner.scan(make_safe_pdf_bytes(), 'sample.pdf')
        self.assertEqual(result['verdict'], 'error')

    def test_disabled_scanner_does_not_return_a_clean_verdict(self):
        self.assertEqual(MalwareScanner(enabled=False).scan(b'', 'a.pdf')['verdict'], 'error')

    def test_pdf_policy_blocks_javascript(self):
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        writer.root_object[NameObject('/OpenAction')] = DictionaryObject({
            NameObject('/S'): NameObject('/JavaScript'),
        })
        result = PDFPolicyChecker().check(pdf_bytes(writer), 'sample.pdf')
        self.assertEqual(result['error_code'], 'THREAT_DETECTED')

    def test_pdf_policy_rejects_encrypted_and_corrupt_files(self):
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        writer.encrypt('test')
        checker = PDFPolicyChecker()
        self.assertEqual(checker.check(pdf_bytes(writer), 'a.pdf')['error_code'], 'ENCRYPTED_PDF')
        self.assertEqual(checker.check(b'%PDF-1.7', 'a.pdf')['error_code'], 'CORRUPT_FILE')

    def test_document_type_detector_loads_rules_from_external_taxonomy(self):
        import json

        taxonomy = {
            "INDEPENDENT_CONTRACTOR_AGREEMENT": [
                "independent contractor",
                "work product",
                "deliverables",
                "non compete",
            ]
        }

        with TemporaryDirectory() as directory:
            path = Path(directory) / 'taxonomy.json'
            path.write_text(json.dumps(taxonomy))
            result = DocumentTypeDetector(taxonomy_path=path).detect(
                "Independent contractor agreement governing work product and deliverables.",
                "contract.pdf",
            )

        self.assertEqual(result["contract_type"], "INDEPENDENT_CONTRACTOR_AGREEMENT")
        self.assertGreater(result["confidence"], 0)

    def test_document_type_detector_detects_nda(self):
        result = DocumentTypeDetector().detect(make_nda_text(), "nda.pdf")

        self.assertEqual(result["contract_type"], "NDA")
        self.assertGreater(result["confidence"], 0)

    def test_document_type_detector_detects_msa(self):
        result = DocumentTypeDetector().detect(make_msa_text(), "msa.pdf")

        self.assertEqual(result["contract_type"], "MSA")
        self.assertGreater(result["confidence"], 0)


def pdf_bytes(writer):
    output = BytesIO()
    writer.write(output)
    return output.getvalue()


def nda_pdf():
    writer = PdfWriter()
    page = writer.add_blank_page(width=400, height=200)
    page[NameObject('/Resources')] = DictionaryObject({
        NameObject('/Font'): DictionaryObject({
            NameObject('/F1'): DictionaryObject({
                NameObject('/Type'): NameObject('/Font'),
                NameObject('/Subtype'): NameObject('/Type1'),
                NameObject('/BaseFont'): NameObject('/Helvetica'),
            }),
        }),
    })
    stream = DecodedStreamObject()
    stream.set_data(b'BT /F1 12 Tf 20 150 Td (NON-DISCLOSURE AGREEMENT confidential information receiving party) Tj ET')
    page[NameObject('/Contents')] = stream
    return pdf_bytes(writer)


@override_settings(ENABLE_UPLOAD_SECURITY_SCAN=True)
class UploadFlowTests(TestCase):
    workspace_url = '/api/v1/workspace/'
    scan_url = '/api/v1/security/scan-upload/'

    def setUp(self):
        self.browser = Client(enforce_csrf_checks=True)
        user = get_user_model().objects.create_user(username='demo')
        cache.delete(f'upload-rate:{user.pk}')
        self.browser.force_login(user)
        self.browser.get(self.workspace_url)
        self.csrf = self.browser.cookies['csrftoken'].value

    def upload(self, content, name='contract.pdf', mime='application/pdf'):
        return self.browser.post(
            self.scan_url, {'file': SimpleUploadedFile(name, content, content_type=mime)},
            HTTP_X_CSRFTOKEN=self.csrf,
        )

    @patch('uploads.views.MalwareScanner.scan', return_value=MalwareScanner.result('clean', version='1.4.0'))
    def test_clean_upload_download_override_and_session_isolation(self, scanner):
        content = nda_pdf()
        data = self.upload(content).json()
        self.assertTrue(data['success'], data)
        self.assertEqual(data['document_type']['code'], 'NDA')
        self.assertGreater(data['document_type']['confidence'], 0)
        self.assertLessEqual(data['document_type']['confidence'], 1)
        contract_id = data['contract']['id']
        contract_url = f'/api/v1/contracts/{contract_id}/'
        download = self.browser.get(contract_url + 'download/')
        self.assertEqual(b''.join(download.streaming_content), content)
        response = self.browser.post(
            contract_url + 'type/', {'type': 'MSA'}, content_type='application/json',
            HTTP_X_CSRFTOKEN=self.csrf,
        )
        self.assertEqual(response.status_code, 200)
        workspace = self.browser.get(self.workspace_url).json()
        self.assertEqual(workspace['contracts'][0]['type'], 'MSA')
        self.assertEqual(FileSecurityScan.objects.get().document_type, 'NDA')
        self.assertEqual(Client().get(self.workspace_url).status_code, 401)
        other_user = Client()
        other_user.force_login(get_user_model().objects.create_user(username='another'))
        self.assertEqual(other_user.get(self.workspace_url).json()['contracts'], [])
        self.assertEqual(other_user.get(contract_url + 'download/').status_code, 404)
        self.assertEqual(Client().get(contract_url + 'download/').status_code, 404)

    @patch('uploads.views.classify')
    @patch('uploads.views.MalwareScanner.scan')
    def test_rejections_are_audited_without_repository_entries(self, scanner, classify):
        scanner.side_effect = [
            MalwareScanner.result('malicious', 'test signature'),
            MalwareScanner.result('error', 'unavailable'),
            MalwareScanner.result('clean'),
        ]
        invalid = self.upload(b'not a pdf')
        self.assertEqual(invalid.json()['error_code'], 'INVALID_FILE_TYPE')
        self.assertEqual(self.upload(nda_pdf()).json()['error_code'], 'THREAT_DETECTED')
        self.assertEqual(self.upload(nda_pdf()).json()['error_code'], 'SCANNER_UNAVAILABLE')
        self.assertEqual(self.upload(b'%PDF-1.7').json()['error_code'], 'CORRUPT_FILE')
        self.assertEqual(Contract.objects.count(), 0)
        self.assertEqual(FileSecurityScan.objects.count(), 4)
        self.assertNotIn('test signature', self.browser.get(self.workspace_url).content.decode())
        classify.assert_not_called()

    @override_settings(UPLOAD_MAX_FILE_MB=1)
    def test_size_limit(self):
        response = self.upload(b'%PDF-1.7' + bytes(1024 * 1024))
        self.assertEqual(response.status_code, 413)
        self.assertEqual(response.json()['error_code'], 'FILE_TOO_LARGE')

    def test_csrf_required(self):
        self.assertEqual(self.browser.post(self.scan_url, {'file': 'test'}).status_code, 403)

    @override_settings(ENABLE_UPLOAD_SECURITY_SCAN=False)
    def test_flag_disables_ingest(self):
        self.assertEqual(self.upload(nda_pdf()).json()['error_code'], 'UPLOAD_DISABLED')
        self.assertFalse(Contract.objects.exists())

    @override_settings(UPLOAD_SCANS_PER_MINUTE=1)
    def test_upload_rate_limit(self):
        self.assertEqual(self.upload(b'not a pdf').status_code, 400)
        self.assertEqual(self.upload(nda_pdf()).status_code, 429)
