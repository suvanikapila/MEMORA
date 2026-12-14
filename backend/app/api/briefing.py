
from fastapi import APIRouter, Depends

from backend.app.models.user import User

from backend.app.dependencies.auth import (
    get_current_user
)

from backend.app.services.briefing_service import (
    briefing_service
)


router = APIRouter(

    prefix="/briefing",

    tags=["Daily Briefing"]
)


@router.get("/daily")
def get_daily_briefing(

    current_user: User = Depends(get_current_user)
):

    return briefing_service.build_briefing(

        user_id=current_user.user_id
    )
