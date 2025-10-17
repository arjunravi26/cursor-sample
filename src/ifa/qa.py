from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .models import Answer, Document
from .utils import split_into_sentences, normalize_whitespace


_field_synonyms: Dict[str, List[str]] = {
    "invoice_number": ["invoice number", "invoice no", "invoice #", "invoice id"],
    "total_amount": ["total amount", "amount due", "balance due", "total", "grand total"],
    "name": ["name", "full name"],
    "email": ["email", "e-mail"],
    "phone": ["phone", "telephone", "tel"],
    "date": ["date"],
    "dob": ["date of birth", "dob"],
    "address": ["address"],
    "ssn": ["ssn", "social security"],
    "policy_number": ["policy number", "member number", "policy id"],
    "patient_id": ["patient id", "mrn"],
}


def _match_field_from_question(question: str) -> Optional[str]:
    q = question.lower()
    for field, synonyms in _field_synonyms.items():
        for s in synonyms:
            if s in q:
                return field
    return None


@dataclass
class _IndexedDoc:
    sentences: List[str]
    vectorizer: TfidfVectorizer
    tfidf_matrix: np.ndarray


def _build_index(text: str) -> _IndexedDoc:
    sentences = split_into_sentences(text)
    if not sentences:
        sentences = [normalize_whitespace(text)]
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", sublinear_tf=True)
    tfidf_matrix = vectorizer.fit_transform(sentences)
    return _IndexedDoc(sentences=sentences, vectorizer=vectorizer, tfidf_matrix=tfidf_matrix)


class FormQA:
    def __init__(self) -> None:
        pass

    def answer(self, doc: Document, question: str, extracted_fields: Optional[Dict[str, str]] = None) -> Answer:
        # First: direct field mapping if possible
        if extracted_fields is None:
            extracted_fields = {}
        direct_field = _match_field_from_question(question)
        if direct_field and direct_field in extracted_fields:
            value = extracted_fields[direct_field]
            return Answer(
                question=question,
                answer_text=value,
                confidence=0.95,
                evidence_sentences=[f"{direct_field}: {value}"],
                document_id=doc.document_id,
            )

        # Otherwise: retrieval from sentences
        index = _build_index(doc.content)
        q_vec = index.vectorizer.transform([question])
        sims = cosine_similarity(q_vec, index.tfidf_matrix)[0]
        # Get top sentences
        top_idx = np.argsort(-sims)[:3]
        evidence = [index.sentences[i] for i in top_idx if sims[i] > 0]
        answer_text = evidence[0] if evidence else "No relevant information found."
        confidence = float(max(sims)) if len(sims) else 0.0
        return Answer(
            question=question,
            answer_text=answer_text,
            confidence=confidence,
            evidence_sentences=evidence,
            document_id=doc.document_id,
        )

    def answer_across(self, docs: List[Document], question: str) -> Answer:
        # Build a global corpus of sentences tagged by doc id
        sentences: List[str] = []
        owners: List[str] = []
        for d in docs:
            sents = split_into_sentences(d.content)
            if not sents:
                continue
            sentences.extend(sents)
            owners.extend([d.document_id] * len(sents))
        if not sentences:
            return Answer(question=question, answer_text="No data.", confidence=0.0, evidence_sentences=[])
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", sublinear_tf=True)
        X = vectorizer.fit_transform(sentences)
        q = vectorizer.transform([question])
        sims = cosine_similarity(q, X)[0]
        top_idx = np.argsort(-sims)[:5]
        evidence = [sentences[i] for i in top_idx if sims[i] > 0]
        doc_ids = [owners[i] for i in top_idx if sims[i] > 0]
        answer_text = evidence[0] if evidence else "No relevant information found."
        confidence = float(max(sims)) if len(sims) else 0.0
        # Include doc id of top hit
        top_doc = doc_ids[0] if doc_ids else None
        return Answer(question=question, answer_text=answer_text, confidence=confidence, evidence_sentences=evidence, document_id=top_doc)
