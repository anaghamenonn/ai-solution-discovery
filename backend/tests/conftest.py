"""Shared pytest fixtures: an isolated sqlite DB and a TestClient.

Tests never call a real AI provider -- AI_API_KEY is set to a dummy value
here purely so `build_ai_service()` doesn't raise "not configured"; any
test that reaches the AI service mocks it explicitly (see test_analysis.py).
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

_TEST_DB_PATH = Path(tempfile.gettempdir()) / "ai_discovery_test.db"
_TEST_DB_PATH.unlink(missing_ok=True)
os.environ["DATABASE_URL"] = f"sqlite:///{_TEST_DB_PATH.as_posix()}"
os.environ.setdefault("AI_API_KEY", "test-key-not-used")
os.environ.setdefault("STORAGE_DIR", str(Path(tempfile.gettempdir()) / "ai_discovery_test_storage"))

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.core.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(autouse=True)
def _reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)
