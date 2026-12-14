
import logging

from datetime import datetime, timezone

from backend.app.database import SessionLocal

from backend.app.schemas.action_plan import PlannedAction

from backend.app.schemas.google_actions import (
    CalendarEventCreate,
    GoogleTaskCreate
)

from backend.app.schemas.reminder import ReminderCreate

from backend.app.services.google_action_service import (
    google_action_service
)

from backend.app.services.reminder_service import (
    reminder_service
)

from backend.app.services.sync_lock import (
    synchronization_lock
)


logger = logging.getLogger("memora.action_executor")


class ActionExecutor:

    def execute(
        self,
        user_id,
        action_plan,
        action_id=None
    ):

        db = None

        try:

            plan = PlannedAction.model_validate(
                action_plan
            )

            # Only creation operations are currently supported.

            if plan.operation != "create":

                raise ValueError(
                    "Unsupported action operation"
                )

            if not plan.title or not plan.title.strip():

                raise ValueError(
                    "Action title is required"
                )

            # ------------------------------------------
            # 1. LOCAL REMINDER EXECUTION
            # ------------------------------------------

            if plan.tool == "reminder_service":

                if action_id is None:

                    raise ValueError(
                        "Approved action ID is required"
                    )

                if plan.reminder_at is None:

                    raise ValueError(
                        "Reminder time is required"
                    )

                data = ReminderCreate(

                    title=plan.title.strip(),

                    description=plan.description,

                    remind_at=plan.reminder_at,

                    timezone=plan.timezone,

                    priority="medium"
                )

                result = reminder_service.create(

                    user_id=user_id,

                    data=data,

                    source="agent",

                    action_id=action_id,

                    requires_confirmation=False
                )

                logger.info(
                    "Agent reminder created | user_id=%s",
                    user_id
                )

                return {
                    "success": True,
                    "result": result,
                    "error": None
                }

            # ------------------------------------------
            # 2. GOOGLE ACTION EXECUTION
            # ------------------------------------------

            db = SessionLocal()

            with synchronization_lock():

                # GOOGLE CALENDAR

                if plan.tool == "google_calendar":

                    payload = {

                        "title": plan.title.strip(),

                        "start": plan.start,

                        "end": plan.end
                    }

                    if plan.description is not None:

                        payload["description"] = (
                            plan.description
                        )

                    if plan.location is not None:

                        payload["location"] = (
                            plan.location
                        )

                    data = CalendarEventCreate.model_validate(
                        payload
                    )

                    if data.start <= datetime.now(
                        timezone.utc
                    ):

                        raise ValueError(
                            "Calendar event must start "
                            "in the future"
                        )

                    result = google_action_service.create_event(

                        db=db,

                        user_id=user_id,

                        data=data
                    )

                # GOOGLE TASKS

                elif plan.tool == "google_tasks":

                    payload = {

                        "title": plan.title.strip()
                    }

                    if plan.description is not None:

                        payload["notes"] = (
                            plan.description
                        )

                    if plan.due_date is not None:

                        payload["due_date"] = (
                            plan.due_date
                        )

                    data = GoogleTaskCreate.model_validate(
                        payload
                    )

                    result = google_action_service.create_task(

                        db=db,

                        user_id=user_id,

                        data=data
                    )

                else:

                    raise ValueError(
                        "Unsupported action tool"
                    )

            # ------------------------------------------
            # 3. NORMALIZE EXECUTION RESPONSE
            # ------------------------------------------

            if hasattr(result, "model_dump"):

                result = result.model_dump(
                    mode="json"
                )

            success = (
                result.get("status") == "success"
            )

            logger.info(
                "Agent action executed | "
                "user_id=%s | tool=%s | success=%s",
                user_id,
                plan.tool,
                success
            )

            return {

                "success": success,

                "result": result,

                "error": (
                    None
                    if success
                    else "External action failed"
                )
            }

        # ----------------------------------------------
        # 4. ERROR HANDLING
        # ----------------------------------------------

        except Exception as exc:

            if db is not None:

                db.rollback()

            logger.error(
                "Agent action execution failed | "
                "user_id=%s | error=%s",
                user_id,
                type(exc).__name__
            )

            return {

                "success": False,

                "result": None,

                "error": (
                    "Action execution could not be confirmed. "
                    "Check the reminder history or external "
                    "service before retrying."
                )
            }

        finally:

            if db is not None:

                db.close()


action_executor = ActionExecutor()
