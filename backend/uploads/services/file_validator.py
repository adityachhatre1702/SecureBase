from pathlib import Path

from django.conf import settings


def validation_error(file_name, size, header, content_type=None):
    if Path(file_name).suffix.lower() != '.pdf':
        return 'INVALID_FILE_TYPE', 'Choose a PDF file.'
    if not size:
        return 'EMPTY_FILE', 'The PDF is empty.'
    if size > settings.UPLOAD_MAX_FILE_MB * 1024 * 1024:
        return 'FILE_TOO_LARGE', f'The PDF exceeds the {settings.UPLOAD_MAX_FILE_MB} MB limit.'
    if not header.startswith(b'%PDF-') or content_type not in {
        None, '', 'application/pdf', 'application/octet-stream',
    }:
        return 'INVALID_FILE_TYPE', 'The file format does not match PDF.'
    return None


def validate_file(file_name, content):
    error = validation_error(file_name, len(content), content[:5])
    return (False, error[1]) if error else (True, 'Valid PDF header')
