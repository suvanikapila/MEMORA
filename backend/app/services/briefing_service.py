
from datetime import datetime, timedelta, timezone

from zoneinfo import ZoneInfo

from sqlalchemy import select

from backend.app.database import SessionLocal

from backend.app.models.information import Information

from backend.app.models.reminder import Reminder


class BriefingService:

    TIMEZONE = ZoneInfo("Asia/Kolkata")

    MAX_ITEMS = 50

    def parse_datetime(self, value):

        if not value:

            return None

        try:

            parsed = datetime.fromisoformat(
                str(value).replace("Z", "+00:00")
            )

            if parsed.tzinfo is None:

                parsed = parsed.replace(
                    tzinfo=self.TIMEZONE
                )

            return parsed.astimezone(self.TIMEZONE)

        except (ValueError, TypeError):

            return None

    def build_briefing(self, user_id):

        now = datetime.now(self.TIMEZONE)

        today = now.date()

        upcoming_date = today + timedelta(days=7)

        meetings = []

        upcoming_meetings = []

        tasks = []

        overdue_tasks = []

        reminders = []

        pending_reminders = []

        recent_information = []

        with SessionLocal() as db:

            records = db.execute(

                select(Information)

                .where(
                    Information.user_id == user_id
                )

                .order_by(
                    Information.updated_at.desc()
                )

            ).scalars().all()

            for record in records:

                metadata = record.external_metadata or {}

                if not isinstance(metadata, dict):

                    metadata = {}

                # ==================================
                # CALENDAR INFORMATION
                # ==================================

                if record.source == "calendar":

                    if metadata.get("status") == "cancelled":

                        continue

                    start = (
                        metadata.get("start")
                        or metadata.get("start_time")
                    )

                    end = (
                        metadata.get("end")
                        or metadata.get("end_time")
                    )

                    if isinstance(start, dict):

                        start = (
                            start.get("dateTime")
                            or start.get("date")
                        )

                    if isinstance(end, dict):

                        end = (
                            end.get("dateTime")
                            or end.get("date")
                        )

                    start_dt = self.parse_datetime(start)

                    end_dt = self.parse_datetime(end)

                    if start_dt is None:

                        continue

                    item = {

                        "note_id": record.note_id,

                        "title": record.title,

                        "start": start_dt.isoformat(),

                        "end": (
                            end_dt.isoformat()
                            if end_dt
                            else None
                        ),

                        "location": metadata.get("location")
                    }

                    if start_dt.date() == today:

                        meetings.append(item)

                    elif today < start_dt.date() <= upcoming_date:

                        upcoming_meetings.append(item)

                # ==================================
                # GOOGLE TASKS
                # ==================================

                elif record.source == "task":

                    if metadata.get("status") == "completed":

                        continue

                    due = (
                        metadata.get("due_date")
                        or metadata.get("due")
                    )

                    due_date = None

                    if due:

                        try:

                            due_date = datetime.fromisoformat(
                                str(due).replace("Z", "+00:00")
                            ).date()

                        except (ValueError, TypeError):

                            pass

                    item = {

                        "note_id": record.note_id,

                        "title": record.title,

                        "due_date": (
                            due_date.isoformat()
                            if due_date
                            else None
                        ),

                        "status": metadata.get(
                            "status",
                            "needsAction"
                        )
                    }

                    if due_date and due_date < today:

                        overdue_tasks.append(item)

                    elif (
                        due_date is None
                        or due_date <= upcoming_date
                    ):

                        tasks.append(item)

                # ==================================
                # RECENTLY CAPTURED INFORMATION
                # ==================================

                if len(recent_information) < 10:

                    recent_information.append({

                        "note_id": record.note_id,

                        "title": record.title,

                        "source": record.source,

                        "category": (
                            record.effective_category
                        ),

                        "created_at": (
                            record.created_at.isoformat()
                        )
                    })

            # ======================================
            # PERSISTENT REMINDERS
            # ======================================

            reminder_records = db.execute(

                select(Reminder)

                .where(

                    Reminder.user_id == user_id,

                    Reminder.status.in_([
                        "pending",
                        "scheduled",
                        "triggered"
                    ])
                )

                .order_by(
                    Reminder.remind_at.asc()
                )

            ).scalars().all()

            for record in reminder_records:

                remind_at = record.remind_at.astimezone(
                    self.TIMEZONE
                )

                item = {

                    "reminder_id": str(record.reminder_id),

                    "title": record.title,

                    "priority": record.priority,

                    "status": record.status,

                    "remind_at": remind_at.isoformat(),

                    "source": record.source
                }

                if record.status == "pending":

                    pending_reminders.append(item)

                elif (
                    record.status == "triggered"
                    or remind_at.date() <= upcoming_date
                ):

                    reminders.append(item)

        meetings.sort(
            key=lambda item: item["start"]
        )

        upcoming_meetings.sort(
            key=lambda item: item["start"]
        )

        tasks.sort(
            key=lambda item: item["due_date"] or "9999-12-31"
        )

        overdue_tasks.sort(
            key=lambda item: item["due_date"]
        )

        summary = (

            f"You have {len(meetings)} calendar events today, "

            f"{len(upcoming_meetings)} upcoming events, "

            f"{len(tasks)} open tasks due within seven days "
            f"or without a deadline, "

            f"{len(overdue_tasks)} overdue tasks, "

            f"{len(reminders)} active reminders in the "
            f"briefing window and "

            f"{len(pending_reminders)} reminders "
            f"awaiting confirmation."
        )

        return {

            "status": "success",

            "date": today.isoformat(),

            "timezone": "Asia/Kolkata",

            "generated_at": now.isoformat(),

            "summary": summary,

            "counts": {

                "today_meetings": len(meetings),

                "upcoming_meetings": len(upcoming_meetings),

                "open_tasks": len(tasks),

                "overdue_tasks": len(overdue_tasks),

                "active_reminders": len(reminders),

                "pending_reminders": len(pending_reminders)
            },

            "today_meetings": meetings[:self.MAX_ITEMS],

            "upcoming_meetings": upcoming_meetings[:self.MAX_ITEMS],

            "open_tasks": tasks[:self.MAX_ITEMS],

            "overdue_tasks": overdue_tasks[:self.MAX_ITEMS],

            "active_reminders": reminders[:self.MAX_ITEMS],

            "pending_reminders": pending_reminders[:self.MAX_ITEMS],

            "recent_information": recent_information
        }


briefing_service = BriefingService()
