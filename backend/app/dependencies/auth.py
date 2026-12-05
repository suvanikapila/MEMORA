
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.orm import Session

from jwt.exceptions import InvalidTokenError

from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.utils.security import decode_access_token


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login"
)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:

    credentials_error = HTTPException(
        status_code=401,
        detail="Invalid or expired credentials",
        headers={
            "WWW-Authenticate": "Bearer"
        }
    )

    try:

        user_id = decode_access_token(token)

    except (InvalidTokenError, ValueError, TypeError):

        raise credentials_error

    user = db.get(User, user_id)

    if user is None or not user.is_active:

        raise credentials_error

    return user
