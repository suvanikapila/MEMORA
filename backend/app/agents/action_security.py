from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

from backend.app.schemas.action_plan import PlannedAction


class ActionSecurityError(ValueError):

    pass


class ActionSecurity:

    TIMEZONE = "Asia/Kolkata"

    INTENT_TO_TOOL = {
        "calendar_action": "google_calendar",
        "task_action": "google_tasks",
        "reminder": "reminder_service",
    }

    ALLOWED_TOOLS = frozenset(
        INTENT_TO_TOOL.values()
    )

    # ==========================================
    # VALIDATE ACTION STRUCTURE
    # ==========================================

    def validate_action(
        self,
        action_plan: dict | PlannedAction,
    ) -> PlannedAction:

        try:

            action = PlannedAction.model_validate(
                action_plan
            )

        except Exception as exc:

            raise ActionSecurityError(
                "Invalid action schema"
            ) from exc

        # TOOL ALLOWLIST

        if action.tool not in self.ALLOWED_TOOLS:

            raise ActionSecurityError(
                "Unsupported action tool"
            )

        # CREATION-ONLY POLICY

        if action.operation != "create":

            raise ActionSecurityError(
                "Unsupported action operation"
            )

        # REQUIRED TITLE

        if (
            not action.title
            or not action.title.strip()
        ):

            raise ActionSecurityError(
                "Action title is required"
            )

        # CREATION MUST NOT TARGET EXISTING RESOURCES

        if action.external_id is not None:

            raise ActionSecurityError(
                "Unexpected external resource identifier"
            )

        # TIMEZONE POLICY

        if action.timezone != self.TIMEZONE:

            raise ActionSecurityError(
                "Unsupported action timezone"
            )

        # TIMEZONE-AWARE DATETIMES

        for value in (
            action.start,
            action.end,
            action.reminder_at,
        ):

            if (
                value is not None
                and value.utcoffset() is None
            ):

                raise ActionSecurityError(
                    "Timezone-aware datetime required"
                )

        # TOOL-SPECIFIC VALIDATION

        if action.tool == "google_calendar":

            self.validate_calendar(action)

        elif action.tool == "google_tasks":

            self.validate_task(action)

        elif action.tool == "reminder_service":

            self.validate_reminder(action)

        return action

    # ==========================================
    # CALENDAR VALIDATION
    # ==========================================

    @staticmethod
    def validate_calendar(action):

        if (
            action.start is None
            or action.end is None
        ):

            raise ActionSecurityError(
                "Calendar start and end are required"
            )

        if action.end <= action.start:

            raise ActionSecurityError(
                "Calendar end must be after start"
            )

        if (
            action.reminder_at is not None
            or action.due_date is not None
        ):

            raise ActionSecurityError(
                "Unexpected fields for calendar action"
            )

    # ==========================================
    # TASK VALIDATION
    # ==========================================

    @staticmethod
    def validate_task(action):

        if any(
            value is not None
            for value in (
                action.start,
                action.end,
                action.reminder_at,
                action.location,
            )
        ):

            raise ActionSecurityError(
                "Unexpected fields for task action"
            )

    # ==========================================
    # REMINDER VALIDATION
    # ==========================================

    def validate_reminder(self, action):

        if action.reminder_at is None:

            raise ActionSecurityError(
                "Reminder time is required"
            )

        now = datetime.now(
            ZoneInfo(self.TIMEZONE)
        )

        if action.reminder_at <= now:

            raise ActionSecurityError(
                "Reminder must be in the future"
            )

        if any(
            value is not None
            for value in (
                action.start,
                action.end,
                action.due_date,
                action.location,
            )
        ):

            raise ActionSecurityError(
                "Unexpected fields for reminder action"
            )

    # ==========================================
    # VALIDATE GRAPH OUTPUT BEFORE PERSISTENCE
    # ==========================================

    def validate_pending_result(
        self,
        result: dict[str, Any],
        allow_external_processing: bool,
    ) -> PlannedAction:

        # USE CURRENT REQUEST CONSENT

        if allow_external_processing is not True:

            raise ActionSecurityError(
                "External processing consent required"
            )

        # VALID GRAPH STATE

        if result.get("status") != "awaiting_approval":

            raise ActionSecurityError(
                "Invalid action planning status"
            )

        if result.get("requires_approval") is not True:

            raise ActionSecurityError(
                "Action must require explicit approval"
            )

        if result.get("approved") is not False:

            raise ActionSecurityError(
                "Action must not be pre-approved"
            )

        if result.get("error") is not None:

            raise ActionSecurityError(
                "Failed action cannot be persisted"
            )

        # VALIDATE INTENT

        intent = result.get("intent")

        if not isinstance(intent, str):

            raise ActionSecurityError(
                "Invalid action intent"
            )

        expected_tool = self.INTENT_TO_TOOL.get(
            intent
        )

        if expected_tool is None:

            raise ActionSecurityError(
                "Intent does not permit action planning"
            )

        # VALIDATE SELECTED TOOL

        if result.get("selected_tool") != expected_tool:

            raise ActionSecurityError(
                "Selected tool does not match intent"
            )

        # VALIDATE GENERATED ACTION

        action_plan = result.get("action_plan")

        if action_plan is None:

            raise ActionSecurityError(
                "Missing action plan"
            )

        action = self.validate_action(
            action_plan
        )

        if action.tool != expected_tool:

            raise ActionSecurityError(
                "Action tool does not match intent"
            )

        return action


action_security = ActionSecurity()