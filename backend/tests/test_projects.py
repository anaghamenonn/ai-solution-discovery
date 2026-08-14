def test_create_project(client):
    response = client.post("/api/projects", json={"name": "Acme Corp", "description": "Employee requests"})
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Acme Corp"
    assert body["id"]


def test_create_project_requires_name(client):
    response = client.post("/api/projects", json={"description": "no name"})
    assert response.status_code == 422


def test_list_projects(client):
    client.post("/api/projects", json={"name": "Project A"})
    client.post("/api/projects", json={"name": "Project B"})
    response = client.get("/api/projects")
    assert response.status_code == 200
    names = {p["name"] for p in response.json()}
    assert {"Project A", "Project B"}.issubset(names)


def test_get_project_detail(client):
    created = client.post("/api/projects", json={"name": "Detail Co"}).json()
    response = client.get(f"/api/projects/{created['id']}")
    assert response.status_code == 200
    body = response.json()
    assert body["source_count"] == 0
    assert body["has_analysis"] is False


def test_get_missing_project_returns_404(client):
    response = client.get("/api/projects/does-not-exist")
    assert response.status_code == 404
