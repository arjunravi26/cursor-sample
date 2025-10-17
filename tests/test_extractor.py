from ifa.extractor import FieldExtractor
from ifa.models import Document


def test_basic_extraction():
    content = (
        "Full Name: Test User\n"
        "Email: user@example.com\n"
        "Phone: +1 (222) 333-4444\n"
        "Invoice No: INV-42\n"
        "Amount Due: $99.50\n"
    )
    doc = Document(document_id="x", path=None, content=content)
    extractor = FieldExtractor()
    fields = extractor.extract(doc).fields
    assert fields.get("name") == "Test User"
    assert fields.get("email") == "user@example.com"
    assert fields.get("invoice_number") == "INV-42"
    assert "total_amount" in fields
