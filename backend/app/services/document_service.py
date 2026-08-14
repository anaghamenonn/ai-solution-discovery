from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import ValidationAppError
from app.core.ids import new_id
from app.models.document import Source, SourceType
from app.parsers.base import ExtractionError
from app.services import extraction_service, project_service
from app.services.storage_service import FileStorage, get_storage, sanitize_filename


def add_file_source(
    db: Session,
    project_id: str,
    filename: str,
    content: bytes,
    storage: FileStorage | None = None,
) -> Source:
    project_service.get_project(db, project_id)  # 404s if the project doesn't exist

    if not content:
        raise ExtractionError(f"'{filename}' is empty.")

    settings = get_settings()
    max_bytes = settings.max_upload_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise ValidationAppError(
            f"'{filename}' exceeds the maximum upload size of {settings.max_upload_mb} MB."
        )

    source_type = extraction_service.detect_source_type(filename)
    parsed = extraction_service.extract_file(content, filename, source_type)

    safe_name = sanitize_filename(filename)
    storage = storage or get_storage()
    file_path = storage.save(f"{project_id}/{new_id()}_{safe_name}", content)

    source = Source(
        project_id=project_id,
        name=safe_name,
        source_type=source_type,
        extracted_text=parsed.text,
        file_path=file_path,
        source_metadata=parsed.metadata,
    )
    db.add(source)
    db.commit()
    db.refresh(source)
    return source


def add_url_source(db: Session, project_id: str, url: str) -> Source:
    project_service.get_project(db, project_id)
    parsed = extraction_service.extract_url(url)

    source = Source(
        project_id=project_id,
        name=parsed.metadata.get("title") or url,
        source_type=SourceType.URL,
        extracted_text=parsed.text,
        file_path=None,
        source_metadata=parsed.metadata,
    )
    db.add(source)
    db.commit()
    db.refresh(source)
    return source


def list_sources(db: Session, project_id: str) -> list[Source]:
    project_service.get_project(db, project_id)
    return (
        db.query(Source)
        .filter(Source.project_id == project_id)
        .order_by(Source.created_at.asc())
        .all()
    )
