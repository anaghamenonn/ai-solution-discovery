"""Simple website text extraction (single page, no crawling)."""
from __future__ import annotations

import httpx
from bs4 import BeautifulSoup

from app.parsers.base import DocumentParser, ExtractionError, ParsedContent

MAX_RESPONSE_BYTES = 3_000_000
MAX_TEXT_CHARS = 20_000
REQUEST_TIMEOUT = 10.0


class WebParser(DocumentParser):
    """Fetches a single URL and extracts its visible text.

    Intentionally simple: one HTTP GET, no link following, no JS rendering.
    """

    def fetch(self, url: str) -> ParsedContent:
        try:
            with httpx.Client(follow_redirects=True, timeout=REQUEST_TIMEOUT) as client:
                response = client.get(
                    url, headers={"User-Agent": "ai-solution-discovery-poc/1.0"}
                )
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise ExtractionError(f"Could not fetch URL '{url}': {exc}") from exc

        content_type = response.headers.get("content-type", "")
        if "html" not in content_type and "text" not in content_type:
            raise ExtractionError(
                f"URL '{url}' returned unsupported content type '{content_type}'."
            )

        return self.parse(response.content[:MAX_RESPONSE_BYTES], url)

    def parse(self, content: bytes, filename: str) -> ParsedContent:
        try:
            soup = BeautifulSoup(content, "html.parser")
        except Exception as exc:
            raise ExtractionError(f"Could not parse HTML from '{filename}': {exc}") from exc

        for tag in soup(["script", "style", "noscript", "svg"]):
            tag.decompose()

        title = ""
        if soup.title and soup.title.string:
            title = soup.title.string.strip()

        raw_text = soup.get_text(separator="\n")
        lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
        text = "\n".join(lines)[:MAX_TEXT_CHARS]

        if not text:
            raise ExtractionError(f"No readable text found at '{filename}'.")

        return ParsedContent(text=text, metadata={"title": title, "url": filename})
