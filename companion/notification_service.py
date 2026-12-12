
import logging

from plyer import notification


logger = logging.getLogger(
    "memora.companion.notifications"
)


class NotificationService:

    def notify(self, title, message):

        try:

            notification.notify(
                title=title,
                message=message,
                app_name="MEMORA",
                timeout=5,
            )

        except Exception as error:

            logger.warning(
                "Notification failed | error=%s",
                type(error).__name__,
            )

    def document_captured(self):

        self.notify(
            "MEMORA - Document Captured",
            "A new document has been saved to your memory.",
        )

    def monitoring_started(self):

        self.notify(
            "MEMORA",
            "Background monitoring is active.",
        )

    def monitoring_paused(self):

        self.notify(
            "MEMORA",
            "Document monitoring has been paused.",
        )

    def monitoring_resumed(self):

        self.notify(
            "MEMORA",
            "Document monitoring has resumed.",
        )

    def session_expired(self):

        self.notify(
            "MEMORA - Session Expired",
            "Please sign in again using the companion terminal.",
        )


notification_service = NotificationService()
