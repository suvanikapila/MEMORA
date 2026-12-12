
import os

from functools import lru_cache

from dotenv import load_dotenv
from cryptography.fernet import Fernet, InvalidToken

load_dotenv()


class EncryptionError(RuntimeError):
    pass


@lru_cache(maxsize=1)
def get_cipher() -> Fernet:

    key = os.getenv("TOKEN_ENCRYPTION_KEY")

    if not key:
        raise EncryptionError(
            "Token encryption key is not configured"
        )

    try:
        return Fernet(key.encode("utf-8"))

    except (ValueError, TypeError):
        raise EncryptionError(
            "Invalid token encryption key"
        ) from None


def encrypt_token(token: str) -> str:

    if not token:
        raise EncryptionError(
            "Cannot encrypt an empty token"
        )

    return get_cipher().encrypt(
        token.encode("utf-8")
    ).decode("utf-8")


def decrypt_token(encrypted_token: str) -> str:

    try:

        return get_cipher().decrypt(
            encrypted_token.encode("utf-8")
        ).decode("utf-8")

    except (InvalidToken, ValueError, TypeError):

        raise EncryptionError(
            "Unable to decrypt stored token"
        ) from None
