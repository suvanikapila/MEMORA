
import pytest

from unittest.mock import MagicMock
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.dependencies.auth import get_current_user


@pytest.fixture
def mock_db():
    return MagicMock()


@pytest.fixture
def mock_user():

    return User(
        user_id=1,
        email="usera@example.com",
        password_hash="mock_hash",
        is_active=True
    )


@pytest.fixture
def anonymous_client(mock_db):

    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def client(anonymous_client, mock_user):

    def override_current_user():
        return mock_user

    app.dependency_overrides[
        get_current_user
    ] = override_current_user

    try:
        yield anonymous_client

    finally:
        app.dependency_overrides.pop(
            get_current_user, None
        )
