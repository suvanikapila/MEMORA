
import logging
import os
import time

import httpx

from dotenv import load_dotenv
from plyer import notification

from companion.api_client import CompanionAPIError


load_dotenv()

logger = logging.getLogger(
    "memora.companion.reminders"
)


class ReminderPollingService:

    def __init__(self):

        self.enabled = (
            os.getenv(
                "COMPANION_REMINDERS_ENABLED",
                "true"
            ).lower() == "true"
        )

        self.interval = max(
            5,
            int(
                os.getenv(
                    "COMPANION_REMINDER_POLL_INTERVAL_SECONDS",
                    "10"
                )
            )
        )

        self.last_poll = 0

        self.notified_ids = set()

    def poll(self, api_client):

        if not self.enabled:

            return

        if not api_client.access_token:

            return

        now = time.monotonic()

        if now - self.last_poll < self.interval:

            return

        self.last_poll = now

        headers = {
            "Authorization": (
                f"Bearer {api_client.access_token}"
            )
        }

        try:

            response = api_client.client.get(
                "/reminders/due",
                headers=headers,
                timeout=10.0
            )

            self.check_session(
                response,
                api_client
            )

            response.raise_for_status()

            reminders = response.json().get(
                "reminders",
                []
            )

            for reminder in reminders:

                self.deliver(
                    api_client,
                    headers,
                    reminder
                )

        except CompanionAPIError:

            raise

        except Exception as error:

            logger.warning(
                "Reminder polling failed | error=%s",
                type(error).__name__
            )

    def check_session(
        self,
        response,
        api_client
    ):

        if response.status_code == 401:

            api_client.access_token = None

            raise CompanionAPIError(
                "Session expired. Sign in again."
            )

    def deliver(
        self,
        api_client,
        headers,
        reminder
    ):

        reminder_id = reminder["reminder_id"]

        try:

            if reminder_id not in self.notified_ids:

                notification.notify(
                    title="MEMORA Reminder",
                    message=(
                        reminder.get("title")
                        or "You have a scheduled reminder"
                    )[:200],
                    app_name="MEMORA",
                    timeout=10
                )

                self.notified_ids.add(
                    reminder_id
                )

            response = api_client.client.post(
                f"/reminders/{reminder_id}/delivered",
                headers=headers,
                timeout=10.0
            )

            self.check_session(
                response,
                api_client
            )

            response.raise_for_status()

            self.notified_ids.discard(
                reminder_id
            )

            logger.info(
                "Reminder delivered | id=%s",
                reminder_id
            )

        except CompanionAPIError:

            raise

        except Exception as error:

            logger.warning(
                "Reminder delivery failed | error=%s",
                type(error).__name__
            )


reminder_polling_service = ReminderPollingService()
