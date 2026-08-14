"""Shared parser interface for all document/source types."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


class ExtractionError(Exception):
    """Raised when a source's text cannot be extracted (bad file, empty, etc.)."""


@dataclass
class ParsedContent:
    text: str
    metadata: dict = field(default_factory=dict)


class DocumentParser(ABC):
    @abstractmethod
    def parse(self, content: bytes, filename: str) -> ParsedContent:
        """Extract normalized text + metadata from raw bytes."""
