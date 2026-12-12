
import logging

from urllib.parse import quote

import httpx

from backend.app.services.google_oauth_service import (
    google_oauth_service,
)

from backend.app.schemas.google_actions import (
    CalendarEventCreate,
    CalendarEventUpdate,
    GoogleTaskCreate,
    GoogleTaskUpdate,
)


logger = logging.getLogger("memora.google_actions")


class GoogleActionError(Exception):

    def __init__(self, message, status_code=502):

        super().__init__(message)
        self.status_code = status_code


class GoogleActionService:

    CALENDAR_URL = (
        "https://www.googleapis.com/calendar/v3"
    )

    TASKS_URL = (
        "https://tasks.googleapis.com/tasks/v1"
    )

    # ==========================================
    # Shared authenticated request handler
    # ==========================================

    def request(
        self,
        db,
        user_id,
        method,
        url,
        payload=None,
        params=None,
    ):

        token = google_oauth_service.get_valid_access_token(
            db,
            user_id,
        )

        try:

            response = httpx.request(
                method=method,
                url=url,
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                },
                json=payload,
                params=params,
                timeout=30.0,
            )

        except httpx.RequestError as error:

            logger.warning(
                "Google action request failed | error=%s",
                type(error).__name__,
            )

            raise GoogleActionError(
                "Google request failed. Verify the remote "
                "resource before retrying the action.",
                503,
            ) from error

        error_messages = {
            400: "Google rejected the supplied action data",
            401: "Google authorization expired",
            403: "Insufficient Google permissions",
            404: "Requested Google resource was not found",
            409: "Google resource conflict",
            410: "Google resource no longer exists",
            429: "Google API rate limit exceeded",
        }

        if response.status_code in error_messages:

            raise GoogleActionError(
                error_messages[response.status_code],
                response.status_code,
            )

        if not response.is_success:

            raise GoogleActionError(
                "Google could not confirm the action result",
                502,
            )

        if response.status_code == 204:
            return {}

        try:

            return response.json()

        except ValueError as error:

            raise GoogleActionError(
                "Unexpected Google response. Verify the "
                "remote resource before retrying.",
                502,
            ) from error

    # ==========================================
    # Standard action response
    # ==========================================

    def build_response(
        self,
        resource,
        action,
        external_id=None,
        data=None,
    ):

        logger.info(
            "Google action successful | "
            "resource=%s | action=%s",
            resource,
            action,
        )

        return {
            "status": "success",
            "provider": "google",
            "resource": resource,
            "action": action,
            "external_id": external_id,
            "data": data,
            "message": (
                f"Google {resource} {action} successful"
            ),
        }

    # ==========================================
    # Calendar operations
    # ==========================================

    def calendar_url(self, event_id=None):

        url = (
            f"{self.CALENDAR_URL}"
            "/calendars/primary/events"
        )

        if event_id is not None:

            url += "/" + quote(event_id, safe="")

        return url

    def create_event(
        self,
        db,
        user_id,
        data: CalendarEventCreate,
    ):

        payload = {
            "summary": data.title,
            "description": data.description,
            "location": data.location,
            "start": {
                "dateTime": data.start.isoformat(),
            },
            "end": {
                "dateTime": data.end.isoformat(),
            },
        }

        result = self.request(
            db=db,
            user_id=user_id,
            method="POST",
            url=self.calendar_url(),
            payload=payload,
        )

        return self.build_response(
            resource="calendar",
            action="create",
            external_id=result.get("id"),
            data=result,
        )

    def update_event(
        self,
        db,
        user_id,
        event_id,
        data: CalendarEventUpdate,
    ):

        changes = data.model_dump(
            exclude_unset=True
        )

        payload = {}

        field_mapping = {
            "title": "summary",
            "description": "description",
            "location": "location",
        }

        for local_field, google_field in (
            field_mapping.items()
        ):

            if local_field in changes:

                payload[google_field] = (
                    changes[local_field]
                )

        if "start" in changes:

            payload["start"] = {
                "dateTime": data.start.isoformat(),
            }

        if "end" in changes:

            payload["end"] = {
                "dateTime": data.end.isoformat(),
            }

        result = self.request(
            db=db,
            user_id=user_id,
            method="PATCH",
            url=self.calendar_url(event_id),
            payload=payload,
        )

        return self.build_response(
            resource="calendar",
            action="update",
            external_id=event_id,
            data=result,
        )

    def delete_event(
        self,
        db,
        user_id,
        event_id,
    ):

        self.request(
            db=db,
            user_id=user_id,
            method="DELETE",
            url=self.calendar_url(event_id),
        )

        return self.build_response(
            resource="calendar",
            action="delete",
            external_id=event_id,
        )

    # ==========================================
    # Google Tasks operations
    # ==========================================

    def task_url(
        self,
        task_list_id="@default",
        task_id=None,
    ):

        encoded_list = quote(
            task_list_id,
            safe="",
        )

        url = (
            f"{self.TASKS_URL}"
            f"/lists/{encoded_list}/tasks"
        )

        if task_id is not None:

            url += "/" + quote(task_id, safe="")

        return url

    def create_task(
        self,
        db,
        user_id,
        data: GoogleTaskCreate,
    ):

        payload = {
            "title": data.title,
            "notes": data.notes,
            "status": "needsAction",
        }

        if data.due_date is not None:

            payload["due"] = (
                f"{data.due_date.isoformat()}"
                "T00:00:00.000Z"
            )

        result = self.request(
            db=db,
            user_id=user_id,
            method="POST",
            url=self.task_url(
                data.task_list_id
            ),
            payload=payload,
        )

        return self.build_response(
            resource="task",
            action="create",
            external_id=result.get("id"),
            data=result,
        )

    def update_task(
        self,
        db,
        user_id,
        task_list_id,
        task_id,
        data: GoogleTaskUpdate,
    ):

        changes = data.model_dump(
            exclude_unset=True
        )

        payload = {}

        for field in [
            "title",
            "notes",
            "status",
        ]:

            if field in changes:

                payload[field] = changes[field]

        if "due_date" in changes:

            payload["due"] = (
                f"{data.due_date.isoformat()}"
                "T00:00:00.000Z"
                if data.due_date is not None
                else None
            )

        result = self.request(
            db=db,
            user_id=user_id,
            method="PATCH",
            url=self.task_url(
                task_list_id,
                task_id,
            ),
            payload=payload,
        )

        return self.build_response(
            resource="task",
            action="update",
            external_id=task_id,
            data=result,
        )

    def complete_task(
        self,
        db,
        user_id,
        task_list_id,
        task_id,
    ):

        result = self.request(
            db=db,
            user_id=user_id,
            method="PATCH",
            url=self.task_url(
                task_list_id,
                task_id,
            ),
            payload={
                "status": "completed",
            },
        )

        return self.build_response(
            resource="task",
            action="complete",
            external_id=task_id,
            data=result,
        )

    def delete_task(
        self,
        db,
        user_id,
        task_list_id,
        task_id,
    ):

        self.request(
            db=db,
            user_id=user_id,
            method="DELETE",
            url=self.task_url(
                task_list_id,
                task_id,
            ),
        )

        return self.build_response(
            resource="task",
            action="delete",
            external_id=task_id,
        )


google_action_service = GoogleActionService()
