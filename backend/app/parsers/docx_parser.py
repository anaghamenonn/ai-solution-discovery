"""DOCX text extraction using python-docx."""
from __future__ import annotations

import io

from docx import Document

from app.parsers.base import DocumentParser, ExtractionError, ParsedContent


class DocxParser(DocumentParser):
    def parse(self, content: bytes, filename: str) -> ParsedContent:
        try:
            doc = Document(io.BytesIO(content))
        except Exception as exc:
            raise ExtractionError(f"Could not open DOCX '{filename}': {exc}") from exc

        lines = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                cells = [c.text.strip() for c in row.cells if c.text.strip()]
                if cells:
                    lines.append(" | ".join(cells))

        text = "\n".join(lines)
        if not text:
            raise ExtractionError(f"No extractable text found in DOCX '{filename}'.")
        return ParsedContent(text=text, metadata={"paragraph_count": len(lines)})
