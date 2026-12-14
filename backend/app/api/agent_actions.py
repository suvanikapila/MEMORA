
import logging

from fastapi import APIRouter, Depends, HTTPException

from backend.app.models.user import User
from backend.app.dependencies.auth import get_current_user

from backend.app.schemas.approval import (
    PendingActionResponse
)

from backend.app.agents.approval_service import (
    approval_service,
    ApprovalError
)

from backend.app.agents.action_executor import action_executor


logger = logging.getLogger("memora.agent.actions")


router = APIRouter(
    prefix="/agent/actions",
    tags=["Agent Actions"]
)


@router.get(
    "/{action_id}",
    response_model=PendingActionResponse
)
def get_action(
    action_id: str,
    current_user: User = Depends(get_current_user)
):

    try:

        return approval_service.get(
            action_id=action_id,
            user_id=current_user.user_id
        )

    except ApprovalError as exc:

        raise HTTPException(
            status_code=exc.status_code,
            detail=str(exc)
        ) from exc


@router.post(
    "/{action_id}/approve",
    response_model=PendingActionResponse
)
def approve_action(
    action_id: str,
    current_user: User = Depends(get_current_user)
):

    user_id = current_user.user_id

    try:

        record = approval_service.claim_for_execution(
            action_id=action_id,
            user_id=user_id
        )

    except ApprovalError as exc:

        raise HTTPException(
            status_code=exc.status_code,
            detail=str(exc)
        ) from exc

    try:

        outcome = action_executor.execute(
            user_id=user_id,
            action_plan=record["action_plan"],
            action_id=record["action_id"]
        )

    except Exception as exc:

        logger.error(
            "Unexpected execution failure | error=%s",
            type(exc).__name__
        )

        outcome = {
            "success": False,
            "result": None,
            "error": (
                "Execution could not be confirmed. "
                "Check the external service before retrying."
            )
        }

    return approval_service.finish(
        action_id=action_id,
        user_id=user_id,
        success=outcome["success"],
        result=outcome.get("result"),
        error=outcome.get("error")
    )


@router.post(
    "/{action_id}/reject",
    response_model=PendingActionResponse
)
def reject_action(
    action_id: str,
    current_user: User = Depends(get_current_user)
):

    try:

        return approval_service.reject(
            action_id=action_id,
            user_id=current_user.user_id
        )

    except ApprovalError as exc:

        raise HTTPException(
            status_code=exc.status_code,
            detail=str(exc)
        ) from exc
