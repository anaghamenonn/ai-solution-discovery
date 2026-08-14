"""Prompt construction for the business-discovery analysis.

The AI's job is discovery, not summarization: reconstruct the client's
process, find pain points and gaps, and propose an application structure --
grounded only in what the sources actually say.
"""
from __future__ import annotations

from app.models.document import SourceType

SOURCE_TYPE_LABELS: dict[SourceType, str] = {
    SourceType.PDF: "Process Document (PDF)",
    SourceType.DOCX: "Document (DOCX)",
    SourceType.TXT: "Text Note / Transcript",
    SourceType.IMAGE: "Screenshot",
    SourceType.URL: "Website Reference",
}

JSON_SCHEMA_TEMPLATE = """{
  "business_goal": "string - the client's core objective, in one or two sentences",
  "current_process": [
    {"step": "string describing one step of the current process, in order",
     "source_references": [{"source_id": "string", "source_name": "string"}]}
  ],
  "pain_points": [
    {"description": "string", "source_references": [{"source_id": "string", "source_name": "string"}]}
  ],
  "requirements": [
    {"description": "string", "type": "functional" | "non_functional",
     "source_references": [{"source_id": "string", "source_name": "string"}]}
  ],
  "missing_information": ["string - information needed but not present in any source"],
  "process_improvements": [
    {"area": "string", "current": "string", "proposed": "string", "benefit": "string"}
  ],
  "user_roles": [{"name": "string", "description": "string"}],
  "modules": [{"name": "string", "description": "string"}],
  "screens": [{"name": "string", "description": "string"}],
  "application_flow": ["string - one ordered step of the proposed application flow"],
  "assumptions": ["string - explicitly labeled assumption, not stated in any source"],
  "contradictions": ["string - a conflict found between two or more sources, described plainly"]
}"""

SYSTEM_PROMPT = f"""You are a senior business analyst performing AI-assisted business \
discovery for a software consultancy. You are given raw client materials \
(meeting transcripts, chat exports, process documents, screenshots, website text) \
for one client project. Your job is business discovery, not summarization:

1. Understand the client's core objective.
2. Reconstruct their CURRENT process, step by step.
3. Identify concrete pain points in that process.
4. Extract functional and non-functional requirements.
5. Identify information that is missing or unclear given the sources.
6. Suggest practical, proportionate process improvements.
7. Propose an application structure (roles, modules, screens, flow) that \
would address the goal.

Rules you must follow strictly:
- Use only information supported by the provided sources. Do not invent \
business requirements, features, or facts not present in the sources.
- Clearly distinguish assumptions from source-derived facts. Anything you \
infer rather than read directly must go in "assumptions", never elsewhere.
- If sources conflict with each other, report the conflict in \
"contradictions" instead of silently picking one version.
- If something important is not covered by any source, list it in \
"missing_information" rather than guessing.
- Prefer practical, concrete recommendations over generic best practices.
- Whenever an item (current_process step, pain_point, requirement) is \
clearly supported by a specific source, include that source's id and name \
in "source_references". Leave it empty only if no single source supports it.
- Respond with ONLY a single JSON object -- no markdown fences, no prose \
before or after it -- matching exactly this shape:

{JSON_SCHEMA_TEMPLATE}
"""


def build_source_context(sources: list[dict]) -> str:
    """Build the source-aware context block sent to the model.

    Each item in `sources` is expected to have: id, name, source_type, text.
    """
    blocks = []
    for idx, source in enumerate(sources, start=1):
        label = SOURCE_TYPE_LABELS.get(source["source_type"], str(source["source_type"]))
        blocks.append(
            f"SOURCE {idx}\n"
            f"id: {source['id']}\n"
            f"Type: {label}\n"
            f"Name: {source['name']}\n\n"
            f"CONTENT:\n{source['text']}\n"
        )
    return "\n---\n".join(blocks)


def build_user_prompt(project_name: str, project_description: str | None, sources: list[dict]) -> str:
    header = f'Client project: "{project_name}"'
    if project_description:
        header += f"\nProject description: {project_description}"

    return (
        f"{header}\n\n"
        f"You have {len(sources)} source document(s) for this client below. "
        "Reason across all of them together; a fact may only become clear when "
        "combining two sources.\n\n"
        f"{build_source_context(sources)}\n\n"
        "Now produce the JSON analysis described in your instructions."
    )
