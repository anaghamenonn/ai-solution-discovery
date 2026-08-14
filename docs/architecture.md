# Architecture

## System overview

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

## Request flow: Analyze

1. `POST /api/projects/{id}/analyze` (`app/api/routes/analysis.py`) delegates to
   `analysis_service.run_analysis`.
2. The service loads every `Source` row for the project (already-extracted text
   + metadata from ingestion time -- no re-parsing happens here).
3. `prompts/business_analysis.py` builds a system prompt (the discovery rules)
   and a user prompt that lays sources out as `SOURCE 1 / Type / Name / CONTENT`
   blocks, so the model can reason across documents together.
4. `services/ai_service.py` sends both to the configured `AIProvider`, retries
   on transport or JSON/schema failures (`AI_MAX_RETRIES`), and returns a
   validated `BusinessAnalysis` Pydantic model -- or raises `AIServiceError`.
   Nothing invalid is ever persisted.
5. The validated analysis is stored as one `Analysis` row (JSON payload) and
   returned to the frontend, which renders it across the Analysis page's tabs.

## Layering rules

- **api/routes** -- HTTP only: parse request, call a service, map the result/
  exception to a response. No business logic, no SQL, no parsing.
- **services** -- business logic and orchestration. Depend on models, schemas,
  parsers, and the AI service; never on FastAPI request/response objects.
- **parsers** -- one class per source type, all implementing `DocumentParser`.
  Pure functions of bytes → `ParsedContent` (text + metadata). No DB access.
- **prompts** -- string templates only. No I/O.
- **schemas** -- Pydantic models for both API I/O and the AI's structured
  output. The AI schema (`schemas/analysis.py`) is the enforced contract
  between the LLM and the database.
- **models** -- SQLAlchemy ORM/persistence only.

## Storage abstraction

Uploaded file bytes are never stored in PostgreSQL. `services/storage_service.py`
defines a small `FileStorage` interface (`save` / `read` / `delete`) with a
`LocalFileStorage` implementation for the POC. Swapping to S3/GCS later means
adding one new class -- nothing in `document_service.py` or the API layer
would change.

## AI provider abstraction

`services/ai_service.py` defines `AIProvider` (one method: `complete_json`).
The shipped `OpenAIProvider` implementation uses an OpenAI-compatible chat
completions API with structured JSON output. `AIService` wraps whichever
provider is injected with retry + Pydantic validation logic, so the retry/
validation behavior is provider-independent. Swapping providers means writing
one new `AIProvider` subclass.

## Data model

- `Project` 1--N `Source` (uploaded/URL sources, with extracted text + metadata)
- `Project` 1--1 `Analysis` (latest structured analysis; re-running analysis
  replaces the previous one -- there is no analysis history in this POC)
- `Project` 1--N `PocRequest` (the Employee Request Management demo data)

See `docs/decisions.md` for the reasoning behind these choices.
