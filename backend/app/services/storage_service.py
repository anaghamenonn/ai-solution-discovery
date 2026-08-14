"""File storage abstraction.

For the POC, files are written to local disk. The interface is deliberately
narrow (save/read/delete raw bytes by key) so a later swap to an object store
(S3, GCS, Azure Blob, ...) only requires a new class implementing
``FileStorage`` -- nothing above this layer needs to change.
"""
from __future__ import annotations

import re
from abc import ABC, abstractmethod
from pathlib import Path

from app.core.config import get_settings


def sanitize_filename(filename: str) -> str:
    """Strip path components and unsafe characters from a client-supplied filename."""
    name = Path(filename).name  # drop any directory traversal components
    name = re.sub(r"[^A-Za-z0-9._-]", "_", name).strip("._") or "file"
    return name[:200]


class FileStorage(ABC):
    @abstractmethod
    def save(self, key: str, content: bytes) -> str:
        """Persist content under ``key`` and return a storage-relative path."""

    @abstractmethod
    def read(self, key: str) -> bytes:
        """Read back content previously stored under ``key``."""

    @abstractmethod
    def delete(self, key: str) -> None:
        """Remove content stored under ``key``, if present."""


class LocalFileStorage(FileStorage):
    def __init__(self, base_dir: Path | None = None) -> None:
        settings = get_settings()
        self.base_dir = base_dir or settings.storage_path / "uploads"
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def _resolve(self, key: str) -> Path:
        path = (self.base_dir / key).resolve()
        if self.base_dir.resolve() not in path.parents and path != self.base_dir.resolve():
            raise ValueError("Invalid storage key")
        return path

    def save(self, key: str, content: bytes) -> str:
        path = self._resolve(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return str(path)

    def read(self, key: str) -> bytes:
        return self._resolve(key).read_bytes()

    def delete(self, key: str) -> None:
        path = self._resolve(key)
        if path.exists():
            path.unlink()


_storage: FileStorage | None = None


def get_storage() -> FileStorage:
    global _storage
    if _storage is None:
        _storage = LocalFileStorage()
    return _storage
