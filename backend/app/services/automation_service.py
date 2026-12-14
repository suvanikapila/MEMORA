
import logging

from datetime import (
    datetime,
    timedelta,
    time,
    date,
    timezone
)

from zoneinfo import ZoneInfo

from sqlalchemy import select

from backend.app.database import SessionLocal

from backend.app.models.information import Information

from backend.app.services.llm_service import llm_service

from backend.app.services.reminder_service import (
    reminder_service,
    ReminderError
)

from backend.app.schemas.reminder import ReminderCreate


logger = logging.getLogger("memora.automation")


class AutomationService:

    TIMEZONE = ZoneInfo("Asia/Kolkata")

    REMINDER_HOUR = 9

    ADVANCE_DAYS = 1

    MAX_CANDIDATES = 10

    def calculate_reminder_time(self, deadline):

        now = datetime.now(self.TIMEZONE)

        reminder_date = deadline - timedelta(
            days=self.ADVANCE_DAYS
        )

        remind_at = datetime.combine(
            reminder_date,
            time(hour=self.REMINDER_HOUR),
            tzinfo=self.TIMEZONE
        )

        # Date-only deadlines do not imply a specific
        # deadline time.

        if deadline < now.date():

            return None

        if remind_at <= now:

            remind_at = now + timedelta(minutes=5)

        if remind_at.date() > deadline:

            return None

        return remind_at

    def extract_reminders(
        self,
        user_id,
        note_id,
        allow_external_processing=False
    ):

        if not allow_external_processing:

            return {
                "status": "consent_required",
                "note_id": note_id,
                "count": 0,
                "reminders": [],
                "skipped": 0
            }

        with SessionLocal() as db:

            note = db.execute(
                select(Information).where(
                    Information.note_id == note_id,
                    Information.user_id == user_id
                )
            ).scalar_one_or_none()

            if note is None:

                raise ReminderError(
                    "Source note not found",
                    404
                )

            title = note.title

            content = note.content

            content_hash = note.content_hash

            reference_date = (
                note.created_at
                .astimezone(self.TIMEZONE)
                .date()
            )

        try:

            extraction = llm_service.extract(

                title=title,

                content=content,

                reference_date=reference_date,

                allow_external_processing=True
            )

            if hasattr(extraction, "model_dump"):

                extraction = extraction.model_dump(
                    mode="json"
                )

            if extraction.get("status") != "extracted":

                return {
                    "status": "extraction_failed",
                    "note_id": note_id,
                    "count": 0,
                    "reminders": [],
                    "skipped": 0
                }

            data = extraction.get("data") or {}

            if hasattr(data, "model_dump"):

                data = data.model_dump(mode="json")

            tasks = data.get("tasks") or []

            reminders = []

            skipped = 0

            # Ensure the source has not changed
            # during external processing.

            with SessionLocal() as db:

                current_hash = db.execute(
                    select(Information.content_hash)
                    .where(
                        Information.note_id == note_id,
                        Information.user_id == user_id
                    )
                ).scalar_one_or_none()

            if current_hash != content_hash:

                return {
                    "status": "source_changed",
                    "note_id": note_id,
                    "count": 0,
                    "reminders": [],
                    "skipped": 0
                }

            for task in tasks[:self.MAX_CANDIDATES]:

                try:

                    if hasattr(task, "model_dump"):

                        task = task.model_dump(
                            mode="json"
                        )

                    task_title = str(
                        task.get("title") or ""
                    ).strip()

                    deadline = task.get("deadline")

                    evidence = str(
                        task.get("evidence") or ""
                    ).strip()

                    if (
                        not task_title
                        or not deadline
                        or not evidence
                    ):

                        skipped += 1

                        continue

                    normalized_content = " ".join(
                        content.split()
                    ).casefold()

                    normalized_evidence = " ".join(
                        evidence.split()
                    ).casefold()

                    if normalized_evidence not in normalized_content:

                        skipped += 1

                        continue

                    if isinstance(deadline, datetime):

                        deadline = deadline.date()

                    elif isinstance(deadline, str):

                        deadline = date.fromisoformat(
                            deadline
                        )

                    if not isinstance(deadline, date):

                        skipped += 1

                        continue

                    remind_at = (
                        self.calculate_reminder_time(
                            deadline
                        )
                    )

                    if remind_at is None:

                        skipped += 1

                        continue

                    reminder_data = ReminderCreate(

                        title=task_title[:200],

                        description=(
                            f"Extracted from stored information. "
                            f"Deadline: {deadline.isoformat()}."
                        ),

                        remind_at=remind_at,

                        priority="medium",

                        timezone="Asia/Kolkata"
                    )

                    reminder = reminder_service.create(

                        user_id=user_id,

                        data=reminder_data,

                        source="extraction",

                        note_id=note_id,

                        evidence=evidence,

                        requires_confirmation=True
                    )

                    reminders.append(reminder)

                except Exception as exc:

                    skipped += 1

                    logger.warning(
                        "Candidate skipped | error=%s",
                        type(exc).__name__
                    )

            skipped += max(
                0,
                len(tasks) - self.MAX_CANDIDATES
            )

            # Avoid returning repeated reminder IDs.

            reminders = list({
                item["reminder_id"]: item
                for item in reminders
            }.values())

            logger.info(
                "Reminder extraction completed | "
                "user_id=%s | candidates=%s | skipped=%s",
                user_id,
                len(reminders),
                skipped
            )

            return {
                "status": "completed",
                "note_id": note_id,
                "count": len(reminders),
                "reminders": reminders,
                "skipped": skipped
            }

        except Exception as exc:

            logger.error(
                "Automation extraction failed | error=%s",
                type(exc).__name__
            )

            return {
                "status": "failed",
                "note_id": note_id,
                "count": 0,
                "reminders": [],
                "skipped": 0
            }


automation_service = AutomationService()
