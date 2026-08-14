from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.poc import (
    PocOverviewResponse,
    PocRequestCreate,
    PocRequestDecision,
    PocRequestResponse,
)
from app.services import poc_service

router = APIRouter(prefix="/api/projects/{project_id}/poc", tags=["poc"])


@router.get("", response_model=PocOverviewResponse)
def get_poc_overview(project_id: str, db: Session = Depends(get_db)) -> PocOverviewResponse:
    return poc_service.get_overview(db, project_id)


@router.post("/requests", response_model=PocRequestResponse, status_code=201)
def create_request(
    project_id: str, payload: PocRequestCreate, db: Session = Depends(get_db)
) -> PocRequestResponse:
    request = poc_service.create_request(db, project_id, payload)
    return PocRequestResponse.model_validate(request)


@router.get("/requests", response_model=list[PocRequestResponse])
def list_requests(project_id: str, db: Session = Depends(get_db)) -> list[PocRequestResponse]:
    requests = poc_service.list_requests(db, project_id)
    return [PocRequestResponse.model_validate(r) for r in requests]


@router.post("/requests/{request_id}/approve", response_model=PocRequestResponse)
def approve_request(
    project_id: str,
    request_id: str,
    payload: PocRequestDecision = PocRequestDecision(),
    db: Session = Depends(get_db),
) -> PocRequestResponse:
    request = poc_service.approve_request(db, project_id, request_id, payload)
    return PocRequestResponse.model_validate(request)


@router.post("/requests/{request_id}/reject", response_model=PocRequestResponse)
def reject_request(
    project_id: str,
    request_id: str,
    payload: PocRequestDecision = PocRequestDecision(),
    db: Session = Depends(get_db),
) -> PocRequestResponse:
    request = poc_service.reject_request(db, project_id, request_id, payload)
    return PocRequestResponse.model_validate(request)
