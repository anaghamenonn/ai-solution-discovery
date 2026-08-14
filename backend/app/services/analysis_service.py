from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import NotFoundError, ValidationAppError
from app.models.analysis import Analysis
from app.models.document import Source
from app.prompts.business_analysis import SYSTEM_PROMPT, build_user_prompt
from app.services import project_service
from app.services.ai_service import AIService, build_ai_service


def run_analysis(db: Session, project_id: str, ai_service: AIService | None = None) -> Analysis:
    project = project_service.get_project(db, project_id)
    sources = (
        db.query(Source).filter(Source.project_id == project_id).order_by(Source.created_at).all()
    )
    if not sources:
        raise ValidationAppError(
            "This project has no sources yet. Add at least one document, note, or URL "
            "before running analysis."
        )

    source_payload = [
        {
            "id": s.id,
            "name": s.name,
            "source_type": s.source_type,
            "text": s.extracted_text or "",
        }
        for s in sources
    ]
    user_prompt = build_user_prompt(project.name, project.description, source_payload)

    service = ai_service or build_ai_service()
    result = service.analyze(SYSTEM_PROMPT, user_prompt)

    existing = db.query(Analysis).filter(Analysis.project_id == project_id).one_or_none()
    if existing is not None:
        db.delete(existing)
        db.flush()

    analysis = Analysis(
        project_id=project_id,
        business_goal=result.business_goal,
        data=result.model_dump(mode="json"),
        ai_model=get_settings().ai_model,
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    return analysis


def get_analysis(db: Session, project_id: str) -> Analysis:
    project_service.get_project(db, project_id)
    analysis = db.query(Analysis).filter(Analysis.project_id == project_id).one_or_none()
    if analysis is None:
        raise NotFoundError(
            f"No analysis found for project '{project_id}'. Run analysis first."
        )
    return analysis
