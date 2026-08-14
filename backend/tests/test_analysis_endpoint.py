"""End-to-end /analyze flow with the AI provider mocked out."""
from app.services import analysis_service
from tests.test_analysis import VALID_ANALYSIS, BusinessAnalysis


def _create_project_with_source(client) -> str:
    project_id = client.post("/api/projects", json={"name": "Analyze Co"}).json()["id"]
    files = {"file": ("notes.txt", b"Manager approves requests manually over email.", "text/plain")}
    client.post(f"/api/projects/{project_id}/documents", files=files)
    return project_id


def test_analyze_requires_at_least_one_source(client):
    project_id = client.post("/api/projects", json={"name": "Empty Co"}).json()["id"]
    response = client.post(f"/api/projects/{project_id}/analyze")
    assert response.status_code == 422


def test_analyze_returns_structured_analysis(client, monkeypatch):
    project_id = _create_project_with_source(client)

    class _FakeAIService:
        def analyze(self, system_prompt: str, user_prompt: str) -> BusinessAnalysis:
            return BusinessAnalysis.model_validate(VALID_ANALYSIS)

    monkeypatch.setattr(analysis_service, "build_ai_service", lambda: _FakeAIService())

    response = client.post(f"/api/projects/{project_id}/analyze")
    assert response.status_code == 200
    body = response.json()
    assert body["business_goal"] == VALID_ANALYSIS["business_goal"]
    assert body["pain_points"][0]["description"] == VALID_ANALYSIS["pain_points"][0]["description"]

    # GET should now return the saved analysis.
    get_response = client.get(f"/api/projects/{project_id}/analysis")
    assert get_response.status_code == 200
    assert get_response.json()["business_goal"] == VALID_ANALYSIS["business_goal"]


def test_get_analysis_before_running_returns_404(client):
    project_id = _create_project_with_source(client)
    response = client.get(f"/api/projects/{project_id}/analysis")
    assert response.status_code == 404
