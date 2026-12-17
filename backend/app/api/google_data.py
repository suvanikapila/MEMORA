
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from datetime import date, datetime, time

from zoneinfo import ZoneInfo
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.dependencies.auth import get_current_user

from backend.app.services.google_data_service import (
    google_data_service,
    GoogleDataError,
)

from backend.app.services.google_oauth_service import (
    GoogleOAuthError,
)

from backend.app.utils.encryption import EncryptionError


router = APIRouter(
    prefix="/integrations/google",
    tags=["Google Data"],
)


@router.get("/emails")
def get_google_emails(
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    try:

        emails = google_data_service.fetch_emails(
            db,
            current_user.user_id,
            limit,
        )

        return {
            "status": "success",
            "count": len(emails),
            "emails": emails,
        }

    except (
        GoogleDataError,
        GoogleOAuthError,
        EncryptionError,
    ):

        db.rollback()

        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve Gmail messages",
        ) from None


@router.get("/calendar")
def get_google_calendar(
    days: int = Query(default=30, ge=1, le=365),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    try:

        events = google_data_service.fetch_calendar_events(
            db,
            current_user.user_id,
            days,
            limit,
        )

        return {
            "status": "success",
            "count": len(events),
            "events": events,
        }

    except (
        GoogleDataError,
        GoogleOAuthError,
        EncryptionError,
    ):

        db.rollback()

        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve calendar events",
        ) from None


@router.get("/tasks")
def get_google_tasks(
    limit: int = Query(
        default=50,
        ge=1,
        le=100,
    ),
    include_completed: bool = Query(default=False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    try:

        if include_completed:

            tasks = google_data_service.fetch_tasks(
                db,
                current_user.user_id,
                limit,
                include_completed=True,
            )

        else:

            tasks = google_data_service.fetch_tasks(
                db,
                current_user.user_id,
                limit,
            )

        return {
            "status": "success",
            "count": len(tasks),
            "tasks": tasks,
        }

    except (
        GoogleDataError,
        GoogleOAuthError,
        EncryptionError,
    ):

        db.rollback()

        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve Google Tasks",
        ) from None

@router.get("/calendar/range")
def get_calendar_range(
    start_date: date,
    end_date: date,
    limit: int = Query(
        default=500,
        ge=1,
        le=500,
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    if end_date <= start_date:

        raise HTTPException(
            status_code=422,
            detail="End date must be after start date",
        )

    if (end_date - start_date).days > 62:

        raise HTTPException(
            status_code=422,
            detail="Calendar range cannot exceed 62 days",
        )

    local_timezone = ZoneInfo("Asia/Kolkata")

    start = datetime.combine(

        start_date,

        time.min,

        tzinfo=local_timezone,
    )

    end = datetime.combine(

        end_date,

        time.min,

        tzinfo=local_timezone,
    )

    try:

        result = google_data_service.fetch_calendar_range(

            db=db,

            user_id=current_user.user_id,

            start=start,

            end=end,

            limit=limit,
        )

        return {

            "status": "success",

            "count": len(result["events"]),

            "events": result["events"],

            "truncated": result["truncated"],
        }

    except (
        GoogleDataError,
        GoogleOAuthError,
        EncryptionError,
    ):

        db.rollback()

        raise HTTPException(

            status_code=503,

            detail="Unable to retrieve calendar events",

        ) from None