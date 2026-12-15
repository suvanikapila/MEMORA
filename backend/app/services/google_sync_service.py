import hashlib
import json
import logging

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.information import Information 
from backend.app.models.connected_account import ConnectedAccount

from backend.app.services.google_data_service import ( 
    google_data_service,
)

from backend.app.services.google_oauth_service import (
    google_oauth_service,
    GoogleOAuthError,
)

from backend.app.services.note_service import (        
    reset_classification,
    classify_and_persist,
)


logger = logging.getLogger("memora.google_sync")       


class GoogleSyncService:

    @staticmethod
    def now():
        return datetime.now(timezone.utc)

    @staticmethod
    def clean(value, fallback="", limit=20000):        
        return (
            str(value or "").strip() or fallback       
        )[:limit]

    def normalize(self, source, item):

        title = self.clean(
            item.get("title"),
            f"Untitled {source}",
            200,
        )

        external_id = item["external_id"]

        if source == "email":

            metadata = {
                "sender": item.get("sender"),
                "received_at": item.get("received_at"),
                "thread_id": item.get("thread_id"),    
            }

            content = (
                f"Sender: {item.get('sender')}\n"      
                f"Received: {item.get('received_at')}\n\n"
                f"{item.get('content') or ''}"
            )

        elif source == "calendar":

            start = item.get("start") or {}
            end = item.get("end") or {}

            metadata = {
                "start": start,
                "end": end,
                "location": item.get("location"),      
                "status": item.get("status"),
            }

            start_value = (
                start.get("dateTime") or start.get("date")
            )

            end_value = (
                end.get("dateTime") or end.get("date") 
            )

            content = (
                f"Start: {start_value}\n"
                f"End: {end_value}\n"
                f"Location: {item.get('location') or 'Unspecified'}\n"
                f"Status: {item.get('status')}\n\n"    
                f"{item.get('description') or ''}"     
            )

        elif source == "task":

            external_id = json.dumps([
                item["task_list_id"],
                item["external_id"],
            ])

            metadata = {
                "task_id": item["external_id"],        
                "task_list_id": item["task_list_id"],  
                "due": item.get("due"),
                "status": item.get("status"),
                "updated_at": item.get("updated_at"),  
            }

            content = (
                f"Task list: {item.get('task_list')}\n"
                f"Due: {item.get('due') or 'No deadline'}\n"
                f"Status: {item.get('status')}\n\n"    
                f"{item.get('content') or ''}"
            )

        else:
            raise ValueError("Unsupported source")     

        return {
            "title": title,
            "content": self.clean(
                content, "Content unavailable"
            ),
            "source": source,
            "external_id": external_id,
            "metadata": metadata,
        }

    @staticmethod
    def generate_hash(item, account_email):

        payload = {
            "provider": "google",
            "account": account_email,
            "external_id": item["external_id"],        
            "source": item["source"],
            "title": item["title"],
            "content": item["content"],
        }

        canonical = json.dumps(
            payload,
            sort_keys=True,
            ensure_ascii=False,
        )

        return hashlib.sha256(
            canonical.encode("utf-8")
        ).hexdigest()

    def lock_account(
        self, db, user_id, account_id, account_email   
    ):

        account = db.scalar(
            select(ConnectedAccount)
            .where(
                ConnectedAccount.account_id == account_id,
                ConnectedAccount.user_id == user_id,   
                ConnectedAccount.provider_email == account_email,
                ConnectedAccount.connection_status == "connected",
            )
            .with_for_update()
            .execution_options(populate_existing=True) 
        )

        if account is None:
            raise GoogleOAuthError(
                "Google connection changed during synchronization"
            )

        return account

    def upsert(
        self,
        db: Session,
        user_id: int,
        account_id: int,
        account_email: str,
        item: dict,
    ):

        # Serialize writes for the connected account.  
        self.lock_account(
            db, user_id, account_id, account_email     
        )

        new_hash = self.generate_hash(
            item, account_email
        )

        note = db.scalar(
            select(Information)
            .where(
                Information.user_id == user_id,        
                Information.external_provider == "google",
                Information.external_account == account_email,
                Information.source == item["source"],  
                Information.external_id == item["external_id"],
            )
            .with_for_update()
            .execution_options(populate_existing=True) 
        )

        if note is None:

            note = Information(
                user_id=user_id,
                title=item["title"],
                content=item["content"],
                source=item["source"],
                content_hash=new_hash,
                external_provider="google",
                external_account=account_email,        
                external_id=item["external_id"],       
                external_metadata=item["metadata"],    
                synced_at=self.now(),
                classification_status="pending",       
            )

            db.add(note)

            result = "created"
            should_classify = True

        elif (
            note.content_hash != new_hash
            or note.title != item["title"]
            or note.content != item["content"]
        ):

            note.title = item["title"]
            note.content = item["content"]
            note.content_hash = new_hash
            note.external_metadata = item["metadata"]  
            note.synced_at = self.now()

            reset_classification(note)

            result = "updated"
            should_classify = True

        else:

            note.external_metadata = item["metadata"]  
            note.synced_at = self.now()

            result = "unchanged"

            should_classify = (
                note.classification_status
                in ("pending", "failed")
            )

        db.commit()
        db.refresh(note)

        if should_classify:

            try:
                classify_and_persist(db, note)

            except Exception as error:

                db.rollback()

                logger.warning(
                    "Classification failed | error=%s",
                    type(error).__name__,
                )

        db.rollback()

        return result

    def sync(
        self,
        db: Session,
        user_id: int,
        email_limit: int = 20,
        calendar_days: int = 30,
        task_limit: int = 50,
    ):

        account = google_oauth_service.get_account(    
            db, user_id
        )

        if (
            account is None
            or account.connection_status != "connected"
        ):

            db.rollback()

            raise GoogleOAuthError(
                "Google account is not connected"      
            )

        account_id = account.account_id
        account_email = account.provider_email
        history_id = account.gmail_history_id
        gmail_last_synced_at = account.gmail_last_synced_at
        sync_started_at = self.now()

        db.rollback()

        summary = {
            "status": "success",
            "created": 0,
            "updated": 0,
            "unchanged": 0,
            "failed": 0,
            "sources": {},
            "errors": [],
        }

        checkpoint = None

        def fetch_email_changes():
            nonlocal checkpoint
            items, checkpoint = google_data_service.fetch_email_changes(
                db, user_id, history_id, gmail_last_synced_at, email_limit
            )
            return items

        sources = {
            "email": fetch_email_changes,
            "calendar": lambda: (
                google_data_service.fetch_calendar_events(
                    db, user_id, calendar_days
                )
            ),
            "task": lambda: google_data_service.fetch_tasks(
                db, user_id, task_limit
            ),
        }

        for source, fetch in sources.items():

            counts = {
                "status": "success",
                "fetched": 0,
                "created": 0,
                "updated": 0,
                "unchanged": 0,
                "failed": 0,
            }

            summary["sources"][source] = counts        

            try:

                items = fetch()

                counts["fetched"] = len(items)

                self.lock_account(
                    db,
                    user_id,
                    account_id,
                    account_email,
                )

                db.rollback()

            except Exception as error:

                db.rollback()

                counts["status"] = "failed"

                summary["errors"].append({
                    "source": source,
                    "error": type(error).__name__,     
                })

                continue

            for item in items:

                try:

                    normalized = self.normalize(       
                        source, item
                    )

                    result = self.upsert(
                        db,
                        user_id,
                        account_id,
                        account_email,
                        normalized,
                    )

                    counts[result] += 1
                    summary[result] += 1

                except Exception as error:

                    db.rollback()

                    counts["failed"] += 1
                    summary["failed"] += 1

                    logger.warning(
                        "Sync failed | source=%s | error=%s",
                        source,
                        type(error).__name__,
                    )

            if counts["failed"]:
                counts["status"] = "partial"

            if source == "email" and counts["status"] == "success":
                try:
                    account = self.lock_account(db, user_id, account_id, account_email)
                    if account.gmail_history_id != history_id:
                        raise GoogleOAuthError("Gmail checkpoint changed during sync")
                    if not checkpoint:
                        raise GoogleOAuthError("Gmail checkpoint unavailable")
                    account.gmail_history_id = checkpoint
                    account.gmail_last_synced_at = sync_started_at
                    db.commit()
                except Exception as error:
                    db.rollback()
                    counts["status"] = "partial"
                    summary["errors"].append({
                        "source": "email", "error": type(error).__name__,
                    })

        statuses = [
            value["status"]
            for value in summary["sources"].values()   
        ]

        if all(status == "failed" for status in statuses):
            summary["status"] = "failed"

        elif any(status != "success" for status in statuses):
            summary["status"] = "partial"

        if summary["status"] == "success":

            try:

                account = self.lock_account(
                    db,
                    user_id,
                    account_id,
                    account_email,
                )

                account.last_synced_at = self.now()    

                db.commit()

            except Exception as error:

                db.rollback()

                summary["status"] = "partial"

                summary["errors"].append({
                    "source": "connection",
                    "error": type(error).__name__,     
                })

        summary["finished_at"] = self.now().isoformat()

        return summary


google_sync_service = GoogleSyncService()
