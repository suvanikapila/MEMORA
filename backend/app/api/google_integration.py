
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)

from fastapi.responses import HTMLResponse

from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.dependencies.auth import get_current_user

from backend.app.services.google_oauth_service import (
    google_oauth_service,
    GoogleOAuthError,
)

from backend.app.utils.encryption import EncryptionError

from backend.app.schemas.integration import (
    GoogleConnectResponse,
    GoogleConnectionStatus,
    GoogleDisconnectResponse,
)


router = APIRouter(
    tags=["Google Integration"]
)


def callback_page(message, success=False):

    return HTMLResponse(
        content=f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport"
                  content="width=device-width, initial-scale=1">
            <title>MEMORA - Google Connection</title>
        </head>
        <body style="
            font-family: Arial, sans-serif;
            background: #101827;
            color: white;
            text-align: center;
            padding: 70px 20px;
        ">
            <h1>MEMORA</h1>
            <h2>{message}</h2>
            <p>Return to MEMORA to continue.</p>
            <a href="/docs"
               style="color: #93c5fd;">
                Return to MEMORA API
            </a>
        </body>
        </html>
        """,
        status_code=200 if success else 400,
        headers={
            "Cache-Control": "no-store",
            "Referrer-Policy": "no-referrer",
            "Content-Security-Policy": (
                "default-src 'none'; style-src 'unsafe-inline'"
            ),
        },
    )


@router.post(
    "/auth/google/connect",
    response_model=GoogleConnectResponse,
)
def connect_google(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    try:

        url = google_oauth_service.create_authorization_url(
            db,
            current_user.user_id,
        )

        return {
            "authorization_url": url,
            "expires_in_seconds": 600,
        }

    except (GoogleOAuthError, EncryptionError):

        db.rollback()

        raise HTTPException(
            status_code=503,
            detail="Unable to initialize Google connection",
        ) from None


@router.get(
    "/auth/google/callback",
    response_class=HTMLResponse,
)
def google_callback(
    code: str | None = Query(default=None),
    state: str | None = Query(default=None),
    error: str | None = Query(default=None),
    db: Session = Depends(get_db),
):

    if error:

        if state:

            try:
                google_oauth_service.consume_state(db, state)
            except (GoogleOAuthError, EncryptionError):
                db.rollback()

        return callback_page(
            "Google authorization was not completed."
        )

    if not code or not state:

        return callback_page(
            "Invalid authorization response."
        )

    try:

        google_oauth_service.complete_authorization(
            db,
            code,
            state,
        )

        return callback_page(
            "Google account connected successfully!",
            success=True,
        )

    except (GoogleOAuthError, EncryptionError):

        db.rollback()

        return callback_page(
            "Connection failed. Please reconnect "
            "and grant all required permissions."
        )


@router.get(
    "/integrations/google/status",
    response_model=GoogleConnectionStatus,
)
def google_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return google_oauth_service.get_status(
        db,
        current_user.user_id,
    )


@router.delete(
    "/integrations/google/disconnect",
    response_model=GoogleDisconnectResponse,
)
def disconnect_google(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return google_oauth_service.disconnect(
        db,
        current_user.user_id,
    )
