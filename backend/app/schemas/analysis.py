"""Pydantic models for the AI business-discovery analysis.

These models are the contract between the AI service and the rest of the
system: the LLM is asked to return JSON matching ``BusinessAnalysis``, and
the response is rejected (never persisted) if it fails validation.
"""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class SourceReference(BaseModel):
    source_id: str
    source_name: str


class ProcessStep(BaseModel):
    step: str
    source_references: list[SourceReference] = Field(default_factory=list)


class PainPoint(BaseModel):
    description: str
    source_references: list[SourceReference] = Field(default_factory=list)


class Requirement(BaseModel):
    description: str
    type: Literal["functional", "non_functional"] = "functional"
    source_references: list[SourceReference] = Field(default_factory=list)


class ProcessImprovement(BaseModel):
    area: str
    current: str
    proposed: str
    benefit: str


class Role(BaseModel):
    name: str
    description: str = ""


class Module(BaseModel):
    name: str
    description: str = ""


class Screen(BaseModel):
    name: str
    description: str = ""


class BusinessAnalysis(BaseModel):
    """The structured output requested from the AI service."""

    business_goal: str
    current_process: list[ProcessStep] = Field(default_factory=list)
    pain_points: list[PainPoint] = Field(default_factory=list)
    requirements: list[Requirement] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
    process_improvements: list[ProcessImprovement] = Field(default_factory=list)
    user_roles: list[Role] = Field(default_factory=list)
    modules: list[Module] = Field(default_factory=list)
    screens: list[Screen] = Field(default_factory=list)
    application_flow: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    contradictions: list[str] = Field(
        default_factory=list, description="Conflicts detected between sources"
    )


class AnalysisResponse(BusinessAnalysis):
    """BusinessAnalysis plus persistence metadata, returned by the API."""

    id: str
    project_id: str
    ai_model: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}

    @classmethod
    def from_orm_analysis(cls, analysis) -> "AnalysisResponse":
        payload = dict(analysis.data)
        payload.update(
            id=analysis.id,
            project_id=analysis.project_id,
            ai_model=analysis.ai_model,
            created_at=analysis.created_at,
        )
        return cls.model_validate(payload)
