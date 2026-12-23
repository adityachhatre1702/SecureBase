from io import BytesIO

from pypdf import PdfReader
from pypdf.generic import ArrayObject, DictionaryObject, IndirectObject, NameObject


class PDFPolicyChecker:
    """Inspect the parsed PDF object graph before extracting any page text."""

    blocked_names = {
        '/JS': 'JavaScript', '/JavaScript': 'JavaScript',
        '/Launch': 'Launch action', '/EmbeddedFile': 'Embedded file',
        '/EmbeddedFiles': 'Embedded file', '/EF': 'Embedded file',
        '/XFA': 'XFA form', '/RichMedia': 'Rich media',
    }

    def check(self, content, filename):
        try:
            reader = PdfReader(BytesIO(content), strict=True)
            if reader.is_encrypted:
                return self.reject('ENCRYPTED_PDF', 'Upload an unlocked copy of this PDF.')
            if not len(reader.pages):
                return self.reject('CORRUPT_FILE', 'The PDF has no readable pages.')
            flag = self.find_blocked_content(reader.root_object)
            if flag:
                return self.reject('THREAT_DETECTED', f'{flag} detected')
        except Exception:
            # Parser failures on untrusted data must never result in acceptance.
            return self.reject('CORRUPT_FILE', 'The PDF could not be opened.')
        return {'allowed': True, 'reader': reader, 'reason': 'PDF policy checks passed'}

    def find_blocked_content(self, root):
        pending = [root]
        visited = set()
        while pending:
            obj = pending.pop()
            if isinstance(obj, IndirectObject):
                key = (obj.idnum, obj.generation)
                if key in visited:
                    continue
                visited.add(key)
                obj = obj.get_object()

            if isinstance(obj, DictionaryObject):
                pending.extend(obj.keys())
                pending.extend(obj.values())
            elif isinstance(obj, ArrayObject):
                pending.extend(obj)
            elif isinstance(obj, NameObject) and obj in self.blocked_names:
                return self.blocked_names[obj]
        return None

    @staticmethod
    def reject(code, reason):
        return {'allowed': False, 'error_code': code, 'reason': reason}
