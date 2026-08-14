import json

import pytest
from pydantic import ValidationError

from app.schemas.analysis import BusinessAnalysis
from app.services.ai_service import AIProvider, AIService, AIServiceError

VALID_ANALYSIS = {
    "business_goal": "Centralize and speed up employee request handling.",
    "current_process": [
        {"step": "Employee emails or WhatsApps a request to their manager.", "source_references": []}
    ],
    "pain_points": [{"description": "Requests are tracked manually in Excel.", "source_references": []}],
    "requirements": [
        {"description": "System must let employees submit requests online.", "type": "functional", "source_references": []}
    ],
    "missing_information": ["No SLA for approval turnaround was mentioned."],
    "process_improvements": [
        {
            "area": "Submission",
            "current": "Email/WhatsApp",
            "proposed": "Web form",
            "benefit": "Single channel, less duplication.",
        }
    ],
    "user_roles": [{"name": "Employee", "description": "Submits requests."}],
    "modules": [{"name": "Request Management", "description": "Create/track requests."}],
    "screens": [{"name": "My Requests", "description": "List of submitted requests."}],
    "application_flow": ["Employee creates request", "Manager approves or rejects"],
    "assumptions": ["Assumed a single manager approves each request."],
    "contradictions": [],
}


def test_business_analysis_accepts_valid_payload():
    analysis = BusinessAnalysis.model_validate(VALID_ANALYSIS)
    assert analysis.business_goal.startswith("Centralize")
    assert analysis.pain_points[0].description == "Requests are tracked manually in Excel."


def test_business_analysis_rejects_missing_required_field():
    payload = dict(VALID_ANALYSIS)
    del payload["business_goal"]
    with pytest.raises(ValidationError):
        BusinessAnalysis.model_validate(payload)


def test_business_analysis_rejects_wrong_requirement_type():
    payload = json.loads(json.dumps(VALID_ANALYSIS))
    payload["requirements"][0]["type"] = "urgent"  # not a valid literal
    with pytest.raises(ValidationError):
        BusinessAnalysis.model_validate(payload)


class _ScriptedProvider(AIProvider):
    """Returns a scripted sequence of responses, one per call."""

    def __init__(self, responses: list[str]) -> None:
        self._responses = responses
        self.calls = 0

    def complete_json(self, system_prompt: str, user_prompt: str) -> str:
        response = self._responses[self.calls]
        self.calls += 1
        return response


def test_ai_service_returns_valid_analysis_on_first_try():
    provider = _ScriptedProvider([json.dumps(VALID_ANALYSIS)])
    service = AIService(provider, max_retries=2)
    result = service.analyze("system", "user")
    assert result.business_goal == VALID_ANALYSIS["business_goal"]
    assert provider.calls == 1


def test_ai_service_retries_after_invalid_json_then_succeeds():
    provider = _ScriptedProvider(["not json at all", json.dumps(VALID_ANALYSIS)])
    service = AIService(provider, max_retries=2)
    result = service.analyze("system", "user")
    assert result.business_goal == VALID_ANALYSIS["business_goal"]
    assert provider.calls == 2


def test_ai_service_raises_after_exhausting_retries():
    provider = _ScriptedProvider(["not json", "still not json", "nope"])
    service = AIService(provider, max_retries=2)
    with pytest.raises(AIServiceError):
        service.analyze("system", "user")
    assert provider.calls == 3
