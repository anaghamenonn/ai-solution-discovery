from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.document import SourceResponse, UrlSourceCreate
from app.services import document_service

router = APIRouter(prefix="/api/projects/{project_id}", tags=["documents"])


@router.post("/documents", response_model=SourceResponse, status_code=201)
async def upload_document(
    project_id: str, file: UploadFile = File(...), db: Session = Depends(get_db)
) -> SourceResponse:
    content = await file.read()
    source = document_service.add_file_source(db, project_id, file.filename or "upload", content)
    return SourceResponse.model_validate(source)


@router.get("/documents", response_model=list[SourceResponse])
def list_documents(project_id: str, db: Session = Depends(get_db)) -> list[SourceResponse]:
    sources = document_service.list_sources(db, project_id)
    return [SourceResponse.model_validate(s) for s in sources]


@router.post("/sources/url", response_model=SourceResponse, status_code=201)
def add_url_source(
    project_id: str, payload: UrlSourceCreate, db: Session = Depends(get_db)
) -> SourceResponse:
    source = document_service.add_url_source(db, project_id, payload.url)
    return SourceResponse.model_validate(source)
