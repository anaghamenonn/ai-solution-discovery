from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.analysis import AnalysisResponse
from app.services import analysis_service

router = APIRouter(prefix="/api/projects/{project_id}", tags=["analysis"])


@router.post("/analyze", response_model=AnalysisResponse)
def analyze_project(project_id: str, db: Session = Depends(get_db)) -> AnalysisResponse:
    analysis = analysis_service.run_analysis(db, project_id)
    return AnalysisResponse.from_orm_analysis(analysis)


@router.get("/analysis", response_model=AnalysisResponse)
def get_analysis(project_id: str, db: Session = Depends(get_db)) -> AnalysisResponse:
    analysis = analysis_service.get_analysis(db, project_id)
    return AnalysisResponse.from_orm_analysis(analysis)
