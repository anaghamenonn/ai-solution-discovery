import io

import pymupdf
import pytest
from docx import Document

from app.parsers.base import ExtractionError
from app.parsers.docx_parser import DocxParser
from app.parsers.pdf_parser import PdfParser
from app.parsers.text_parser import TextParser
from app.parsers.web_parser import WebParser
from app.services import extraction_service
from app.services.extraction_service import UnsupportedFileTypeError


def _make_pdf_bytes(text: str) -> bytes:
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), text)
    data = doc.tobytes()
    doc.close()
    return data


def _make_docx_bytes(paragraphs: list[str]) -> bytes:
    doc = Document()
    for para in paragraphs:
        doc.add_paragraph(para)
    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()


def test_pdf_parser_extracts_text():
    pdf_bytes = _make_pdf_bytes("Employee requests are tracked in Excel.")
    result = PdfParser().parse(pdf_bytes, "process.pdf")
    assert "Excel" in result.text
    assert result.metadata["page_count"] == 1


def test_pdf_parser_rejects_invalid_pdf():
    with pytest.raises(ExtractionError):
        PdfParser().parse(b"not a real pdf", "broken.pdf")


def test_docx_parser_extracts_paragraphs_and_tables():
    docx_bytes = _make_docx_bytes(["Manager approves requests manually.", "Second paragraph."])
    result = DocxParser().parse(docx_bytes, "process.docx")
    assert "Manager approves requests manually." in result.text
    assert result.metadata["paragraph_count"] == 2


def test_docx_parser_rejects_empty_document():
    docx_bytes = _make_docx_bytes([])
    with pytest.raises(ExtractionError):
        DocxParser().parse(docx_bytes, "empty.docx")


def test_text_parser_extracts_utf8_text():
    result = TextParser().parse("Hello team, please submit requests here.".encode("utf-8"), "notes.txt")
    assert "submit requests" in result.text


def test_text_parser_rejects_empty_file():
    with pytest.raises(ExtractionError):
        TextParser().parse(b"   \n  ", "empty.txt")


def test_web_parser_extracts_visible_text():
    html = b"""
    <html><head><title>Client Process</title><script>ignoreMe()</script></head>
    <body><h1>Employee Requests</h1><p>Submitted via email today.</p></body></html>
    """
    result = WebParser().parse(html, "https://example.com/process")
    assert "Employee Requests" in result.text
    assert "Submitted via email today." in result.text
    assert "ignoreMe" not in result.text
    assert result.metadata["title"] == "Client Process"


def test_detect_source_type_supported_extensions():
    assert extraction_service.detect_source_type("notes.txt").value == "txt"
    assert extraction_service.detect_source_type("report.PDF").value == "pdf"
    assert extraction_service.detect_source_type("screenshot.png").value == "image"


def test_detect_source_type_rejects_unsupported_extension():
    with pytest.raises(UnsupportedFileTypeError):
        extraction_service.detect_source_type("archive.zip")


def test_extract_file_rejects_empty_content():
    with pytest.raises(ExtractionError):
        extraction_service.extract_file(b"", "empty.txt", extraction_service.SourceType.TXT)
