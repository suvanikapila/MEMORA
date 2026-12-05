
import pytest

from datetime import datetime, timezone

from backend.app.models.user import User
from backend.app.utils.security import create_access_token
from backend.app.services.auth_service import DuplicateUserError


def sample_user():

    return User(
        user_id=1,
        email="usera@example.com",
        password_hash="mock_hash",
        is_active=True,
        created_at=datetime.now(timezone.utc)
    )


def test_register(anonymous_client, monkeypatch):

    monkeypatch.setattr(
        "backend.app.api.auth.register_user",
        lambda db, email, password: sample_user()
    )

    response = anonymous_client.post(
        "/auth/register",
        json={
            "email": "usera@example.com",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 201
    assert "password_hash" not in response.json()


def test_duplicate_registration(
    anonymous_client, monkeypatch
):

    def raise_duplicate(db, email, password):

        raise DuplicateUserError(
            "Email already registered"
        )

    monkeypatch.setattr(
        "backend.app.api.auth.register_user",
        raise_duplicate
    )

    response = anonymous_client.post(
        "/auth/register",
        json={
            "email": "usera@example.com",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 409


def test_invalid_email(anonymous_client):

    response = anonymous_client.post(
        "/auth/register",
        json={
            "email": "invalid-email",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 422


def test_short_password(anonymous_client):

    response = anonymous_client.post(
        "/auth/register",
        json={
            "email": "usera@example.com",
            "password": "123"
        }
    )

    assert response.status_code == 422


def test_successful_login(
    anonymous_client, monkeypatch
):

    monkeypatch.setattr(
        "backend.app.api.auth.authenticate_user",
        lambda db, email, password: sample_user()
    )

    response = anonymous_client.post(
        "/auth/login",
        data={
            "username": "usera@example.com",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_failed_login(
    anonymous_client, monkeypatch
):

    monkeypatch.setattr(
        "backend.app.api.auth.authenticate_user",
        lambda db, email, password: None
    )

    response = anonymous_client.post(
        "/auth/login",
        data={
            "username": "usera@example.com",
            "password": "WrongPassword"
        }
    )

    assert response.status_code == 401


@pytest.mark.parametrize(
    "method,path,body",
    [
        ("GET", "/notes", None),
        ("GET", "/notes/1", None),
        ("GET", "/auth/me", None),
        ("DELETE", "/notes/1", None),
        ("POST", "/ingest", {
            "title": "Test",
            "content": "Test content"
        }),
        ("PUT", "/notes/1", {
            "title": "Test",
            "content": "Test content"
        }),
        ("PATCH", "/notes/1", {
            "title": "Updated"
        })
    ]
)
def test_protected_endpoints(
    anonymous_client, method, path, body
):

    response = anonymous_client.request(
        method,
        path,
        json=body
    )

    assert response.status_code == 401


def test_invalid_bearer_token(anonymous_client):

    response = anonymous_client.get(
        "/notes",
        headers={
            "Authorization": "Bearer invalid-token"
        }
    )

    assert response.status_code == 401


def test_authenticated_profile(
    anonymous_client, mock_db
):

    mock_db.get.return_value = sample_user()

    token = create_access_token(1)

    response = anonymous_client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json()["user_id"] == 1
    assert "password_hash" not in response.json()


def test_inactive_user(anonymous_client, mock_db):

    user = sample_user()
    user.is_active = False

    mock_db.get.return_value = user

    response = anonymous_client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {create_access_token(1)}"
        }
    )

    assert response.status_code == 401


def test_missing_user(anonymous_client, mock_db):

    mock_db.get.return_value = None

    response = anonymous_client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {create_access_token(1)}"
        }
    )

    assert response.status_code == 401
