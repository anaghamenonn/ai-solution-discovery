"""Domain-level exceptions, mapped to HTTP responses by main.py's handlers."""


class NotFoundError(Exception):
    """Raised when a requested resource does not exist."""


class ValidationAppError(Exception):
    """Raised for request-level validation failures not covered by Pydantic."""
