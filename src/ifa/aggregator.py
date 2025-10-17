from __future__ import annotations
from collections import Counter
from typing import Dict, List, Tuple

from .models import Document
from .extractor import FieldExtractor
from .utils import extract_currency_value


def aggregate_fields(docs: List[Document]) -> Dict[str, Dict[str, int]]:
    extractor = FieldExtractor()
    counts: Counter[str] = Counter()
    field_presence: Counter[str] = Counter()
    totals_sum: float = 0.0
    totals_count: int = 0

    for d in docs:
        fields = extractor.extract(d).fields
        counts["documents"] += 1
        for k in fields.keys():
            field_presence[k] += 1
        if "total_amount" in fields:
            totals_sum += extract_currency_value(fields["total_amount"])
            totals_count += 1

    return {
        "counts": {"documents": counts["documents"]},
        "field_presence": dict(field_presence),
        "totals": {"sum": round(totals_sum, 2), "count": totals_count},
    }


def summarize_aggregate(docs: List[Document]) -> str:
    agg = aggregate_fields(docs)
    lines: List[str] = []
    lines.append(f"Documents analyzed: {agg['counts']['documents']}")
    if agg["field_presence"]:
        top_fields = sorted(agg["field_presence"].items(), key=lambda x: (-x[1], x[0]))[:10]
        lines.append("Most common extracted fields:")
        for k, v in top_fields:
            lines.append(f"- {k}: {v} forms")
    if agg["totals"]["count"] > 0:
        lines.append(
            f"Total 'total_amount' across forms: {agg['totals']['sum']} (from {agg['totals']['count']} forms)"
        )
    return "\n".join(lines)
