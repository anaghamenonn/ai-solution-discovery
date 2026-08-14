from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.models.document import SourceType


class UrlSourceCreate(BaseModel):
    url: str = Field(min_length=1, max_length=2000)

    @field_validator("url")
    @classmethod
    def must_be_http_url(cls, value: str) -> str:
        value = value.strip()
        if not (value.startswith("http://") or value.startswith("https://")):
            raise ValueError("URL must start with http:// or https://")
        return value


class SourceResponse(BaseModel):
    id: str
    project_id: str
    name: str
    source_type: SourceType
    extracted_text: str | None
    source_metadata: dict
    created_at: datetime

    model_config = {"from_attributes": True}


class SourceSummary(BaseModel):
    """Lightweight view used in lists where full extracted text is unnecessary."""

    id: str
    name: str
    source_type: SourceType
    created_at: datetime
    text_length: int

    model_config = {"from_attributes": True}
