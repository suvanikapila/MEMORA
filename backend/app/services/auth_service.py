
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.app.models.user import User

from backend.app.utils.security import (
    hash_password,
    verify_password
)


class DuplicateUserError(Exception):
    pass


DUMMY_PASSWORD_HASH = hash_password(
    "memora-dummy-password-not-an-account"
)


def get_user_by_email(
    db: Session,
    email: str
) -> User | None:

    statement = select(User).where(
        User.email == email.strip().lower()
    )

    return db.scalar(statement)


def register_user(
    db: Session,
    email: str,
    password: str,
    full_name: str | None = None
) -> User:

    email = email.strip().lower()

    if get_user_by_email(db, email):
        raise DuplicateUserError(
            "Email already registered"
        )

    user = User(
        full_name=full_name,
        email=email,
        password_hash=hash_password(password),
        is_active=True
    )

    try:

        db.add(user)
        db.commit()

    except IntegrityError as error:

        db.rollback()

        if (
            getattr(
                getattr(error.orig, "diag", None),
                "constraint_name",
                None
            ) == "users_email_key"
        ):
            raise DuplicateUserError(
                "Email already registered"
            ) from error

        raise

    db.refresh(user)

    return user


def authenticate_user(
    db: Session,
    email: str,
    password: str
) -> User | None:

    user = get_user_by_email(db, email)

    stored_hash = (
        user.password_hash
        if user is not None
        else DUMMY_PASSWORD_HASH
    )

    password_valid = verify_password(
        password,
        stored_hash
    )

    if user is None or not password_valid:
        return None

    if not user.is_active:
        return None

    return user


def update_user_profile(
    db: Session,
    user: User,
    full_name: str
) -> User:

    user.full_name = full_name

    try:
        db.commit()

    except Exception:
        db.rollback()
        raise

    db.refresh(user)

    return user
