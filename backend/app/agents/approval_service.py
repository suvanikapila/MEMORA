from copy import deepcopy
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from sqlalchemy import select

from backend.app.database import SessionLocal
from backend.app.models.agent_action import AgentAction

from backend.app.agents.action_security import (
    action_security,
    ActionSecurityError,
)


class ApprovalError(Exception):

    def __init__(self, message, status_code=409):

        super().__init__(message)

        self.status_code = status_code


class ApprovalService:

    EXPIRY_MINUTES = 15

    def serialize(self, record):

        return {
            "action_id": str(record.action_id),
            "user_id": record.user_id,
            "status": record.status,
            "action_plan": deepcopy(record.action_plan),
            "created_at": record.created_at,
            "expires_at": record.expires_at,
            "approved_at": record.approved_at,
            "executed_at": record.executed_at,
            "updated_at": record.updated_at,
            "result": deepcopy(record.result),
            "error": record.error,
        }

    # ==========================================
    # SHARED ACTION VALIDATION
    # ==========================================

    def validate_action(self, action_plan):

        try:

            return action_security.validate_action(
                action_plan
            )

        except ActionSecurityError as exc:

            raise ApprovalError(
                str(exc),
                status_code=409,
            ) from exc

    # ==========================================
    # CREATE PENDING ACTION
    # ==========================================

    def create(self, user_id, action_plan):

        validated = self.validate_action(action_plan)

        now = datetime.now(timezone.utc)

        with SessionLocal() as db:

            record = AgentAction(
                action_id=uuid4(),
                user_id=user_id,
                status="pending",
                action_plan=validated.model_dump(
                    mode="json"
                ),
                created_at=now,
                expires_at=now + timedelta(
                    minutes=self.EXPIRY_MINUTES
                ),
                updated_at=now,
            )

            db.add(record)
            db.commit()
            db.refresh(record)

            return self.serialize(record)

    # ==========================================
    # OWNERSHIP AND ROW LOCK
    # ==========================================

    def _find_owned(self, db, action_id, user_id):

        try:

            parsed_id = UUID(str(action_id))

        except (ValueError, TypeError):

            raise ApprovalError(
                "Action not found",
                status_code=404,
            )

        statement = (
            select(AgentAction)
            .where(
                AgentAction.action_id == parsed_id,
                AgentAction.user_id == user_id,
            )
            .with_for_update()
        )

        record = db.execute(
            statement
        ).scalar_one_or_none()

        if record is None:

            raise ApprovalError(
                "Action not found",
                status_code=404,
            )

        return record

    # ==========================================
    # EXPIRATION
    # ==========================================

    def _expire_if_needed(self, record):

        now = datetime.now(timezone.utc)

        if (
            record.status == "pending"
            and record.expires_at <= now
        ):

            record.status = "expired"
            record.updated_at = now

            return True

        return False

    # ==========================================
    # GET ACTION
    # ==========================================

    def get(self, action_id, user_id):

        with SessionLocal() as db:

            record = self._find_owned(
                db,
                action_id,
                user_id,
            )

            self._expire_if_needed(record)

            db.commit()
            db.refresh(record)

            return self.serialize(record)

    # ==========================================
    # REJECT ACTION
    # ==========================================

    def reject(self, action_id, user_id):

        with SessionLocal() as db:

            record = self._find_owned(
                db,
                action_id,
                user_id,
            )

            if self._expire_if_needed(record):

                db.commit()

                raise ApprovalError(
                    "Action has expired"
                )

            if record.status != "pending":

                raise ApprovalError(
                    "Action is no longer pending"
                )

            record.status = "rejected"

            record.updated_at = datetime.now(
                timezone.utc
            )

            db.commit()
            db.refresh(record)

            return self.serialize(record)

    # ==========================================
    # CLAIM APPROVED ACTION FOR EXECUTION
    # ==========================================

    def claim_for_execution(self, action_id, user_id):

        with SessionLocal() as db:

            record = self._find_owned(
                db,
                action_id,
                user_id,
            )

            if self._expire_if_needed(record):

                db.commit()

                raise ApprovalError(
                    "Action has expired"
                )

            if record.status != "pending":

                raise ApprovalError(
                    "Action is no longer pending"
                )

            # Revalidate stored data immediately before
            # allowing the action to enter execution.

            try:

                self.validate_action(
                    record.action_plan
                )

            except ApprovalError:

                record.status = "failed"

                record.error = (
                    "action_security_validation_failed"
                )

                record.updated_at = datetime.now(
                    timezone.utc
                )

                db.commit()

                raise ApprovalError(
                    "The action is no longer valid. "
                    "Please prepare a new action."
                )

            now = datetime.now(timezone.utc)

            record.status = "executing"
            record.approved_at = now
            record.updated_at = now

            db.commit()
            db.refresh(record)

            return self.serialize(record)

    # ==========================================
    # FINISH ACTION
    # ==========================================

    def finish(
        self,
        action_id,
        user_id,
        success,
        result=None,
        error=None,
    ):

        with SessionLocal() as db:

            record = self._find_owned(
                db,
                action_id,
                user_id,
            )

            if record.status != "executing":

                raise ApprovalError(
                    "Action is not executing"
                )

            now = datetime.now(timezone.utc)

            record.status = (
                "completed" if success else "failed"
            )

            record.result = result
            record.error = error
            record.executed_at = now
            record.updated_at = now

            db.commit()
            db.refresh(record)

            return self.serialize(record)

    # ==========================================
    # LIST OWNED ACTIONS
    # ==========================================

    def list_actions(self, user_id, limit=20):

        with SessionLocal() as db:

            statement = (
                select(AgentAction)
                .where(
                    AgentAction.user_id == user_id
                )
                .order_by(
                    AgentAction.created_at.desc(),
                    AgentAction.action_id.desc(),
                )
                .limit(limit)
                .with_for_update()
            )

            records = db.execute(
                statement
            ).scalars().all()

            for record in records:

                self._expire_if_needed(record)

            db.commit()

            return [
                self.serialize(record)
                for record in records
            ]


approval_service = ApprovalService()