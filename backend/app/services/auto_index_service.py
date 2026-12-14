
import hashlib
import json
import logging
import os

from datetime import (
    datetime,
    timedelta,
    timezone
)

from sqlalchemy import select

from backend.app.database import SessionLocal

from backend.app.models.information import Information

from backend.app.models.user import User

from backend.app.models.indexing_state import IndexingState

from backend.app.services.memory_service import memory_service

from backend.app.services.embedding_service import (
    embedding_service
)

from backend.app.services.chunking_service import (
    chunking_service
)


logger = logging.getLogger("memora.auto_index")


class AutoIndexService:

    def is_enabled(self):

        return (
            os.getenv(
                "AUTO_INDEX_ENABLED",
                "false"
            ).lower() == "true"

            and

            os.getenv(
                "AUTO_INDEX_ALLOW_EXTERNAL_PROCESSING",
                "false"
            ).lower() == "true"
        )

    def allowed_users(self):

        return {

            int(value.strip())

            for value in os.getenv(
                "AUTO_INDEX_USER_IDS",
                ""
            ).split(",")

            if value.strip().isdigit()

            and int(value.strip()) > 0
        }

    def version_key(self, content_hash):

        payload = {

            "content_hash": content_hash,

            "embedding_model": embedding_service.model,

            "embedding_version": embedding_service.VERSION,

            "chunking_version": chunking_service.VERSION
        }

        return hashlib.sha256(

            json.dumps(
                payload,
                sort_keys=True
            ).encode("utf-8")

        ).hexdigest()

    def find_candidates(self):

        allowed_users = self.allowed_users()

        if not allowed_users:

            return []

        max_attempts = max(
            1,
            int(os.getenv("AUTO_INDEX_MAX_ATTEMPTS", "3"))
        )

        batch_size = min(
            20,
            max(
                1,
                int(os.getenv("AUTO_INDEX_BATCH_SIZE", "5"))
            )
        )

        now = datetime.now(timezone.utc)

        candidates = []

        with SessionLocal() as db:

            records = db.execute(

                select(
                    Information.note_id,
                    Information.user_id,
                    Information.content_hash,
                    IndexingState
                )

                .join(
                    User,
                    User.user_id == Information.user_id
                )

                .outerjoin(
                    IndexingState,
                    IndexingState.note_id
                    == Information.note_id
                )

                .where(
                    Information.user_id.in_(allowed_users),
                    User.is_active.is_(True)
                )

                .order_by(
                    Information.updated_at.asc(),
                    Information.note_id.asc()
                )

            ).all()

            for note_id, user_id, content_hash, state in records:

                key = self.version_key(content_hash)

                if state and state.version_key == key:

                    if state.status == "embedded":

                        continue

                    if state.attempt_count >= max_attempts:

                        continue

                    if (
                        state.next_retry_at
                        and state.next_retry_at > now
                    ):

                        continue

                candidates.append({

                    "note_id": note_id,

                    "user_id": user_id,

                    "version_key": key
                })

                if len(candidates) >= batch_size:

                    break

        return candidates

    def begin_attempt(self, candidate):

        with SessionLocal() as db:

            note = db.execute(

                select(Information).where(

                    Information.note_id
                    == candidate["note_id"],

                    Information.user_id
                    == candidate["user_id"]

                ).with_for_update()

            ).scalar_one_or_none()

            if note is None:

                return False

            key = self.version_key(note.content_hash)

            if key != candidate["version_key"]:

                return False

            state = db.get(
                IndexingState,
                candidate["note_id"]
            )

            if state is None:

                state = IndexingState(

                    note_id=candidate["note_id"],

                    version_key=key,

                    attempt_count=0,

                    status="pending"
                )

                db.add(state)

            elif state.version_key != key:

                state.version_key = key

                state.attempt_count = 0

                state.last_error = None

                state.indexed_at = None

                state.next_retry_at = None

            now = datetime.now(timezone.utc)

            max_attempts = max(
                1,
                int(os.getenv("AUTO_INDEX_MAX_ATTEMPTS", "3"))
            )

            if state.status == "embedded" and state.indexed_at:

                return False

            if state.attempt_count >= max_attempts:

                return False

            if (
                state.next_retry_at
                and state.next_retry_at > now
            ):

                return False

            state.attempt_count += 1

            state.status = "processing"

            # Temporary retry delay also protects against
            # rapid retries following a process crash.

            state.next_retry_at = now + timedelta(
                minutes=10
            )

            db.commit()

            return True

    def finish_attempt(self, candidate, result):

        with SessionLocal() as db:

            note = db.execute(

                select(Information).where(

                    Information.note_id
                    == candidate["note_id"],

                    Information.user_id
                    == candidate["user_id"]

                ).with_for_update()

            ).scalar_one_or_none()

            if note is None:

                return

            state = db.get(
                IndexingState,
                candidate["note_id"]
            )

            if state is None:

                return

            if state.version_key != candidate["version_key"]:

                return

            now = datetime.now(timezone.utc)

            current_key = self.version_key(
                note.content_hash
            )

            if current_key != candidate["version_key"]:

                state.version_key = current_key

                state.status = "pending"

                state.attempt_count = 0

                state.last_error = None

                state.next_retry_at = None

                state.indexed_at = None

            elif result.get("status") in {

                "embedded",
                "already_embedded"
            }:

                state.status = "embedded"

                state.indexed_at = now

                state.next_retry_at = None

                state.last_error = None

            else:

                delay = max(
                    60,
                    int(os.getenv(
                        "AUTO_INDEX_RETRY_DELAY_SECONDS",
                        "300"
                    ))
                )

                state.status = "failed"

                state.last_error = "Memory indexing unsuccessful"

                state.next_retry_at = now + timedelta(
                    seconds=delay
                )

            db.commit()

    def process(self):

        if not self.is_enabled():

            return

        candidates = self.find_candidates()

        if not candidates:

            return

        logger.info(
            "Automatic indexing started | candidates=%s",
            len(candidates)
        )

        for candidate in candidates:

            if not self.is_enabled():

                break

            if candidate["user_id"] not in self.allowed_users():

                continue

            try:

                if not self.begin_attempt(candidate):

                    continue

                with SessionLocal() as db:

                    result = memory_service.index_note(

                        db=db,

                        user_id=candidate["user_id"],

                        note_id=candidate["note_id"],

                        allow_external_processing=True,

                        force=False
                    )

                self.finish_attempt(
                    candidate,
                    result
                )

                logger.info(

                    "Automatic indexing | note_id=%s | "
                    "status=%s | chunks=%s",

                    candidate["note_id"],

                    result.get("status"),

                    result.get("chunk_count", 0)
                )

            except Exception as error:

                logger.error(

                    "Automatic indexing failed | "
                    "note_id=%s | error=%s",

                    candidate["note_id"],

                    type(error).__name__
                )

                try:

                    self.finish_attempt(
                        candidate,
                        {"status": "failed"}
                    )

                except Exception:

                    logger.warning(
                        "Unable to persist indexing failure"
                    )


auto_index_service = AutoIndexService()
