
import hashlib
import json
import logging

from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from backend.app.database import SessionLocal

from backend.app.models.reminder import Reminder
from backend.app.models.information import Information
from backend.app.models.agent_action import AgentAction

from backend.app.schemas.reminder import (
    ReminderCreate,
    ReminderResponse
)


logger = logging.getLogger("memora.reminders")


class ReminderError(Exception):

    def __init__(self, message, status_code=409):

        super().__init__(message)

        self.status_code = status_code


class ReminderService:

    def serialize(self, reminder):

        return ReminderResponse.model_validate(
            reminder
        ).model_dump(mode="json")

    def generate_key(
        self,
        data,
        source,
        note_id=None,
        action_id=None
    ):

        payload = {

            "title": data.title.casefold().strip(),

            "remind_at": data.remind_at.astimezone(
                timezone.utc
            ).isoformat(),

            "source": source,

            "note_id": note_id,

            "action_id": (
                str(action_id)
                if action_id is not None
                else None
            )
        }

        encoded = json.dumps(
            payload,
            sort_keys=True
        ).encode("utf-8")

        return hashlib.sha256(encoded).hexdigest()

    def create(
        self,
        user_id,
        data: ReminderCreate,
        source="manual",
        note_id=None,
        action_id=None,
        evidence=None,
        requires_confirmation=False
    ):

        if source not in {
            "manual",
            "agent",
            "extraction"
        }:

            raise ReminderError(
                "Invalid reminder source",
                422
            )

        if source == "extraction":

            requires_confirmation = True

        if action_id is not None:

            try:

                action_id = UUID(str(action_id))

            except (ValueError, TypeError):

                raise ReminderError(
                    "Action not found",
                    404
                )

        key = self.generate_key(
            data,
            source,
            note_id,
            action_id
        )

        with SessionLocal() as db:

            if note_id is not None:

                owned_note = db.execute(
                    select(Information.note_id).where(
                        Information.note_id == note_id,
                        Information.user_id == user_id
                    )
                ).scalar_one_or_none()

                if owned_note is None:

                    raise ReminderError(
                        "Source note not found",
                        404
                    )

            if action_id is not None:

                owned_action = db.execute(
                    select(AgentAction.action_id).where(
                        AgentAction.action_id == action_id,
                        AgentAction.user_id == user_id
                    )
                ).scalar_one_or_none()

                if owned_action is None:

                    raise ReminderError(
                        "Source action not found",
                        404
                    )

            existing = db.execute(
                select(Reminder).where(
                    Reminder.user_id == user_id,
                    Reminder.deduplication_key == key
                )
            ).scalar_one_or_none()

            if existing is not None:

                return self.serialize(existing)

            now = datetime.now(timezone.utc)

            reminder = Reminder(

                reminder_id=uuid4(),

                user_id=user_id,

                note_id=note_id,

                action_id=action_id,

                title=data.title,

                description=data.description,

                source=source,

                priority=data.priority,

                status=(
                    "pending"
                    if requires_confirmation
                    else "scheduled"
                ),

                remind_at=data.remind_at,

                deadline_at=data.deadline_at,

                timezone=data.timezone,

                evidence=evidence,

                deduplication_key=key,

                attempt_count=0,

                created_at=now,

                updated_at=now
            )

            db.add(reminder)

            try:

                db.commit()

            except IntegrityError:

                db.rollback()

                existing = db.execute(
                    select(Reminder).where(
                        Reminder.user_id == user_id,
                        Reminder.deduplication_key == key
                    )
                ).scalar_one_or_none()

                if existing is not None:

                    return self.serialize(existing)

                raise

            db.refresh(reminder)

            logger.info(
                "Reminder created | user_id=%s | status=%s",
                user_id,
                reminder.status
            )

            return self.serialize(reminder)

    def find_owned(
        self,
        db,
        reminder_id,
        user_id,
        lock=False
    ):

        try:

            parsed_id = UUID(str(reminder_id))

        except (ValueError, TypeError):

            raise ReminderError(
                "Reminder not found",
                404
            )

        statement = select(Reminder).where(
            Reminder.reminder_id == parsed_id,
            Reminder.user_id == user_id
        )

        if lock:

            statement = statement.with_for_update()

        reminder = db.execute(
            statement
        ).scalar_one_or_none()

        if reminder is None:

            raise ReminderError(
                "Reminder not found",
                404
            )

        return reminder

    def get(self, reminder_id, user_id):

        with SessionLocal() as db:

            reminder = self.find_owned(
                db,
                reminder_id,
                user_id
            )

            return self.serialize(reminder)

    def list_reminders(
        self,
        user_id,
        status=None,
        limit=50
    ):

        with SessionLocal() as db:

            statement = select(Reminder).where(
                Reminder.user_id == user_id
            )

            if status is not None:

                statement = statement.where(
                    Reminder.status == status
                )

            statement = statement.order_by(
                Reminder.remind_at.asc(),
                Reminder.reminder_id.asc()
            ).limit(limit)

            reminders = db.execute(
                statement
            ).scalars().all()

            return [
                self.serialize(reminder)
                for reminder in reminders
            ]

    def confirm(self, reminder_id, user_id):

        with SessionLocal() as db:

            reminder = self.find_owned(
                db,
                reminder_id,
                user_id,
                lock=True
            )

            if reminder.status != "pending":

                raise ReminderError(
                    "Reminder is not awaiting confirmation"
                )

            now = datetime.now(timezone.utc)

            if reminder.remind_at <= now:

                raise ReminderError(
                    "Reminder time has already passed"
                )

            reminder.status = "scheduled"

            reminder.updated_at = now

            db.commit()
            db.refresh(reminder)

            return self.serialize(reminder)

    def cancel(self, reminder_id, user_id):

        with SessionLocal() as db:

            reminder = self.find_owned(
                db,
                reminder_id,
                user_id,
                lock=True
            )

            if reminder.status not in {
                "pending",
                "scheduled",
                "triggered"
            }:

                raise ReminderError(
                    "Reminder cannot be cancelled"
                )

            reminder.status = "cancelled"

            reminder.updated_at = datetime.now(
                timezone.utc
            )

            db.commit()
            db.refresh(reminder)

            return self.serialize(reminder)

    def trigger_due_reminders(self, limit=100):

        now = datetime.now(timezone.utc)

        with SessionLocal() as db:

            statement = (
                select(Reminder)
                .where(
                    Reminder.status == "scheduled",
                    Reminder.remind_at <= now
                )
                .order_by(
                    Reminder.remind_at.asc(),
                    Reminder.reminder_id.asc()
                )
                .limit(limit)
                .with_for_update(skip_locked=True)
            )

            reminders = db.execute(
                statement
            ).scalars().all()

            for reminder in reminders:

                reminder.status = "triggered"

                reminder.triggered_at = now

                reminder.updated_at = now

            count = len(reminders)

            db.commit()

            if count:

                logger.info(
                    "Due reminders triggered | count=%s",
                    count
                )

            return count

    def get_due(self, user_id, limit=50):

        return self.list_reminders(
            user_id=user_id,
            status="triggered",
            limit=limit
        )

    def mark_delivered(self, reminder_id, user_id):

        with SessionLocal() as db:

            reminder = self.find_owned(
                db,
                reminder_id,
                user_id,
                lock=True
            )

            if reminder.status == "delivered":

                return self.serialize(reminder)

            if reminder.status != "triggered":

                raise ReminderError(
                    "Reminder is not ready for delivery"
                )

            now = datetime.now(timezone.utc)

            reminder.status = "delivered"

            reminder.delivered_at = now

            reminder.updated_at = now

            db.commit()
            db.refresh(reminder)

            return self.serialize(reminder)

    def dismiss(self, reminder_id, user_id):

        with SessionLocal() as db:

            reminder = self.find_owned(
                db,
                reminder_id,
                user_id,
                lock=True
            )

            if reminder.status == "dismissed":

                return self.serialize(reminder)

            if reminder.status not in {
                "triggered",
                "delivered"
            }:

                raise ReminderError(
                    "Reminder cannot be dismissed"
                )

            now = datetime.now(timezone.utc)

            reminder.status = "dismissed"

            reminder.dismissed_at = now

            reminder.updated_at = now

            db.commit()
            db.refresh(reminder)

            return self.serialize(reminder)


reminder_service = ReminderService()
