from __future__ import annotations
from typing import Dict, List

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from .models import Document
from .utils import split_into_sentences


def summarize_document(doc: Document, extracted_fields: Dict[str, str], max_sentences: int = 3) -> str:
    # Start with key fields
    lines: List[str] = []
    if extracted_fields:
        lines.append("Key fields:")
        for k in sorted(extracted_fields.keys()):
            lines.append(f"- {k}: {extracted_fields[k]}")

    # Add salient sentences by TF-IDF weighting
    sentences = split_into_sentences(doc.content)
    if sentences:
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", sublinear_tf=True)
        X = vectorizer.fit_transform(sentences)
        # Score sentences by L2 norm (proxy for informativeness)
        norms = np.asarray((X.multiply(X)).sum(axis=1)).ravel()
        top_idx = np.argsort(-norms)[:max_sentences]
        lines.append("Salient lines:")
        for i in top_idx:
            lines.append(f"- {sentences[int(i)]}")

    return "\n".join(lines) if lines else "No content to summarize."
