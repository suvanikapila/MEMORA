
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)

from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.user import User

from backend.app.dependencies.auth import (
    get_current_user,
)

from backend.app.services.google_sync_service import (
    google_sync_service,
)

from backend.app.services.google_oauth_service import (
    GoogleOAuthError,
)

from backend.app.services.sync_lock import (
    synchronization_lock,
    SyncBusyError,
)


router = APIRouter(
    prefix="/integrations/google",
    tags=["Google Synchronization"],
)


@router.post("/sync")
def synchronize_google(
    email_limit: int = Query(
        default=20,
        ge=1,
        le=50,
    ),
    calendar_days: int = Query(
        default=30,
        ge=1,
        le=365,
    ),
    task_limit: int = Query(
        default=50,
        ge=1,
        le=100,
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    try:

        user_id = current_user.user_id

        db.rollback()

        with synchronization_lock():

            return google_sync_service.sync(
                db=db,
                user_id=user_id,
                email_limit=email_limit,
                calendar_days=calendar_days,
                task_limit=task_limit,
            )

    except SyncBusyError:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail=(
                "Synchronization is already running. "
                "Please try again shortly."
            ),
        )

    except GoogleOAuthError:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail=(
                "Google account is not connected "
                "or requires reconnection."
            ),
        )
