
import logging
import os

from apscheduler.schedulers.background import (
    BackgroundScheduler
)

from backend.app.services.reminder_service import (
    reminder_service
)


logger = logging.getLogger(
    "memora.reminder_scheduler"
)


class ReminderScheduler:

    def __init__(self):

        self.scheduler = BackgroundScheduler(
            timezone="UTC"
        )

    def process_reminders(self):

        try:

            reminder_service.trigger_due_reminders(
                limit=100
            )

        except Exception as exc:

            logger.error(
                "Reminder processing failed | error=%s",
                type(exc).__name__
            )

    def start(self):

        enabled = os.getenv(
            "REMINDER_SCHEDULER_ENABLED",
            "true"
        ).lower() == "true"

        if not enabled:

            return

        if self.scheduler.running:

            return

        interval = max(
            5,
            int(os.getenv(
                "REMINDER_CHECK_INTERVAL_SECONDS",
                "15"
            ))
        )

        self.scheduler.add_job(

            self.process_reminders,

            trigger="interval",

            seconds=interval,

            id="process_due_reminders",

            replace_existing=True,

            max_instances=1,

            coalesce=True,

            misfire_grace_time=60
        )

        self.scheduler.start()

        self.process_reminders()

        logger.info(
            "Reminder scheduler started | interval=%s",
            interval
        )

    def stop(self):

        if self.scheduler.running:

            self.scheduler.shutdown(wait=True)

            logger.info(
                "Reminder scheduler stopped"
            )


reminder_scheduler = ReminderScheduler()
