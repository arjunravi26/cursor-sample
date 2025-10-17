from __future__ import annotations
from pathlib import Path
from typing import Iterable, List, Optional

from .models import Document


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def _read_docx(path: Path) -> str:
    try:
        from docx import Document as DocxDocument
    except Exception as exc:
        raise RuntimeError("python-docx is required to load .docx files") from exc

    doc = DocxDocument(str(path))
    paragraphs = [p.text for p in doc.paragraphs]
    return "\n".join(paragraphs)


def _read_pdf(path: Path) -> str:
    try:
        from pypdf import PdfReader
    except Exception as exc:
        raise RuntimeError("pypdf is required to load .pdf files") from exc

    reader = PdfReader(str(path))
    pages: List[str] = []
    for page in reader.pages:
        try:
            pages.append(page.extract_text() or "")
        except Exception:
            pages.append("")
    return "\n".join(pages)


def load_file(path: Path) -> Document:
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md"}:
        text = _read_text(path)
    elif suffix == ".docx":
        text = _read_docx(path)
    elif suffix == ".pdf":
        text = _read_pdf(path)
    else:
        raise ValueError(f"Unsupported file type: {suffix}")

    return Document(document_id=path.name, path=path, content=text, metadata={"ext": suffix})


def load_paths(paths: Iterable[str | Path], recursive: bool = True) -> List[Document]:
    files: List[Path] = []
    for p in paths:
        p = Path(p)
        if p.is_dir():
            if recursive:
                for ext in ("*.txt", "*.md", "*.docx", "*.pdf"):
                    files.extend(p.rglob(ext))
            else:
                for ext in ("*.txt", "*.md", "*.docx", "*.pdf"):
                    files.extend(p.glob(ext))
        elif p.is_file():
            files.append(p)
    documents: List[Document] = []
    for f in sorted(set(files)):
        try:
            documents.append(load_file(f))
        except Exception as e:
            # Skip unreadable files but annotate minimal info
            documents.append(Document(document_id=f.name, path=f, content="", metadata={"error": str(e)}))
    return documents
