
import os
import logging

from dotenv import load_dotenv

from apscheduler.schedulers.background import (
    BackgroundScheduler,
)

from sqlalchemy import select

from backend.app.database import SessionLocal

from backend.app.models.connected_account import (
    ConnectedAccount,
)

from backend.app.models.user import User

from backend.app.services.google_sync_service import (
    google_sync_service,
)

from backend.app.services.sync_lock import (
    synchronization_lock,
    SyncBusyError,
)


load_dotenv()

logger = logging.getLogger("memora.scheduler")


class SchedulerService:

    def __init__(self):

        self.scheduler = BackgroundScheduler(
            timezone="UTC"
        )

    def is_enabled(self):

        return (
            os.getenv(
                "AUTO_SYNC_ENABLED",
                "false",
            ).lower() == "true"
        )

    def get_allowed_users(self):

        raw_ids = os.getenv(
            "AUTO_SYNC_USER_IDS",
            "",
        )

        return {
            int(value.strip())
            for value in raw_ids.split(",")
            if value.strip().isdigit()
            and int(value.strip()) > 0
        }

    def synchronize_accounts(self):

        if not self.is_enabled():
            return

        allowed_users = self.get_allowed_users()

        if not allowed_users:

            logger.warning(
                "Automatic sync has no enabled users"
            )

            return

        try:

            with synchronization_lock():

                with SessionLocal() as db:

                    statement = (
                        select(ConnectedAccount.user_id)
                        .join(
                            User,
                            User.user_id
                            == ConnectedAccount.user_id,
                        )
                        .where(
                            ConnectedAccount.provider
                            == "google",

                            ConnectedAccount.connection_status
                            == "connected",

                            ConnectedAccount.user_id.in_(
                                allowed_users
                            ),

                            User.is_active.is_(True),
                        )
                    )

                    user_ids = list(
                        db.scalars(statement).all()
                    )

                for user_id in user_ids:

                    try:

                        with SessionLocal() as db:

                            result = google_sync_service.sync(
                                db=db,
                                user_id=user_id,
                                email_limit=int(
                                    os.getenv(
                                        "AUTO_SYNC_EMAIL_LIMIT",
                                        "20",
                                    )
                                ),
                                calendar_days=int(
                                    os.getenv(
                                        "AUTO_SYNC_CALENDAR_DAYS",
                                        "30",
                                    )
                                ),
                                task_limit=int(
                                    os.getenv(
                                        "AUTO_SYNC_TASK_LIMIT",
                                        "50",
                                    )
                                ),
                            )

                        logger.info(
                            "Automatic sync | "
                            "user_id=%s | status=%s | "
                            "created=%s | updated=%s | "
                            "unchanged=%s | failed=%s",
                            user_id,
                            result.get("status"),
                            result.get("created", 0),
                            result.get("updated", 0),
                            result.get("unchanged", 0),
                            result.get("failed", 0),
                        )

                    except Exception as error:

                        logger.error(
                            "Automatic sync failed | "
                            "user_id=%s | error=%s",
                            user_id,
                            type(error).__name__,
                        )

        except SyncBusyError:

            logger.info(
                "Scheduled sync skipped: "
                "another sync is running"
            )

        except Exception as error:

            logger.error(
                "Scheduler execution failed | error=%s",
                type(error).__name__,
            )

    def start(self):

        if not self.is_enabled():

            logger.info(
                "Automatic synchronization disabled"
            )

            return

        if not self.get_allowed_users():

            logger.warning(
                "Scheduler not started: no enabled users"
            )

            return

        if self.scheduler.running:
            return

        interval = max(
            60,
            int(
                os.getenv(
                    "AUTO_SYNC_INTERVAL_SECONDS",
                    "300",
                )
            ),
        )

        self.scheduler.add_job(
            self.synchronize_accounts,
            trigger="interval",
            seconds=interval,
            id="google_background_sync",
            replace_existing=True,
            max_instances=1,
            coalesce=True,
            misfire_grace_time=60,
        )

        self.scheduler.start()

        logger.info(
            "Background scheduler started | "
            "interval=%s seconds",
            interval,
        )

    def stop(self):

        if self.scheduler.running:

            self.scheduler.shutdown(
                wait=True
            )

            logger.info(
                "Background scheduler stopped"
            )

    def get_status(self):

        job = (
            self.scheduler.get_job(
                "google_background_sync"
            )
            if self.scheduler.running
            else None
        )

        return {
            "enabled": self.is_enabled(),
            "running": self.scheduler.running,
            "next_run": (
                job.next_run_time.isoformat()
                if job and job.next_run_time
                else None
            ),
        }


scheduler_service = SchedulerService()
