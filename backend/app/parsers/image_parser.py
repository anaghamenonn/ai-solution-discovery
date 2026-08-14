"""Image/screenshot text extraction via OCR (pytesseract).

OCR requires the Tesseract binary to be installed on the host. Since that
is an external system dependency that may not be present in every
environment, this parser degrades gracefully: if OCR isn't available or
finds no text, the source is still saved with a placeholder note instead
of failing the upload.
"""
from __future__ import annotations

import io
import logging

from PIL import Image, UnidentifiedImageError

from app.parsers.base import DocumentParser, ExtractionError, ParsedContent

logger = logging.getLogger(__name__)

try:
    import pytesseract
except ImportError:  # pragma: no cover - optional dependency
    pytesseract = None


class ImageParser(DocumentParser):
    def parse(self, content: bytes, filename: str) -> ParsedContent:
        try:
            image = Image.open(io.BytesIO(content))
            image.load()
        except UnidentifiedImageError as exc:
            raise ExtractionError(f"'{filename}' is not a readable image file.") from exc
        except Exception as exc:
            raise ExtractionError(f"Could not open image '{filename}': {exc}") from exc

        text = ""
        ocr_available = False
        if pytesseract is not None:
            try:
                text = pytesseract.image_to_string(image).strip()
                ocr_available = True
            except Exception as exc:  # tesseract binary missing/misconfigured
                logger.warning("OCR failed for '%s': %s", filename, exc)

        metadata = {
            "width": image.width,
            "height": image.height,
            "ocr_available": ocr_available,
        }

        if not text:
            text = (
                f"[Screenshot '{filename}' attached as a reference source. "
                "OCR text extraction was unavailable or found no readable text, "
                "so no text content from this image was included in the AI analysis.]"
            )
            metadata["ocr_text_found"] = False
        else:
            metadata["ocr_text_found"] = True

        return ParsedContent(text=text, metadata=metadata)
