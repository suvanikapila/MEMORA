
import pytest

from datetime import datetime, timezone

from backend.app.models.user import User
from backend.app.utils.security import create_access_token
from backend.app.services.auth_service import DuplicateUserError


# ==========================================
# TEST HELPERS
# ==========================================

def sample_user(full_name=None):

    return User(
        user_id=1,
        full_name=full_name,
        email="usera@example.com",
        password_hash="mock_hash",
        is_active=True,
        created_at=datetime.now(timezone.utc)
    )


def auth_headers():

    return {
        "Authorization": f"Bearer {create_access_token(1)}"
    }


# ==========================================
# REGISTRATION TESTS
# ==========================================

def test_register(anonymous_client, monkeypatch):

    monkeypatch.setattr(
        "backend.app.api.auth.register_user",
        lambda db, email, password, full_name=None:
            sample_user(full_name)
    )

    response = anonymous_client.post(
        "/auth/register",
        json={
            "email": "usera@example.com",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["email"] == "usera@example.com"
    assert data["full_name"] is None
    assert "password_hash" not in data
    assert "password" not in data


def test_register_with_full_name(
    anonymous_client, monkeypatch
):

    def mock_register(
        db, email, password, full_name=None
    ):

        assert full_name == "Test User"

        return sample_user(full_name)

    monkeypatch.setattr(
        "backend.app.api.auth.register_user",
        mock_register
    )

    response = anonymous_client.post(
        "/auth/register",
        json={
            "full_name": "Test User",
            "email": "usera@example.com",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 201
    assert response.json()["full_name"] == "Test User"
    assert "password_hash" not in response.json()


def test_register_name_normalization(
    anonymous_client, monkeypatch
):

    def mock_register(
        db, email, password, full_name=None
    ):

        assert full_name == "Test User"

        return sample_user(full_name)

    monkeypatch.setattr(
        "backend.app.api.auth.register_user",
        mock_register
    )

    response = anonymous_client.post(
        "/auth/register",
        json={
            "full_name": "   Test    User   ",
            "email": "usera@example.com",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 201
    assert response.json()["full_name"] == "Test User"


def test_duplicate_registration(
    anonymous_client, monkeypatch
):

    def raise_duplicate(
        db, email, password, full_name=None
    ):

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

    assert (
        response.json()["detail"]
        == "Email already registered"
    )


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


@pytest.mark.parametrize(
    "full_name",
    [
        "",
        " ",
        "A",
        "A" * 101
    ]
)
def test_invalid_registration_name(
    anonymous_client, full_name
):

    response = anonymous_client.post(
        "/auth/register",
        json={
            "full_name": full_name,
            "email": "usera@example.com",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 422


# ==========================================
# LOGIN TESTS
# ==========================================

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


# ==========================================
# PROTECTED ENDPOINT TESTS
# ==========================================

@pytest.mark.parametrize(
    "method,path,body",
    [
        ("GET", "/notes", None),

        ("GET", "/notes/1", None),

        ("GET", "/auth/me", None),

        ("PATCH", "/auth/me", {
            "full_name": "Unauthorized User"
        }),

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


# ==========================================
# USER PROFILE TESTS
# ==========================================

def test_authenticated_profile(
    anonymous_client, mock_db
):

    mock_db.get.return_value = sample_user()

    response = anonymous_client.get(
        "/auth/me",
        headers=auth_headers()
    )

    assert response.status_code == 200

    data = response.json()

    assert data["user_id"] == 1
    assert data["full_name"] is None
    assert "password_hash" not in data


def test_authenticated_profile_with_name(
    anonymous_client, mock_db
):

    mock_db.get.return_value = sample_user(
        "Test User"
    )

    response = anonymous_client.get(
        "/auth/me",
        headers=auth_headers()
    )

    assert response.status_code == 200

    data = response.json()

    assert data["user_id"] == 1
    assert data["full_name"] == "Test User"
    assert data["email"] == "usera@example.com"
    assert "password_hash" not in data


def test_update_profile(
    anonymous_client, mock_db
):

    user = sample_user()

    mock_db.get.return_value = user

    response = anonymous_client.patch(
        "/auth/me",
        headers=auth_headers(),
        json={
            "full_name": "Test User"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["full_name"] == "Test User"
    assert data["user_id"] == 1
    assert data["email"] == "usera@example.com"
    assert "password_hash" not in data

    assert user.full_name == "Test User"

    mock_db.commit.assert_called()
    mock_db.refresh.assert_called_with(user)


def test_update_existing_name(
    anonymous_client, mock_db
):

    user = sample_user("Old Name")

    mock_db.get.return_value = user

    response = anonymous_client.patch(
        "/auth/me",
        headers=auth_headers(),
        json={
            "full_name": "New Name"
        }
    )

    assert response.status_code == 200
    assert response.json()["full_name"] == "New Name"
    assert user.full_name == "New Name"

    mock_db.commit.assert_called()


def test_profile_name_normalization(
    anonymous_client, mock_db
):

    user = sample_user()

    mock_db.get.return_value = user

    response = anonymous_client.patch(
        "/auth/me",
        headers=auth_headers(),
        json={
            "full_name": "   Test    User   "
        }
    )

    assert response.status_code == 200
    assert response.json()["full_name"] == "Test User"
    assert user.full_name == "Test User"


@pytest.mark.parametrize(
    "full_name",
    [
        "",
        " ",
        "A",
        "A" * 101,
        None
    ]
)
def test_invalid_profile_name(
    anonymous_client, mock_db, full_name
):

    user = sample_user("Original Name")

    mock_db.get.return_value = user

    response = anonymous_client.patch(
        "/auth/me",
        headers=auth_headers(),
        json={
            "full_name": full_name
        }
    )

    assert response.status_code == 422
    assert user.full_name == "Original Name"

    mock_db.commit.assert_not_called()


def test_profile_rejects_missing_name(
    anonymous_client, mock_db
):

    mock_db.get.return_value = sample_user()

    response = anonymous_client.patch(
        "/auth/me",
        headers=auth_headers(),
        json={}
    )

    assert response.status_code == 422

    mock_db.commit.assert_not_called()


def test_profile_rejects_user_id_override(
    anonymous_client, mock_db
):

    user = sample_user("Original Name")

    mock_db.get.return_value = user

    response = anonymous_client.patch(
        "/auth/me",
        headers=auth_headers(),
        json={
            "user_id": 2,
            "full_name": "Modified Name"
        }
    )

    assert response.status_code == 422

    assert user.user_id == 1
    assert user.full_name == "Original Name"

    mock_db.commit.assert_not_called()


def test_profile_rejects_sensitive_fields(
    anonymous_client, mock_db
):

    user = sample_user("Original Name")

    mock_db.get.return_value = user

    response = anonymous_client.patch(
        "/auth/me",
        headers=auth_headers(),
        json={
            "full_name": "Modified Name",
            "email": "another@example.com",
            "password_hash": "modified_hash",
            "is_active": False
        }
    )

    assert response.status_code == 422

    assert user.email == "usera@example.com"
    assert user.password_hash == "mock_hash"
    assert user.is_active is True
    assert user.full_name == "Original Name"

    mock_db.commit.assert_not_called()


def test_inactive_user(anonymous_client, mock_db):

    user = sample_user()

    user.is_active = False

    mock_db.get.return_value = user

    response = anonymous_client.get(
        "/auth/me",
        headers=auth_headers()
    )

    assert response.status_code == 401


def test_missing_user(anonymous_client, mock_db):

    mock_db.get.return_value = None

    response = anonymous_client.get(
        "/auth/me",
        headers=auth_headers()
    )

    assert response.status_code == 401


def test_inactive_user_cannot_update_profile(
    anonymous_client, mock_db
):

    user = sample_user("Original Name")

    user.is_active = False

    mock_db.get.return_value = user

    response = anonymous_client.patch(
        "/auth/me",
        headers=auth_headers(),
        json={
            "full_name": "Modified Name"
        }
    )

    assert response.status_code == 401
    assert user.full_name == "Original Name"

    mock_db.commit.assert_not_called()
