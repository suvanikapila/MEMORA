
from datetime import datetime, timezone

from backend.app.exceptions import DuplicateNoteError


def sample_response():

    now = datetime.now(timezone.utc)

    return {
        "note_id": 1,
        "data": {
            "title": "Interview",
            "content": "Prepare ML",
            "source": "note",
            "created_at": now,
            "updated_at": now
        }
    }


def test_home(client):

    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health(client):

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_information(client, monkeypatch):

    monkeypatch.setattr(
        "backend.app.api.notes.create_note",
        lambda db, data, user_id: sample_response()
    )

    response = client.post(
        "/ingest",
        json={
            "title": "Interview",
            "content": "Prepare ML",
            "source": "note"
        }
    )

    assert response.status_code == 201
    assert response.json()["note_id"] == 1


def test_invalid_information(client):

    response = client.post(
        "/ingest",
        json={
            "title": "",
            "content": "Prepare ML"
        }
    )

    assert response.status_code == 422


def test_duplicate_information(client, monkeypatch):

    def raise_duplicate(db, data, user_id):

        raise DuplicateNoteError(
            "Information already exists"
        )

    monkeypatch.setattr(
        "backend.app.api.notes.create_note",
        raise_duplicate
    )

    response = client.post(
        "/ingest",
        json={
            "title": "Interview",
            "content": "Prepare ML"
        }
    )

    assert response.status_code == 409


def test_retrieve_information(client, monkeypatch):

    monkeypatch.setattr(
        "backend.app.api.notes.retrieve_note",
        lambda db, note_id, user_id: sample_response()
    )

    response = client.get("/notes/1")

    assert response.status_code == 200
    assert response.json()["data"]["title"] == "Interview"


def test_note_not_found(client, monkeypatch):

    monkeypatch.setattr(
        "backend.app.api.notes.retrieve_note",
        lambda db, note_id, user_id: None
    )

    response = client.get("/notes/999")

    assert response.status_code == 404


def test_invalid_note_id(client):

    response = client.get("/notes/0")

    assert response.status_code == 422


def test_invalid_limit(client):

    response = client.get("/notes?limit=101")

    assert response.status_code == 422


def test_list_information(client, monkeypatch):

    record = sample_response()

    monkeypatch.setattr(
        "backend.app.api.notes.list_notes",
        lambda db, user_id, source=None, limit=10, category=None, classification_status=None: [
            {
                "note_id": record["note_id"],
                **record["data"]
            }
        ]
    )

    response = client.get("/notes?source=note")

    assert response.status_code == 200
    assert response.json()["count"] == 1


def test_replace_information(client, monkeypatch):

    def fake_replace(db, note_id, data, user_id):

        result = sample_response()
        result["data"].update(data)

        return result

    monkeypatch.setattr(
        "backend.app.api.notes.replace_note",
        fake_replace
    )

    response = client.put(
        "/notes/1",
        json={
            "title": "Updated Interview",
            "content": "Prepare Python",
            "source": "note"
        }
    )

    assert response.status_code == 200
    assert response.json()["data"]["title"] == "Updated Interview"


def test_patch_information(client, monkeypatch):

    def fake_patch(db, note_id, data, user_id):

        result = sample_response()
        result["data"].update(data)

        return result

    monkeypatch.setattr(
        "backend.app.api.notes.patch_note",
        fake_patch
    )

    response = client.patch(
        "/notes/1",
        json={
            "title": "Updated Interview"
        }
    )

    assert response.status_code == 200
    assert response.json()["data"]["title"] == "Updated Interview"
    assert response.json()["data"]["content"] == "Prepare ML"


def test_delete_information(client, monkeypatch):

    monkeypatch.setattr(
        "backend.app.api.notes.delete_note",
        lambda db, note_id, user_id: True
    )

    response = client.delete("/notes/1")

    assert response.status_code == 204
    assert response.content == b""


def test_delete_missing_information(client, monkeypatch):

    monkeypatch.setattr(
        "backend.app.api.notes.delete_note",
        lambda db, note_id, user_id: False
    )

    response = client.delete("/notes/999")

    assert response.status_code == 404
