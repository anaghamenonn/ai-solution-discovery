# Architectural Decisions

Short log of the non-obvious calls made while building this POC, and why.

## Analysis stored as JSON, not fully normalized tables

`Analysis.data` stores the whole validated `BusinessAnalysis` payload as one
JSON column instead of separate tables for pain points, requirements, etc.
Pydantic already validates the shape before it's ever written, so a second
relational schema for the same structure would be pure duplication for a POC
that doesn't need to query "all pain points across projects." Trade-off: no
SQL-level querying/filtering of individual findings. Acceptable here; would
be reconsidered if cross-project analytics became a real requirement.

## One analysis per project, no history

Re-running `/analyze` replaces the previous `Analysis` row rather than
versioning it. Simpler data model and UI; the spec's flow is "analyze once,
review, iterate on sources, re-analyze" -- not "compare analysis versions
over time." Noted as a limitation, not silently dropped.

## SQLite fallback for local dev, PostgreSQL for docker-compose

`DATABASE_URL` defaults to a local SQLite file if unset, so the backend runs
immediately without Docker. `docker-compose.yml` + `.env.example` document
PostgreSQL as the intended database (per the required stack), and both
Alembic and SQLAlchemy code are written to be dialect-agnostic (no
Postgres-only column types). The test suite also runs against SQLite for
speed and zero external dependencies.

## AI provider: OpenAI-compatible client behind an interface

The backend environment already had the `openai` SDK installed, and its chat
completions API (with `response_format={"type": "json_object"}`) is a
reasonable default for structured output. Per the spec, the concrete SDK
never leaks past `services/ai_service.py`: everything else depends on the
`AIProvider` interface and the validated `BusinessAnalysis` model.

## Local file storage behind a `FileStorage` interface

Uploaded bytes go to `backend/storage/uploads/` on disk, referenced by a
`file_path` column -- never stored as blobs in PostgreSQL. The interface
(`save`/`read`/`delete`) is the seam for swapping to object storage later.

## Source-type detection by file extension

`extraction_service.detect_source_type` uses the file extension rather than
sniffing content/MIME type. Simpler and sufficient for a POC with a fixed,
small set of supported types; a production version would validate magic
bytes too (see Limitations in the README).

## Image OCR degrades gracefully instead of failing the upload

Tesseract is a system binary, not a Python package, and may not be present
in every environment. `ImageParser` tries `pytesseract` and, if it's
unavailable or finds no text, still saves the source with a placeholder note
instead of rejecting the upload. This matches the assignment's explicit
allowance for "OCR works or has a graceful fallback."

## Website extraction: one GET request, no crawling

`WebParser` fetches exactly one URL and strips it to visible text with
BeautifulSoup. No link-following, no JS rendering, no sitemap traversal --
intentionally, per the spec's instruction to keep this simple.

## No authentication

The POC has no login/roles system. The Employee/Manager "views" in the POC
UI are a toggle, not an auth boundary -- appropriate for a one-week
discovery-to-POC case study, called out explicitly as a limitation rather
than implemented partially/insecurely.

## Frontend routing without a "project switcher" state store

Project context lives entirely in the URL (`/projects/:id`, `/projects/:id/
analysis`, `/projects/:id/poc`) rather than in a global client-side store.
Simpler, shareable/bookmarkable, and avoids adding a state management
library for what TanStack Query's cache + route params already cover.
