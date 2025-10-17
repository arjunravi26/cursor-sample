from __future__ import annotations
import json
from pathlib import Path
from typing import List, Optional

import typer

from .loaders import load_paths
from .extractor import FieldExtractor
from .qa import FormQA
from .summarizer import summarize_document
from .aggregator import summarize_aggregate

app = typer.Typer(add_completion=False, help="Intelligent Form Agent CLI")


@app.command()
def extract(paths: List[str] = typer.Argument(..., help="File or directory paths")):
    docs = load_paths(paths)
    extractor = FieldExtractor()
    results = {d.document_id: extractor.extract(d).fields for d in docs}
    typer.echo(json.dumps(results, indent=2))


@app.command()
def qa(
    question: str = typer.Argument(..., help="Question to answer"),
    paths: List[str] = typer.Argument(..., help="File or directory paths"),
):
    docs = load_paths(paths)
    extractor = FieldExtractor()
    qa_engine = FormQA()
    for d in docs:
        fields = extractor.extract(d).fields
        answer = qa_engine.answer(d, question, fields)
        typer.echo(f"# {d.document_id}\n{answer.answer_text}\n(confidence={answer.confidence:.2f})\n")


@app.command("qa-all")
def qa_all(
    question: str = typer.Argument(..., help="Question to answer across forms"),
    paths: List[str] = typer.Argument(..., help="File or directory paths"),
):
    docs = load_paths(paths)
    qa_engine = FormQA()
    answer = qa_engine.answer_across(docs, question)
    typer.echo(f"{answer.answer_text}\n(confidence={answer.confidence:.2f}, doc={answer.document_id})")


@app.command()
def summarize(paths: List[str] = typer.Argument(..., help="File or directory paths")):
    docs = load_paths(paths)
    extractor = FieldExtractor()
    for d in docs:
        fields = extractor.extract(d).fields
        summary = summarize_document(d, fields)
        typer.echo(f"# {d.document_id}\n{summary}\n")


@app.command("summarize-all")
def summarize_all(paths: List[str] = typer.Argument(..., help="File or directory paths")):
    docs = load_paths(paths)
    typer.echo(summarize_aggregate(docs))


@app.command()
def demo(
    data_dir: str = typer.Option("data", help="Directory with sample forms"),
    out_dir: str = typer.Option("docs/demo_outputs", help="Where to write demo outputs"),
):
    data_path = Path(data_dir)
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    docs = load_paths([data_path])
    extractor = FieldExtractor()
    qa_engine = FormQA()

    # 1) Answering a question from a single form
    if docs:
        d0 = docs[0]
        fields0 = extractor.extract(d0).fields
        ans0 = qa_engine.answer(d0, "What is the invoice number?", fields0)
        (out_path / "single_form_qa.txt").write_text(
            f"Form: {d0.document_id}\nQ: {ans0.question}\nA: {ans0.answer_text}\nconfidence={ans0.confidence:.2f}\n", encoding="utf-8"
        )

    # 2) Generating a summary of one form
    if docs:
        d1 = docs[0]
        fields1 = extractor.extract(d1).fields
        summary1 = summarize_document(d1, fields1)
        (out_path / "single_form_summary.txt").write_text(summary1, encoding="utf-8")

    # 3) Holistic answer across multiple forms
    if len(docs) >= 2:
        ans_multi = qa_engine.answer_across(docs, "What is the total amount due?")
        (out_path / "multi_form_qa.txt").write_text(
            f"Q: {ans_multi.question}\nA: {ans_multi.answer_text}\nconfidence={ans_multi.confidence:.2f}\nsource={ans_multi.document_id}",
            encoding="utf-8",
        )

    # Aggregate summary
    from .aggregator import summarize_aggregate

    agg = summarize_aggregate(docs)
    (out_path / "aggregate_summary.txt").write_text(agg, encoding="utf-8")

    typer.echo(f"Wrote demo outputs to {out_path}")


if __name__ == "__main__":
    app()
