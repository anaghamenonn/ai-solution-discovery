from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.poc import PocRequest, RequestCategory, RequestPriority, RequestStatus
from app.schemas.poc import PocOverviewResponse, PocRequestCreate, PocRequestDecision
from app.services import project_service

POC_TITLE = "Employee Request Management"
POC_DESCRIPTION = (
    "A small vertical slice proving the proposed solution: employees submit "
    "requests (leave, expense, equipment, IT access), managers review and "
    "approve or reject them, and status updates flow back to the employee."
)


def get_overview(db: Session, project_id: str) -> PocOverviewResponse:
    project_service.get_project(db, project_id)
    requests = db.query(PocRequest).filter(PocRequest.project_id == project_id).all()
    return PocOverviewResponse(
        title=POC_TITLE,
        description=POC_DESCRIPTION,
        categories=[c.value for c in RequestCategory],
        priorities=[p.value for p in RequestPriority],
        statuses=[s.value for s in RequestStatus],
        total_requests=len(requests),
        submitted_count=sum(1 for r in requests if r.status == RequestStatus.SUBMITTED),
        approved_count=sum(1 for r in requests if r.status == RequestStatus.APPROVED),
        rejected_count=sum(1 for r in requests if r.status == RequestStatus.REJECTED),
    )


def create_request(db: Session, project_id: str, payload: PocRequestCreate) -> PocRequest:
    project_service.get_project(db, project_id)
    request = PocRequest(
        project_id=project_id,
        title=payload.title.strip(),
        category=payload.category,
        description=payload.description.strip(),
        priority=payload.priority,
        requester=payload.requester.strip(),
        status=RequestStatus.SUBMITTED,
    )
    db.add(request)
    db.commit()
    db.refresh(request)
    return request


def list_requests(db: Session, project_id: str) -> list[PocRequest]:
    project_service.get_project(db, project_id)
    return (
        db.query(PocRequest)
        .filter(PocRequest.project_id == project_id)
        .order_by(PocRequest.created_at.desc())
        .all()
    )


def _get_request(db: Session, project_id: str, request_id: str) -> PocRequest:
    request = (
        db.query(PocRequest)
        .filter(PocRequest.project_id == project_id, PocRequest.id == request_id)
        .one_or_none()
    )
    if request is None:
        raise NotFoundError(f"Request '{request_id}' not found in project '{project_id}'.")
    return request


def approve_request(
    db: Session, project_id: str, request_id: str, payload: PocRequestDecision
) -> PocRequest:
    request = _get_request(db, project_id, request_id)
    request.status = RequestStatus.APPROVED
    request.manager_comment = payload.comment
    db.commit()
    db.refresh(request)
    return request


def reject_request(
    db: Session, project_id: str, request_id: str, payload: PocRequestDecision
) -> PocRequest:
    request = _get_request(db, project_id, request_id)
    request.status = RequestStatus.REJECTED
    request.manager_comment = payload.comment
    db.commit()
    db.refresh(request)
    return request
