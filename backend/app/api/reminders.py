from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)

from backend.app.models.user import User

from backend.app.dependencies.auth import (
    get_current_user,
)

from backend.app.schemas.reminder import (
    ReminderCreate,
    ReminderResponse,
    ReminderListResponse,
    ReminderStatus,
)

from backend.app.services.reminder_service import (
    reminder_service,
    ReminderError,
)


router = APIRouter(

    prefix="/reminders",

    tags=["Reminders"],
)


# ==========================================
# SHARED ERROR HANDLER
# ==========================================

def execute(operation, **kwargs):

    try:

        return operation(**kwargs)

    except ReminderError as exc:

        raise HTTPException(

            status_code=exc.status_code,

            detail=str(exc),

        ) from exc


# ==========================================
# CREATE REMINDER
# ==========================================

@router.post(
    "",
    response_model=ReminderResponse,
)
def create_reminder(

    data: ReminderCreate,

    current_user: User = Depends(
        get_current_user
    ),
):

    return execute(

        reminder_service.create,

        user_id=current_user.user_id,

        data=data,
    )


# ==========================================
# LIST REMINDERS
# ==========================================

@router.get(
    "",
    response_model=ReminderListResponse,
)
def list_reminders(

    status: ReminderStatus | None = None,

    limit: int = Query(
        default=50,
        ge=1,
        le=100,
    ),

    current_user: User = Depends(
        get_current_user
    ),
):

    reminders = reminder_service.list_reminders(

        user_id=current_user.user_id,

        status=status,

        limit=limit,
    )

    return {

        "count": len(reminders),

        "reminders": reminders,
    }


# ==========================================
# RETRIEVE DUE REMINDERS
# ==========================================

@router.get(
    "/due",
    response_model=ReminderListResponse,
)
def get_due_reminders(

    limit: int = Query(
        default=50,
        ge=1,
        le=100,
    ),

    current_user: User = Depends(
        get_current_user
    ),
):

    reminders = reminder_service.get_due(

        user_id=current_user.user_id,

        limit=limit,
    )

    return {

        "count": len(reminders),

        "reminders": reminders,
    }


# ==========================================
# GET INDIVIDUAL REMINDER
# ==========================================

@router.get(
    "/{reminder_id}",
    response_model=ReminderResponse,
)
def get_reminder(

    reminder_id: str,

    current_user: User = Depends(
        get_current_user
    ),
):

    return execute(

        reminder_service.get,

        reminder_id=reminder_id,

        user_id=current_user.user_id,
    )


# ==========================================
# UPDATE / RESCHEDULE REMINDER
# MODULE 7B
# ==========================================

@router.put(
    "/{reminder_id}",
    response_model=ReminderResponse,
)
def update_reminder(

    reminder_id: str,

    data: ReminderCreate,

    current_user: User = Depends(
        get_current_user
    ),
):

    return execute(

        reminder_service.update,

        reminder_id=reminder_id,

        user_id=current_user.user_id,

        data=data,
    )


# ==========================================
# CONFIRM EXTRACTED REMINDER
# ==========================================

@router.post(
    "/{reminder_id}/confirm",
    response_model=ReminderResponse,
)
def confirm_reminder(

    reminder_id: str,

    current_user: User = Depends(
        get_current_user
    ),
):

    return execute(

        reminder_service.confirm,

        reminder_id=reminder_id,

        user_id=current_user.user_id,
    )


# ==========================================
# CANCEL REMINDER
# ==========================================

@router.post(
    "/{reminder_id}/cancel",
    response_model=ReminderResponse,
)
def cancel_reminder(

    reminder_id: str,

    current_user: User = Depends(
        get_current_user
    ),
):

    return execute(

        reminder_service.cancel,

        reminder_id=reminder_id,

        user_id=current_user.user_id,
    )


# ==========================================
# MARK REMINDER DELIVERED
# ==========================================

@router.post(
    "/{reminder_id}/delivered",
    response_model=ReminderResponse,
)
def mark_delivered(

    reminder_id: str,

    current_user: User = Depends(
        get_current_user
    ),
):

    return execute(

        reminder_service.mark_delivered,

        reminder_id=reminder_id,

        user_id=current_user.user_id,
    )


# ==========================================
# DISMISS REMINDER
# ==========================================

@router.post(
    "/{reminder_id}/dismiss",
    response_model=ReminderResponse,
)
def dismiss_reminder(

    reminder_id: str,

    current_user: User = Depends(
        get_current_user
    ),
):

    return execute(

        reminder_service.dismiss,

        reminder_id=reminder_id,

        user_id=current_user.user_id,
    )