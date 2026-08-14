"""Plain-text extraction (TXT uploads, WhatsApp exports, meeting notes, ...)."""
from __future__ import annotations

from app.parsers.base import DocumentParser, ExtractionError, ParsedContent


class TextParser(DocumentParser):
    def parse(self, content: bytes, filename: str) -> ParsedContent:
        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError:
            text = content.decode("latin-1", errors="replace")

        text = text.strip()
        if not text:
            raise ExtractionError(f"'{filename}' is empty.")
        return ParsedContent(text=text, metadata={"char_count": len(text)})
