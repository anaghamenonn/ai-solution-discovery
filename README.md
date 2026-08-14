# AI Solution Discovery

A proof of concept that turns scattered client information -- meeting transcripts,
call notes, WhatsApp exports, PDFs, DOCX documents, screenshots, and website
references -- into a structured business discovery analysis, a process
improvement plan, a solution blueprint, and a small working POC of the
proposed application.

Built as a time-boxed technical case study. Intentionally scoped: a complete,
working vertical slice rather than a partially-built enterprise platform.

## Problem

Consultancies gather client information from many disconnected sources --
emails, chat exports, meeting notes, existing documents, screenshots of
legacy tools, a client's website. Turning that into a clear business
understanding, a defensible set of requirements, and a proposed solution is
manual, slow, and inconsistent between analysts. This POC demonstrates an
AI-assisted workflow for that first mile of a project: from raw client
material to a reviewable business analysis and a demonstrable solution
concept, without inventing requirements the client never actually gave you.

## Solution

1. Create a discovery project and attach client sources (files or a URL).
2. Click **Analyze Client Information**. The backend extracts and normalizes
   text from every source, builds a source-aware context, and asks an LLM to
   perform business discovery -- not summarization -- against an explicit
   JSON schema.
3. The AI's structured output is validated with Pydantic before it's ever
   saved, then shown across tabs: Business Understanding, Current Process,
   Pain Points, Requirements, Missing Information, Process Improvement,
   Solution Blueprint, and Sources -- with source references on findings
   where the model could support them.
4. A small working POC (Employee Request Management) demonstrates that the
   proposed solution concept can become real, running software: employees
   submit requests, managers approve or reject them, statuses update live.

## Architecture

```
                     REST (JSON / multipart)
   React (Vite) ───────────────────────────────► FastAPI
   TypeScript                                    app/
   TanStack Query                                 ├── api/routes/   HTTP concerns only
   Axios                                           ├── services/    business logic
                                                    ├── parsers/     source-type extraction
                                                    ├── prompts/     AI prompt construction
                                                    ├── schemas/     Pydantic (API + AI contracts)
                                                    └── models/      SQLAlchemy ORM
                                                          │
                                        ┌─────────────────┼──────────────────┐
                                        │                 │                  │
                                 Local disk         PostgreSQL         AI provider
                                 (uploads)        (SQLAlchemy /        (OpenAI-compatible
                                                    Alembic)            chat completions)
```

See [docs/architecture.md](docs/architecture.md) for the request-flow walkthrough
and layering rules, and [docs/decisions.md](docs/decisions.md) for the reasoning
behind specific choices.

## Tech Stack

**Frontend** -- React + TypeScript + Vite (fast dev/build), Tailwind CSS
(utility styling without a design system to hand-roll), TanStack Query
(server-state caching/mutations without a Redux-style store), Axios, React
Router, Lucide React icons.

**Backend** -- FastAPI (async, typed, auto-generated OpenAPI docs), Pydantic
(request/response *and* AI output validation), SQLAlchemy + Alembic
(ORM + migrations), PostgreSQL.

**AI** -- An OpenAI-compatible chat completions client behind a small
`AIProvider` interface, so the provider can be swapped without touching the
rest of the app. Structured JSON output, validated with Pydantic before
persistence.

**Document processing** -- PyMuPDF (PDF), python-docx (DOCX), native text
handling (TXT), pytesseract/Pillow (image OCR, with graceful fallback if
Tesseract isn't installed), httpx + BeautifulSoup (single-page website text
extraction, intentionally not a crawler).

## Features

- Project-based discovery workspace with 5 source types: PDF, DOCX, TXT,
  image (screenshot), and website URL.
- Local file storage behind a swappable `FileStorage` interface (no blobs in
  Postgres).
- Source-aware AI context: each source is labeled by type/name so the model
  can reason across documents, not just concatenate them.
- Explicit AI discovery prompt: distinguishes source-derived facts from
  assumptions, flags missing information, and reports contradictions between
  sources instead of silently picking one.
- Pydantic-validated structured analysis with source references on findings.
- Process improvement view (current → proposed, what's simplified/automated).
- Solution blueprint view (roles, modules, screens, application flow).
- Working Employee Request Management POC: create/submit requests (employee
  view), approve/reject with live status updates (manager view).
- Centralized error handling with user-friendly messages; no raw exceptions
  or API keys ever reach the frontend.
- Backend test suite (37 tests) covering parsers, schema validation, AI
  service retry logic, and every API route, with the AI provider mocked.

## AI Approach

- **Document processing**: each source type has a dedicated parser
  (`app/parsers/`) implementing one interface (`bytes → text + metadata`).
  Extraction happens once, at ingestion time, and the result is stored on the
  `Source` row -- analysis reuses it rather than re-parsing.
- **Source-aware context**: `app/prompts/business_analysis.py` lays every
  source out as a labeled `SOURCE N / Type / Name / CONTENT` block so the
  model can cross-reference documents (e.g. what the meeting transcript says
  vs. what the process document says) instead of summarizing each in
  isolation.
- **Structured output**: the model is instructed to return one JSON object
  matching an explicit schema (business goal, current process, pain points,
  requirements, missing information, process improvements, roles, modules,
  screens, application flow, assumptions, contradictions) -- no free text.
- **Validation**: the raw JSON is parsed and validated against the Pydantic
  `BusinessAnalysis` model. Invalid JSON or a schema mismatch triggers a
  retry (`AI_MAX_RETRIES`); if every attempt fails, the request fails loudly
  with a clear error and **nothing is saved** -- the app never persists
  unvalidated AI output.
- **Business discovery, not summarization**: the prompt explicitly instructs
  the model to reconstruct the current process, extract requirements,
  identify pain points, flag missing information, distinguish assumptions
  from facts, and report contradictions between sources -- and to invent
  nothing not supported by the sources.
- **Process improvement & solution generation**: the same structured pass
  also produces practical process improvements and a proposed application
  structure (roles/modules/screens/flow), so discovery and solutioning share
  one grounded context instead of being separate, disconnected prompts.

## Project Structure

```
backend/
  app/
    api/routes/     HTTP endpoints (projects, documents, analysis, poc)
    core/           config, database session, exceptions, id helpers
    models/         SQLAlchemy ORM models
    schemas/        Pydantic models (API I/O + AI output contract)
    services/       business logic (projects, documents, extraction, AI, analysis, poc, storage)
    parsers/        one parser per source type
    prompts/        AI prompt construction
  alembic/          migrations (initial schema included)
  tests/            pytest suite, AI provider mocked
  storage/          local file storage (git-ignored; created at runtime)
frontend/
  src/
    components/     FileUploader, AnalysisCard, ProcessFlow, SolutionBlueprint, SourceReference
    pages/           DiscoveryPage, AnalysisPage, POCPage
    services/api.ts  typed Axios client
    types/           TypeScript types mirroring the backend schemas
sample-data/        realistic demo client materials (see below)
docs/                architecture.md, decisions.md
docker-compose.yml   local PostgreSQL
```

## Setup

Prerequisites: Python 3.12+, Node.js 18+, Docker (for PostgreSQL; optional --
see below), and an API key for an OpenAI-compatible LLM provider (only
needed to actually run analysis).

```bash
# 1. Database (optional -- see "Running without Docker")
docker compose up -d

# 2. Backend
cd backend
python -m venv venv
venv\Scripts\activate            # Windows
# source venv/bin/activate       # macOS/Linux
pip install -r requirements.txt
copy .env.example .env           # Windows: copy, macOS/Linux: cp
# edit .env: set AI_API_KEY (and DATABASE_URL if using Postgres)
alembic upgrade head              # only needed against Postgres -- see below
uvicorn app.main:app --reload

# 3. Frontend (in a second terminal)
cd frontend
npm install
copy .env.example .env           # optional, defaults to http://localhost:8000
npm run dev
```

Open the frontend at the URL Vite prints (typically `http://localhost:5173`).
The backend serves interactive API docs at `http://localhost:8000/docs`.

## Environment Variables

Backend (`backend/.env`, see `backend/.env.example`):

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | SQLAlchemy connection string. Defaults to a local SQLite file if unset. |
| `AI_API_KEY` | API key for the LLM provider. Required to run analysis. |
| `AI_MODEL` | Model name (e.g. `gpt-4o-mini`). |
| `AI_BASE_URL` | Override for an OpenAI-compatible endpoint other than OpenAI's. |
| `AI_TIMEOUT_SECONDS` / `AI_MAX_RETRIES` | AI call timeout and retry count. |
| `CORS_ORIGINS` | Comma-separated list of allowed frontend origins. |
| `STORAGE_DIR` | Local directory for uploaded file storage. |
| `MAX_UPLOAD_MB` | Max accepted upload size. |

Frontend (`frontend/.env`, see `frontend/.env.example`):

| Variable | Purpose |
|---|---|
| `VITE_API_URL` | Base URL of the backend API. Defaults to `http://localhost:8000`. |

No real credentials are committed anywhere in this repository.

## Running Locally

**Database**: `docker compose up -d` starts PostgreSQL on `localhost:5432`
(user/password/db: `postgres`/`postgres`/`ai_discovery`, matching
`.env.example`). Then apply migrations: `cd backend && alembic upgrade head`.

**Running without Docker**: if `DATABASE_URL` is left unset, the backend
defaults to a local SQLite file (`backend/storage/dev.db`) and creates its
schema automatically on startup -- no Alembic step needed. This is the
fastest path to just see the app running; PostgreSQL via docker-compose is
the intended setup for anything resembling a real deployment.

**Backend**: `cd backend && uvicorn app.main:app --reload` (serves on
`http://localhost:8000`).

**Frontend**: `cd frontend && npm run dev` (serves on `http://localhost:5173`).

## Sample Demo

`sample-data/` contains realistic client materials for **Nova Retail Group**,
a fictional client with an inefficient employee request process -- the
scenario the Employee Request Management POC is modeled on:

- `meeting-transcript.txt` -- a discovery call where the Operations Manager
  describes the current process, pain points, and desired outcome (and
  leaves budget/timeline unspecified, on purpose -- for the AI to flag as
  missing information).
- `whatsapp-export.txt` -- real-looking chat between an employee and their
  manager, showing multi-channel submission, lost/duplicate requests, and a
  direct request for self-service status visibility.
- `process-document.pdf` -- the client's own written process description.
  It deliberately **contradicts** the transcript in two places (documented
  "email-only" policy vs. actual WhatsApp use; "all requests need Director
  sign-off" vs. the manager's account of manager-level approval) so you can
  see the AI's contradiction-detection in action rather than take it on
  faith.
- `current-application.png` -- a mockup screenshot of their current "system"
  (a shared Excel tracker), to exercise the image/OCR ingestion path.

To try it: create a project, upload all four files, click **Analyze Client
Information**, and review the Business Understanding, Process Improvement,
and Solution Blueprint tabs -- then open the POC tab to try the Employee
Request Management flow it's modeled on.

## API

All endpoints are prefixed `/api` except `/health`. Full interactive docs at
`/docs` (Swagger UI) once the backend is running.

```
GET    /health

POST   /api/projects
GET    /api/projects
GET    /api/projects/{project_id}

POST   /api/projects/{project_id}/documents        (multipart file upload)
GET    /api/projects/{project_id}/documents
POST   /api/projects/{project_id}/sources/url

POST   /api/projects/{project_id}/analyze
GET    /api/projects/{project_id}/analysis

GET    /api/projects/{project_id}/poc
POST   /api/projects/{project_id}/poc/requests
GET    /api/projects/{project_id}/poc/requests
POST   /api/projects/{project_id}/poc/requests/{request_id}/approve
POST   /api/projects/{project_id}/poc/requests/{request_id}/reject
```

## Testing

```bash
cd backend
pytest -q
```

37 tests, all passing, no real AI API key required -- the AI provider is
mocked (see `tests/test_analysis.py` and `tests/test_analysis_endpoint.py`).
Coverage includes: health endpoint, PDF/DOCX/TXT/website parsing (including
rejection of empty/invalid/unsupported input), `BusinessAnalysis` schema
validation, AI service retry-then-succeed and retry-exhausted behavior,
project creation/listing/lookup, document upload (including 404/415/422
error paths), and the full POC request lifecycle (create, list, approve,
reject).

Frontend build/lint:

```bash
cd frontend
npm run build   # tsc -b && vite build
npm run lint     # oxlint
```

## Architectural Decisions

See [docs/decisions.md](docs/decisions.md) for the full log. Highlights:
analysis is stored as one validated JSON payload per project rather than
fully normalized tables; SQLite is the zero-setup local default while
PostgreSQL (via docker-compose) is the documented target; the AI provider
and file storage are both behind narrow interfaces so either can be swapped
without touching calling code; OCR degrades gracefully rather than failing
uploads when Tesseract isn't installed.

## Assumptions

These are assumptions made to fill gaps the assignment didn't specify --
distinct from the sample data's *own* internal assumptions (which the AI
itself is instructed to label as such, not treat as fact):

- A single AI-generated analysis per project is sufficient for this POC; no
  version history or diffing between re-analyses.
- "At least 3 source types" from the assignment is satisfied generously --
  all 5 listed types (PDF, DOCX, TXT, image, URL) are implemented.
- No authentication was specified as required, and none blocks any endpoint;
  the Employee/Manager toggle in the POC is a view switch, not an auth
  boundary.
- The Employee Request Management POC is deliberately not wired to the AI
  analysis output (e.g. its categories aren't dynamically generated from
  the blueprint) -- it demonstrates that the *type* of solution the AI
  proposes can become real software, not a code generator from the JSON.

## Limitations

Honest, POC-appropriate gaps:

- No authentication, authorization, or multi-tenant isolation -- anyone with
  the URL can see and act on any project.
- OCR requires the Tesseract binary on the host; if it's absent, image
  sources are still saved but with a placeholder note instead of extracted
  text (by design -- see docs/decisions.md -- but worth knowing before a demo).
- Website extraction is a single-page fetch, not a crawler, and won't
  execute JavaScript-rendered content.
- No background job queue -- document parsing and AI analysis run
  synchronously in the request; a large batch of sources or a slow AI
  response will hold the HTTP connection open.
- One analysis per project; re-analyzing overwrites the previous result.
- No rate limiting, audit trail, or observability/monitoring.
- Upload size is capped (`MAX_UPLOAD_MB`) but content-type sniffing beyond
  file extension is not implemented.

## Future Improvements

Beyond this POC's scope, but the natural next steps for a production system:

- Object storage (S3/GCS/Azure Blob) behind the existing `FileStorage`
  interface instead of local disk.
- Background job processing (e.g. a task queue) for document parsing and AI
  analysis, with progress/status polling instead of a synchronous request.
- Authentication and role-based access control (real Employee/Manager roles,
  not a UI toggle).
- Analysis version history and diffing between re-analyses.
- Stronger OCR (layout-aware extraction, table detection in screenshots).
- Vector search / RAG for projects with large document collections, instead
  of sending full extracted text in-context.
- Audit trail of who changed what, when (requests, sources, re-analyses).
- Production deployment: containerized backend/frontend, managed Postgres,
  secrets management, structured logging and monitoring.
