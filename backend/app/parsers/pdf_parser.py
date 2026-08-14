"""PDF text extraction using PyMuPDF."""
from __future__ import annotations

import pymupdf

from app.parsers.base import DocumentParser, ExtractionError, ParsedContent


class PdfParser(DocumentParser):
    def parse(self, content: bytes, filename: str) -> ParsedContent:
        try:
            doc = pymupdf.open(stream=content, filetype="pdf")
        except Exception as exc:  # pragma: no cover - PyMuPDF raises various types
            raise ExtractionError(f"Could not open PDF '{filename}': {exc}") from exc

        try:
            pages = [page.get_text().strip() for page in doc]
        finally:
            doc.close()

        text = "\n\n".join(p for p in pages if p)
        if not text:
            raise ExtractionError(
                f"No extractable text found in PDF '{filename}'. It may be a scanned "
                "image without OCR support."
            )
        return ParsedContent(text=text, metadata={"page_count": len(pages)})
