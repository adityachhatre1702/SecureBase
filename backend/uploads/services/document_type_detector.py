import json
import os
import re
import unicodedata
from pathlib import Path


class DocumentTypeDetector:
    """Detect business document types from extracted text using an external taxonomy."""

    RULES = {}
    DEFAULT_TAXONOMY_PATH = Path(__file__).resolve().parents[1] / 'document_taxonomy.json'

    def __init__(self, taxonomy_path=None):
        self.taxonomy_path = taxonomy_path or os.getenv('DOCUMENT_TYPE_TAXONOMY_PATH') or str(self.DEFAULT_TAXONOMY_PATH)
        self.RULES = self._load_rules()

    def _load_rules(self):
        taxonomy_path = Path(self.taxonomy_path)
        if taxonomy_path.exists():
            try:
                with taxonomy_path.open('r', encoding='utf-8') as handle:
                    raw_rules = json.load(handle)
                if isinstance(raw_rules, dict):
                    return {str(key): [str(value) for value in values] for key, values in raw_rules.items()}
                if isinstance(raw_rules, list):
                    rules = {}
                    for entry in raw_rules:
                        if isinstance(entry, dict) and 'type' in entry and 'keywords' in entry:
                            rules[str(entry['type'])] = [str(item) for item in entry['keywords']]
                    if rules:
                        return rules
            except (OSError, json.JSONDecodeError, TypeError, ValueError):
                pass

        return {
            'NDA': [
                'non disclosure agreement',
                'non-disclosure agreement',
                'confidential information',
                'receiving party',
                'disclosing party',
                'confidentiality obligations',
            ],
            'MSA': [
                'master service agreement',
                'service provider',
                'customer',
                'services',
                'statement of work',
                'commercial terms',
            ],
            'SOW': [
                'statement of work',
                'deliverables',
                'acceptance criteria',
                'scope of work',
                'implementation plan',
                'project milestones',
            ],
            'EMPLOYMENT_AGREEMENT': [
                'employment agreement',
                'at-will employment',
                'at will employment',
                'employee',
                'job title',
                'salary',
                'compensation',
            ],
        }

    def detect(self, content, filename=None):
        text = self._extract_text(content)
        if not text:
            return {
                'contract_type': 'UNKNOWN',
                'confidence': 0,
                'matched_keywords': [],
                'filename': filename,
            }

        text_lower = text.lower()
        best_type = 'UNKNOWN'
        best_score = 0
        best_matches = []

        for document_type, keywords in self.RULES.items():
            matches = []
            score = 0

            for keyword in keywords:
                normalized_keyword = keyword.lower()
                if normalized_keyword in text_lower:
                    matches.append(keyword)
                    score += 2
                elif re.search(rf"\b{re.escape(normalized_keyword.replace('-', ' '))}\b", text_lower):
                    matches.append(keyword)
                    score += 1

            if score > best_score:
                best_score = score
                best_type = document_type
                best_matches = matches

        if best_type == 'UNKNOWN' or best_score <= 0:
            return {
                'contract_type': 'UNKNOWN',
                'confidence': 0,
                'matched_keywords': [],
                'filename': filename,
            }

        max_keywords = max(sum(1 for _ in self.RULES[best_type]), 1)
        confidence = min(98, max(35, int((best_score / (max_keywords * 2)) * 100)))

        return {
            'contract_type': best_type,
            'confidence': confidence,
            'matched_keywords': best_matches,
            'filename': filename,
        }

    def _extract_text(self, content):
        if isinstance(content, bytes):
            text = content.decode('latin-1', errors='ignore')
        else:
            text = str(content)

        normalized = unicodedata.normalize('NFKC', text)
        cleaned = re.sub(r'[^a-zA-Z0-9\s\-]', ' ', normalized)
        return ' '.join(cleaned.split())
