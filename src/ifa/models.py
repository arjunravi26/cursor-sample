from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional


@dataclass
class Document:
    document_id: str
    path: Optional[Path]
    content: str
    metadata: Dict[str, str] = field(default_factory=dict)


@dataclass
class Answer:
    question: str
    answer_text: str
    confidence: float
    evidence_sentences: List[str]
    document_id: Optional[str] = None
