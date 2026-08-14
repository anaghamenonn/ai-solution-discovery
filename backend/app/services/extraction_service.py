"""Dispatches raw content to the right parser based on source type."""
from __future__ import annotations

from pathlib import Path

from app.models.document import SourceType
from app.parsers.base import DocumentParser, ExtractionError, ParsedContent
from app.parsers.docx_parser import DocxParser
from app.parsers.image_parser import ImageParser
from app.parsers.pdf_parser import PdfParser
from app.parsers.text_parser import TextParser
from app.parsers.web_parser import WebParser

_EXTENSION_TO_TYPE: dict[str, SourceType] = {
    ".pdf": SourceType.PDF,
    ".docx": SourceType.DOCX,
    ".txt": SourceType.TXT,
    ".png": SourceType.IMAGE,
    ".jpg": SourceType.IMAGE,
    ".jpeg": SourceType.IMAGE,
    ".webp": SourceType.IMAGE,
}

_PARSERS: dict[SourceType, DocumentParser] = {
    SourceType.PDF: PdfParser(),
    SourceType.DOCX: DocxParser(),
    SourceType.TXT: TextParser(),
    SourceType.IMAGE: ImageParser(),
}


class UnsupportedFileTypeError(ExtractionError):
    pass


def detect_source_type(filename: str) -> SourceType:
    ext = Path(filename).suffix.lower()
    source_type = _EXTENSION_TO_TYPE.get(ext)
    if source_type is None:
        supported = ", ".join(sorted({e.lstrip(".") for e in _EXTENSION_TO_TYPE}))
        raise UnsupportedFileTypeError(
            f"Unsupported file type '{ext or filename}'. Supported types: {supported}."
        )
    return source_type


def extract_file(content: bytes, filename: str, source_type: SourceType) -> ParsedContent:
    if not content:
        raise ExtractionError(f"'{filename}' is empty.")
    parser = _PARSERS.get(source_type)
    if parser is None:
        raise UnsupportedFileTypeError(f"No parser available for source type '{source_type}'.")
    return parser.parse(content, filename)


def extract_url(url: str) -> ParsedContent:
    return WebParser().fetch(url)
