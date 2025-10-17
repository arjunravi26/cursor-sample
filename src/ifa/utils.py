import re
from typing import List

_whitespace_re = re.compile(r"\s+")
_sentence_split_re = re.compile(r"(?<=[.!?])\s+|\n+")


def normalize_whitespace(text: str) -> str:
    return _whitespace_re.sub(" ", text.strip())


def split_into_sentences(text: str) -> List[str]:
    # Simple, robust splitter for varied forms
    parts = [p.strip() for p in _sentence_split_re.split(text) if p and p.strip()]
    # Further split long lines with bullet separators
    refined: List[str] = []
    for p in parts:
        segments = re.split(r"\s*[•\-\u2022]\s+", p)
        for seg in segments:
            seg = seg.strip()
            if seg:
                refined.append(seg)
    return refined


def extract_currency_value(text: str) -> float:
    # Extract first currency-like number
    m = re.search(r"([$\u20AC\u00A3])?\s*([0-9]{1,3}(?:,[0-9]{3})*|[0-9]+)(?:\.[0-9]{1,2})?", text)
    if not m:
        return 0.0
    number_part = m.group(0)
    # Remove currency symbols and commas
    number_part = re.sub(r"[^0-9.]+", "", number_part)
    try:
        return float(number_part)
    except Exception:
        return 0.0
