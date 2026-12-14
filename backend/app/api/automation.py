
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path
)

from backend.app.models.user import User

from backend.app.dependencies.auth import (
    get_current_user
)

from backend.app.schemas.automation import (
    AutomationExtractionRequest,
    AutomationExtractionResponse
)

from backend.app.services.automation_service import (
    automation_service
)

from backend.app.services.reminder_service import (
    ReminderError
)


router = APIRouter(
    prefix="/automation",
    tags=["Intelligent Automation"]
)


@router.post(
    "/notes/{note_id}/extract-reminders",
    response_model=AutomationExtractionResponse
)
def extract_reminders(

    data: AutomationExtractionRequest,

    note_id: int = Path(gt=0),

    current_user: User = Depends(get_current_user)
):

    try:

        return automation_service.extract_reminders(

            user_id=current_user.user_id,

            note_id=note_id,

            allow_external_processing=(
                data.allow_external_processing
            )
        )

    except ReminderError as exc:

        raise HTTPException(
            status_code=exc.status_code,
            detail=str(exc)
        ) from exc
