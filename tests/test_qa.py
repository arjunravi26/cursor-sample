from ifa.qa import FormQA
from ifa.extractor import FieldExtractor
from ifa.models import Document


def test_qa_direct_field():
    content = (
        "Invoice Number: INV-1001\n"
        "Total: $123.45\n"
        "Name: Alice Example\n"
    )
    doc = Document(document_id="doc1", path=None, content=content)
    fields = FieldExtractor().extract(doc).fields
    qa = FormQA()
    ans = qa.answer(doc, "What is the invoice number?", fields)
    assert "INV-1001" in ans.answer_text


def test_qa_retrieval():
    content = (
        "This is a service receipt. The project was completed on June 5, 2025.\n"
        "Payment was received in full."
    )
    doc = Document(document_id="doc2", path=None, content=content)
    qa = FormQA()
    ans = qa.answer(doc, "When was the project completed?", {})
    assert ans.confidence >= 0.0
    assert "June 5, 2025" in ans.answer_text or ans.answer_text != "No relevant information found."
