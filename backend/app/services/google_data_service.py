
import base64

from datetime import datetime, timedelta, timezone
from urllib.parse import quote

import httpx

from sqlalchemy.orm import Session

from backend.app.services.google_oauth_service import (
    google_oauth_service,
)


class GoogleDataError(RuntimeError):
    pass


class GoogleDataService:

    GMAIL_URL = (
        "https://gmail.googleapis.com/gmail/v1/users/me"
    )

    CALENDAR_URL = (
        "https://www.googleapis.com/calendar/v3"
    )

    TASKS_URL = (
        "https://tasks.googleapis.com/tasks/v1"
    )

    def request(self, url, token, params=None):

        try:

            response = httpx.get(
                url,
                headers={
                    "Authorization": f"Bearer {token}"
                },
                params=params,
                timeout=30.0,
            )

            if response.status_code == 401:
                raise GoogleDataError(
                    "Google authorization expired"
                )

            if response.status_code == 403:
                raise GoogleDataError(
                    "Google permission denied"
                )

            if response.status_code == 429:
                raise GoogleDataError(
                    "Google API rate limit reached"
                )

            response.raise_for_status()

            return response.json()

        except (httpx.HTTPError, ValueError):

            raise GoogleDataError(
                "Google API request failed"
            ) from None

    @staticmethod
    def decode_body(data):

        if not data:
            return ""

        try:

            padded = data + "=" * (-len(data) % 4)

            return base64.urlsafe_b64decode(
                padded
            ).decode("utf-8", errors="replace")

        except (ValueError, TypeError):
            return ""

    def extract_body(self, payload):

        mime_type = payload.get("mimeType", "")

        if payload.get("filename"):
            return ""

        if mime_type == "text/plain":

            return self.decode_body(
                payload.get("body", {}).get("data")
            )

        bodies = []

        for part in payload.get("parts", []):

            text = self.extract_body(part)

            if text:
                bodies.append(text)

        return "\n".join(bodies)

    def fetch_emails(
        self,
        db: Session,
        user_id: int,
        limit: int = 20,
    ):

        token = google_oauth_service.get_valid_access_token(
            db,
            user_id,
        )

        data = self.request(
            f"{self.GMAIL_URL}/messages",
            token,
            params={
                "maxResults": limit,
                "labelIds": "INBOX",
            },
        )

        emails = []

        for message in data.get("messages", []):

            message_id = message["id"]

            detail = self.request(
                f"{self.GMAIL_URL}/messages/{message_id}",
                token,
                params={"format": "full"},
            )

            payload = detail.get("payload", {})

            headers = {
                item["name"].lower(): item["value"]
                for item in payload.get("headers", [])
            }

            body = self.extract_body(payload)

            if not body:
                body = detail.get("snippet", "")

            timestamp = detail.get("internalDate")

            received_at = (
                datetime.fromtimestamp(
                    int(timestamp) / 1000,
                    tz=timezone.utc,
                ).isoformat()
                if timestamp
                else None
            )

            emails.append({
                "external_id": message_id,
                "thread_id": detail.get("threadId"),
                "title": headers.get(
                    "subject", "Untitled email"
                ),
                "sender": headers.get("from", ""),
                "received_at": received_at,
                "content": body,
                "source": "email",
            })

        return emails

    def fetch_calendar_events(
        self,
        db: Session,
        user_id: int,
        days: int = 30,
        limit: int = 50,
    ):

        token = google_oauth_service.get_valid_access_token(
            db,
            user_id,
        )

        now = datetime.now(timezone.utc)

        data = self.request(
            f"{self.CALENDAR_URL}/calendars/primary/events",
            token,
            params={
                "timeMin": now.isoformat(),
                "timeMax": (
                    now + timedelta(days=days)
                ).isoformat(),
                "singleEvents": "true",
                "orderBy": "startTime",
                "maxResults": limit,
            },
        )

        events = []

        for event in data.get("items", []):

            if event.get("status") == "cancelled":
                continue

            events.append({
                "external_id": event["id"],
                "title": event.get(
                    "summary", "Untitled event"
                ),
                "description": event.get("description", ""),
                "start": event.get("start", {}),
                "end": event.get("end", {}),
                "location": event.get("location", ""),
                "status": event.get("status"),
                "source": "calendar",
            })

        return events

    def fetch_tasks(
        self,
        db: Session,
        user_id: int,
        limit: int = 50,
    ):

        token = google_oauth_service.get_valid_access_token(
            db,
            user_id,
        )

        tasks = []
        list_page = None

        while len(tasks) < limit:

            params = {"maxResults": 100}

            if list_page:
                params["pageToken"] = list_page

            lists = self.request(
                f"{self.TASKS_URL}/users/@me/lists",
                token,
                params=params,
            )

            for task_list in lists.get("items", []):

                task_page = None

                task_list_id = quote(
                    task_list["id"],
                    safe="",
                )

                while len(tasks) < limit:

                    params = {
                        "maxResults": min(
                            limit - len(tasks), 100
                        ),
                        "showCompleted": "false",
                        "showDeleted": "false",
                    }

                    if task_page:
                        params["pageToken"] = task_page

                    data = self.request(
                        f"{self.TASKS_URL}/lists/"
                        f"{task_list_id}/tasks",
                        token,
                        params=params,
                    )

                    for task in data.get("items", []):

                        tasks.append({
                            "external_id": task["id"],
                            "task_list_id": task_list["id"],
                            "task_list": task_list.get("title"),
                            "title": task.get("title", ""),
                            "content": task.get("notes", ""),
                            "due": task.get("due"),
                            "status": task.get("status"),
                            "updated_at": task.get("updated"),
                            "source": "task",
                        })

                    task_page = data.get("nextPageToken")

                    if not task_page:
                        break

                if len(tasks) >= limit:
                    break

            list_page = lists.get("nextPageToken")

            if not list_page:
                break

        return tasks[:limit]


google_data_service = GoogleDataService()
