
import logging
from datetime import datetime, timezone

from backend.app.database import SessionLocal
from backend.app.schemas.action_plan import PlannedAction
from backend.app.schemas.google_actions import (
    CalendarEventCreate,
    GoogleTaskCreate
)
from backend.app.services.google_action_service import (
    google_action_service
)
from backend.app.services.sync_lock import (
    synchronization_lock
)


logger = logging.getLogger("memora.agent.executor")


class ActionExecutor:

    def execute(self, user_id, action_plan):

        db = None

        try:

            action = PlannedAction.model_validate(
                action_plan
            )

            if action.operation != "create":
                raise ValueError("Unsupported operation")

            if not action.title or not action.title.strip():
                raise ValueError("Missing action title")

            if action.tool == "reminder_service":
                return {
                    "success": False,
                    "result": None,
                    "error": "Reminder execution is not enabled yet."
                }

            db = SessionLocal()

            with synchronization_lock():

                if action.tool == "google_calendar":

                    payload = {
                        "title": action.title.strip(),
                        "start": action.start,
                        "end": action.end
                    }

                    if action.description is not None:
                        payload["description"] = action.description

                    if action.location is not None:
                        payload["location"] = action.location

                    data = CalendarEventCreate(**payload)

                    if data.start <= datetime.now(timezone.utc):
                        raise ValueError(
                            "Calendar start time has passed"
                        )

                    result = google_action_service.create_event(
                        db=db,
                        user_id=user_id,
                        data=data
                    )

                elif action.tool == "google_tasks":

                    payload = {
                        "title": action.title.strip()
                    }

                    if action.description is not None:
                        payload["notes"] = action.description

                    if action.due_date is not None:
                        payload["due_date"] = action.due_date

                    data = GoogleTaskCreate(**payload)

                    result = google_action_service.create_task(
                        db=db,
                        user_id=user_id,
                        data=data
                    )

                else:
                    raise ValueError("Unsupported action tool")

            if hasattr(result, "model_dump"):
                result = result.model_dump(mode="json")

            success = result.get("status") == "success"

            logger.info(
                "Agent action finished | tool=%s | success=%s",
                action.tool,
                success
            )

            return {
                "success": success,
                "result": result,
                "error": (
                    None if success
                    else "External action failed"
                )
            }

        except Exception as exc:

            if db is not None:
                db.rollback()

            logger.error(
                "Agent action execution failed | error=%s | code=%s",
                type(exc).__name__,
                getattr(exc, "status_code", None)
            )

            return {
                "success": False,
                "result": None,
                "error": (
                    "Action execution could not be confirmed. "
                    "Check the external service before retrying."
                )
            }

        finally:

            if db is not None:
                db.close()


action_executor = ActionExecutor()
