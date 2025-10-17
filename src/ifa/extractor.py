from __future__ import annotations
import re
from dataclasses import dataclass
from typing import Dict, List, Optional

from .models import Document


@dataclass
class ExtractionResult:
    fields: Dict[str, str]


class FieldExtractor:
    def __init__(self, custom_patterns: Optional[Dict[str, str]] = None) -> None:
        base_patterns: Dict[str, str] = {
            "name": r"\b(?:full\s*)?name\s*[:\-]\s*([^\n]+)",
            "email": r"\bemail\s*[:\-]\s*([\w.\-+%]+@[\w.\-]+)\b",
            "phone": r"\b(?:phone|tel(?:ephone)?)\s*[:\-]?\s*(\+?[\d\s().\-]{7,})",
            "date": r"\bdate\s*[:\-]\s*([0-9]{1,2}[\-/][0-9]{1,2}[\-/][0-9]{2,4}|[A-Za-z]{3,9}\s+\d{1,2},\s*\d{4})",
            "dob": r"\b(?:date\s*of\s*birth|dob)\s*[:\-]\s*([0-9]{1,2}[\-/][0-9]{1,2}[\-/][0-9]{2,4})",
            "address": r"\baddress\s*[:\-]\s*([^\n]+)",
            "invoice_number": r"\b(?:invoice\s*(?:no\.?|#|number))\s*[:\-]?\s*([A-Za-z0-9\-]+)",
            "total_amount": r"\b(?:total|amount\s*due|balance\s*due)\s*[:\-]?\s*([$\u20AC\u00A3]?\s*[0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{1,2})?|[$\u20AC\u00A3]?\s*[0-9]+(?:\.[0-9]{1,2})?)",
            "ssn": r"\bssn\s*[:\-]\s*([0-9]{3}[- ]?[0-9]{2}[- ]?[0-9]{4})",
            "policy_number": r"\b(?:policy|member)\s*(?:no\.?|#|number)\s*[:\-]?\s*([A-Za-z0-9\-]+)",
            "patient_id": r"\b(?:patient\s*id|mrn)\s*[:\-]\s*([A-Za-z0-9\-]+)",
        }
        if custom_patterns:
            base_patterns.update(custom_patterns)
        self.compiled: Dict[str, re.Pattern[str]] = {
            k: re.compile(v, re.IGNORECASE | re.MULTILINE) for k, v in base_patterns.items()
        }

    def extract(self, doc: Document) -> ExtractionResult:
        fields: Dict[str, str] = {}
        for key, pattern in self.compiled.items():
            m = pattern.search(doc.content)
            if m:
                value = m.group(1).strip()
                # Clean common trailing punctuation
                value = value.rstrip(" .,:;-")
                fields[key] = value
        return ExtractionResult(fields=fields)

    def extract_all(self, docs: List[Document]) -> Dict[str, Dict[str, str]]:
        results: Dict[str, Dict[str, str]] = {}
        for d in docs:
            results[d.document_id] = self.extract(d).fields
        return results
