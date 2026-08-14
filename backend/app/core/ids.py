"""Shared helpers for generating string primary keys."""
import uuid


def new_id() -> str:
    return uuid.uuid4().hex
