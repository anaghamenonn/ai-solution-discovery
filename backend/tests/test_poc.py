def _create_project(client) -> str:
    return client.post("/api/projects", json={"name": "POC Test Co"}).json()["id"]


def _create_request(client, project_id: str) -> dict:
    payload = {
        "title": "Annual leave",
        "category": "leave",
        "description": "5 days off next month.",
        "priority": "medium",
        "requester": "Jane Doe",
    }
    response = client.post(f"/api/projects/{project_id}/poc/requests", json=payload)
    assert response.status_code == 201
    return response.json()


def test_create_poc_request(client):
    project_id = _create_project(client)
    request = _create_request(client, project_id)
    assert request["status"] == "submitted"
    assert request["title"] == "Annual leave"


def test_list_poc_requests(client):
    project_id = _create_project(client)
    _create_request(client, project_id)
    response = client.get(f"/api/projects/{project_id}/poc/requests")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_approve_poc_request(client):
    project_id = _create_project(client)
    request = _create_request(client, project_id)
    response = client.post(
        f"/api/projects/{project_id}/poc/requests/{request['id']}/approve",
        json={"comment": "Approved, enjoy!"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "approved"
    assert body["manager_comment"] == "Approved, enjoy!"


def test_reject_poc_request(client):
    project_id = _create_project(client)
    request = _create_request(client, project_id)
    response = client.post(
        f"/api/projects/{project_id}/poc/requests/{request['id']}/reject",
        json={"comment": "Not enough coverage."},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "rejected"


def test_approve_missing_request_returns_404(client):
    project_id = _create_project(client)
    response = client.post(f"/api/projects/{project_id}/poc/requests/missing-id/approve", json={})
    assert response.status_code == 404


def test_poc_overview_reflects_counts(client):
    project_id = _create_project(client)
    request = _create_request(client, project_id)
    client.post(f"/api/projects/{project_id}/poc/requests/{request['id']}/approve", json={})
    response = client.get(f"/api/projects/{project_id}/poc")
    assert response.status_code == 200
    body = response.json()
    assert body["total_requests"] == 1
    assert body["approved_count"] == 1
