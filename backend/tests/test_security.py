
import pytest
import jwt

from datetime import datetime, timedelta, timezone

from backend.app.utils.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
    SECRET_KEY,
    ALGORITHM
)


def test_password_is_hashed():

    password = "TestPassword123"

    assert hash_password(password) != password


def test_correct_password():

    password = "TestPassword123"
    hashed = hash_password(password)

    assert verify_password(password, hashed)


def test_incorrect_password():

    hashed = hash_password("TestPassword123")

    assert not verify_password(
        "WrongPassword123", hashed
    )


def test_password_salt():

    password = "TestPassword123"

    assert hash_password(password) != hash_password(password)


def test_jwt_roundtrip():

    token = create_access_token(1)

    assert decode_access_token(token) == 1


def test_invalid_token():

    with pytest.raises(jwt.InvalidTokenError):

        decode_access_token("invalid-token")


def test_invalid_signature():

    token = jwt.encode(
        {
            "sub": "1",
            "iat": datetime.now(timezone.utc),
            "exp": datetime.now(timezone.utc)
                   + timedelta(minutes=30),
            "iss": "memora",
            "aud": "memora-api"
        },
        "incorrect-secret-key-for-testing-only",
        algorithm=ALGORITHM
    )

    with pytest.raises(jwt.InvalidTokenError):

        decode_access_token(token)


def test_expired_token():

    now = datetime.now(timezone.utc)

    token = jwt.encode(
        {
            "sub": "1",
            "iat": now - timedelta(hours=1),
            "exp": now - timedelta(minutes=1),
            "iss": "memora",
            "aud": "memora-api"
        },
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    with pytest.raises(jwt.ExpiredSignatureError):

        decode_access_token(token)
