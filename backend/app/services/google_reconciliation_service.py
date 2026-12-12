
import json
import logging

from datetime import datetime, timezone

from sqlalchemy import select

from backend.app.models.information import Information

from backend.app.services.google_oauth_service import (
    google_oauth_service,
)

from backend.app.services.note_service import (
    reset_classification,
)

from backend.app.services.google_sync_service import (
    google_sync_service,
)


logger = logging.getLogger("memora.reconciliation")


class GoogleReconciliationService:

    def find_record(
        self,
        db,
        user_id,
        account_email,
        source,
        external_id,
    ):

        statement = (
            select(Information)
            .where(
                Information.user_id == user_id,
                Information.external_provider == "google",
                Information.external_account == account_email,
                Information.source == source,
                Information.external_id == external_id,
            )
            .with_for_update()
        )

        return db.scalar(statement)

    def get_account_email(self, db, user_id):

        account = google_oauth_service.get_account(
            db,
            user_id,
        )

        if account is None:

            return None

        if account.connection_status != "connected":

            return None

        return account.provider_email

    # ==========================================
    # Remove confirmed deleted resources
    # ==========================================

    def remove_record(
        self,
        db,
        user_id,
        account_email,
        source,
        external_id,
    ):

        note = self.find_record(
            db,
            user_id,
            account_email,
            source,
            external_id,
        )

        if note is None:

            db.rollback()

            return "not_found"

        db.delete(note)
        db.commit()

        return "removed"

    # ==========================================
    # Resolve imported task identity
    # ==========================================

    def find_task_identity(
        self,
        db,
        user_id,
        account_email,
        task_list_id,
        task_id,
    ):

        if task_list_id != "@default":

            return json.dumps([
                task_list_id,
                task_id,
            ])

        statement = select(Information).where(
            Information.user_id == user_id,
            Information.external_provider == "google",
            Information.external_account == account_email,
            Information.source == "task",
        )

        notes = db.scalars(statement).all()

        matches = []

        for note in notes:

            metadata = note.external_metadata or {}

            if metadata.get("task_id") == task_id:

                matches.append(note.external_id)

        if len(matches) == 1:

            return matches[0]

        return None

    # ==========================================
    # Reconcile completed tasks
    # ==========================================

    def mark_task_completed(
        self,
        db,
        user_id,
        account_email,
        external_id,
        remote_data,
    ):

        note = self.find_record(
            db,
            user_id,
            account_email,
            "task",
            external_id,
        )

        if note is None:

            db.rollback()

            return "not_found"

        metadata = dict(
            note.external_metadata or {}
        )

        metadata["status"] = "completed"

        metadata["completed_at"] = (
            remote_data.get("completed")
            or datetime.now(timezone.utc).isoformat()
        )

        lines = note.content.splitlines()

        for index, line in enumerate(lines):

            if line.startswith("Status:"):

                lines[index] = "Status: completed"
                break

        else:

            lines.append("Status: completed")

        note.content = "\n".join(lines)

        note.external_metadata = metadata

        note.synced_at = datetime.now(
            timezone.utc
        )

        note.content_hash = (
            google_sync_service.generate_hash(
                {
                    "title": note.title,
                    "content": note.content,
                    "source": note.source,
                    "external_id": note.external_id,
                },
                account_email,
            )
        )

        reset_classification(note)

        db.commit()

        return "completed"

    # ==========================================
    # Reconcile successful Google actions
    # ==========================================

    def reconcile(
        self,
        db,
        user_id,
        account_email,
        result,
        task_list_id="@default",
    ):

        if result.get("status") != "success":

            return "skipped"

        resource = result.get("resource")
        action = result.get("action")
        external_id = result.get("external_id")

        remote_data = result.get("data") or {}

        if not external_id or not account_email:

            return "skipped"

        if resource == "task":

            external_id = self.find_task_identity(
                db,
                user_id,
                account_email,
                task_list_id,
                external_id,
            )

            if external_id is None:

                db.rollback()

                return "not_found"

        if action == "delete":

            return self.remove_record(
                db,
                user_id,
                account_email,
                resource,
                external_id,
            )

        if resource == "task" and (
            action == "complete"
            or remote_data.get("status") == "completed"
        ):

            return self.mark_task_completed(
                db,
                user_id,
                account_email,
                external_id,
                remote_data,
            )

        db.rollback()

        return "next_sync"


google_reconciliation_service = (
    GoogleReconciliationService()
)
