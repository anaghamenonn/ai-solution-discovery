import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.api.routes import analysis, documents, poc, projects
from app.core.config import get_settings
from app.core.database import Base, engine
from app.core.exceptions import NotFoundError, ValidationAppError
from app.parsers.base import ExtractionError
from app.services.ai_service import AIServiceError
from app.services.extraction_service import UnsupportedFileTypeError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Convenience for local/dev/demo use so the POC runs without a manual
    # migration step. Alembic (see backend/alembic/) remains the source of
    # truth for schema changes in a real deployment.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="AI Solution Discovery API",
    version="1.0.0",
    description="Turns scattered client information into a structured business "
    "discovery analysis, process improvement plan, and solution blueprint.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _error_response(status_code: int, message: str) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"detail": message})


@app.exception_handler(NotFoundError)
def handle_not_found(request: Request, exc: NotFoundError) -> JSONResponse:
    return _error_response(404, str(exc))


@app.exception_handler(ValidationAppError)
def handle_validation(request: Request, exc: ValidationAppError) -> JSONResponse:
    return _error_response(422, str(exc))


@app.exception_handler(UnsupportedFileTypeError)
def handle_unsupported_file(request: Request, exc: UnsupportedFileTypeError) -> JSONResponse:
    return _error_response(415, str(exc))


@app.exception_handler(ExtractionError)
def handle_extraction_error(request: Request, exc: ExtractionError) -> JSONResponse:
    return _error_response(422, str(exc))


@app.exception_handler(AIServiceError)
def handle_ai_error(request: Request, exc: AIServiceError) -> JSONResponse:
    logger.error("AI service error: %s", exc)
    return _error_response(502, str(exc))


@app.exception_handler(SQLAlchemyError)
def handle_db_error(request: Request, exc: SQLAlchemyError) -> JSONResponse:
    logger.exception("Database error")
    return _error_response(500, "A database error occurred. Please try again.")


@app.exception_handler(Exception)
def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled error")
    return _error_response(500, "An unexpected error occurred.")


app.include_router(projects.router)
app.include_router(documents.router)
app.include_router(analysis.router)
app.include_router(poc.router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
