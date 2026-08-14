def _create_project(client) -> str:
    return client.post("/api/projects", json={"name": "Doc Test Co"}).json()["id"]


def test_upload_txt_document(client):
    project_id = _create_project(client)
    files = {"file": ("notes.txt", b"Manager approves requests over email.", "text/plain")}
    response = client.post(f"/api/projects/{project_id}/documents", files=files)
    assert response.status_code == 201
    body = response.json()
    assert body["source_type"] == "txt"
    assert "Manager approves" in body["extracted_text"]


def test_upload_unsupported_file_type_returns_415(client):
    project_id = _create_project(client)
    files = {"file": ("archive.zip", b"PK\x03\x04fakezip", "application/zip")}
    response = client.post(f"/api/projects/{project_id}/documents", files=files)
    assert response.status_code == 415


def test_upload_empty_file_returns_422(client):
    project_id = _create_project(client)
    files = {"file": ("empty.txt", b"", "text/plain")}
    response = client.post(f"/api/projects/{project_id}/documents", files=files)
    assert response.status_code == 422


def test_upload_to_missing_project_returns_404(client):
    files = {"file": ("notes.txt", b"some text", "text/plain")}
    response = client.post("/api/projects/missing-id/documents", files=files)
    assert response.status_code == 404


def test_list_documents(client):
    project_id = _create_project(client)
    files = {"file": ("notes.txt", b"Employees submit requests via WhatsApp.", "text/plain")}
    client.post(f"/api/projects/{project_id}/documents", files=files)
    response = client.get(f"/api/projects/{project_id}/documents")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_add_url_source_rejects_invalid_url(client):
    project_id = _create_project(client)
    response = client.post(f"/api/projects/{project_id}/sources/url", json={"url": "not-a-url"})
    assert response.status_code == 422
