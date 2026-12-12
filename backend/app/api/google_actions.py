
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

from backend.app.schemas.google_actions import (
    CalendarEventCreate,
    CalendarEventUpdate,
    GoogleTaskCreate,
    GoogleTaskUpdate,
    GoogleActionResponse,
)

from backend.app.services.google_action_service import (
    google_action_service,
    GoogleActionError,
)

from backend.app.services.google_oauth_service import (
    GoogleOAuthError,
)

from backend.app.services.sync_lock import (
    synchronization_lock,
    SyncBusyError,
)
import logging

from backend.app.services.google_reconciliation_service import (
    google_reconciliation_service,
)
logger = logging.getLogger("memora.google_actions")

router = APIRouter(
    prefix="/integrations/google",
    tags=["Google Actions"],
)


# ==========================================
# Shared execution handler
# ==========================================


def execute_action(
    db,
    current_user,
    operation,
    **kwargs,
):

    user_id = current_user.user_id

    db.rollback()

    try:

        with synchronization_lock():

            account_email = (
                google_reconciliation_service
                .get_account_email(db, user_id)
            )

            db.rollback()

            result = operation(
                db=db,
                user_id=user_id,
                **kwargs,
            )

            try:

                reconciliation = (
                    google_reconciliation_service
                    .reconcile(
                        db=db,
                        user_id=user_id,
                        account_email=account_email,
                        result=result,
                        task_list_id=kwargs.get(
                            "task_list_id",
                            "@default",
                        ),
                    )
                )

                logger.info(
                    "Action reconciliation | "
                    "user_id=%s | result=%s",
                    user_id,
                    reconciliation,
                )

            except Exception as error:

                db.rollback()

                logger.error(
                    "Local reconciliation failed | "
                    "error=%s",
                    type(error).__name__,
                )

                result["message"] += (
                    ". Google action succeeded, but "
                    "local reconciliation failed."
                )

            return result

    except SyncBusyError:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail=(
                "Synchronization is running. "
                "Please try again shortly."
            ),
        )

    except GoogleOAuthError:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail=(
                "Google account is disconnected "
                "or requires reconnection"
            ),
        )

    except GoogleActionError as error:

        db.rollback()

        raise HTTPException(
            status_code=error.status_code,
            detail=str(error),
        )


# ==========================================
# Calendar endpoints
# ==========================================

@router.post(
    "/calendar/events",
    response_model=GoogleActionResponse,
    status_code=201,
)
def create_calendar_event(
    data: CalendarEventCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return execute_action(
        db,
        current_user,
        google_action_service.create_event,
        data=data,
    )


@router.patch(
    "/calendar/events/{event_id}",
    response_model=GoogleActionResponse,
)
def update_calendar_event(
    event_id: str,
    data: CalendarEventUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return execute_action(
        db,
        current_user,
        google_action_service.update_event,
        event_id=event_id,
        data=data,
    )


@router.delete(
    "/calendar/events/{event_id}",
    response_model=GoogleActionResponse,
)
def delete_calendar_event(
    event_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return execute_action(
        db,
        current_user,
        google_action_service.delete_event,
        event_id=event_id,
    )


# ==========================================
# Google Tasks endpoints
# ==========================================

@router.post(
    "/tasks",
    response_model=GoogleActionResponse,
    status_code=201,
)
def create_google_task(
    data: GoogleTaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return execute_action(
        db,
        current_user,
        google_action_service.create_task,
        data=data,
    )


@router.patch(
    "/tasks/{task_id}",
    response_model=GoogleActionResponse,
)
def update_google_task(
    task_id: str,
    data: GoogleTaskUpdate,
    task_list_id: str = Query(
        default="@default",
        min_length=1,
        max_length=1024,
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return execute_action(
        db,
        current_user,
        google_action_service.update_task,
        task_list_id=task_list_id,
        task_id=task_id,
        data=data,
    )


@router.post(
    "/tasks/{task_id}/complete",
    response_model=GoogleActionResponse,
)
def complete_google_task(
    task_id: str,
    task_list_id: str = Query(
        default="@default",
        min_length=1,
        max_length=1024,
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return execute_action(
        db,
        current_user,
        google_action_service.complete_task,
        task_list_id=task_list_id,
        task_id=task_id,
    )


@router.delete(
    "/tasks/{task_id}",
    response_model=GoogleActionResponse,
)
def delete_google_task(
    task_id: str,
    task_list_id: str = Query(
        default="@default",
        min_length=1,
        max_length=1024,
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return execute_action(
        db,
        current_user,
        google_action_service.delete_task,
        task_list_id=task_list_id,
        task_id=task_id,
    )
