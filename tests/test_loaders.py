from pathlib import Path

from ifa.loaders import load_paths


def test_load_text(tmp_path: Path):
    p = tmp_path / "sample.txt"
    p.write_text("Name: Test User\nEmail: user@example.com", encoding="utf-8")
    docs = load_paths([p])
    assert len(docs) == 1
    assert "user@example.com" in docs[0].content


def test_load_docx(tmp_path: Path):
    try:
        import docx  # noqa: F401
    except Exception:
        return  # skip if not installed
    p = tmp_path / "sample.docx"
    from docx import Document

    d = Document()
    d.add_paragraph("Name: Test User")
    d.add_paragraph("Email: user@example.com")
    d.save(str(p))

    docs = load_paths([p])
    assert len(docs) == 1
    assert "Test User" in docs[0].content
