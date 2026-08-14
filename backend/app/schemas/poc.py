from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.poc import RequestCategory, RequestPriority, RequestStatus


class PocRequestCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    category: RequestCategory
    description: str = Field(min_length=1, max_length=4000)
    priority: RequestPriority = RequestPriority.MEDIUM
    requester: str = Field(min_length=1, max_length=120)


class PocRequestDecision(BaseModel):
    comment: str | None = Field(default=None, max_length=2000)


class PocOverviewResponse(BaseModel):
    """Static description of the Employee Request Management POC plus live counts."""

    title: str
    description: str
    categories: list[str]
    priorities: list[str]
    statuses: list[str]
    total_requests: int
    submitted_count: int
    approved_count: int
    rejected_count: int


class PocRequestResponse(BaseModel):
    id: str
    project_id: str
    title: str
    category: RequestCategory
    description: str
    priority: RequestPriority
    status: RequestStatus
    requester: str
    manager_comment: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
