
import hashlib
import uuid

from sqlalchemy import select, func

from backend.app.database import SessionLocal

from backend.app.models.user import User

from backend.app.models.information import Information

from backend.app.models.memory_chunk import MemoryChunk

from backend.app.services.memory_service import (
    memory_service,
)

from backend.app.services.embedding_service import (
    embedding_service,
)


def make_hash(text):

    return hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()


def main():

    db = SessionLocal()

    note_id = None

    user_id = None

    try:

        # ==================================
        # 1. FIND AN EXISTING USER
        # ==================================

        user = db.execute(

            select(User)

            .order_by(User.user_id)

            .limit(1)

        ).scalar_one_or_none()

        if user is None:

            raise RuntimeError(
                "Register a test user first."
            )

        user_id = user.user_id


        # ==================================
        # 2. CREATE SYNTHETIC INFORMATION
        # ==================================

        title = (
            "MEMORA Synthetic Memory Test "
            + uuid.uuid4().hex[:8]
        )

        content = (

            "Your technical interview is scheduled "
            "for December 15 at 11 AM. "

            "Submit your updated resume "
            "before December 12. "

            "Bring your university identity card."
        )

        note = Information(

            user_id=user_id,

            title=title,

            content=content,

            source="note",

            content_hash=make_hash(
                title + content
            )
        )

        db.add(note)

        db.commit()

        note_id = note.note_id

        print(
            "Synthetic note created:",
            note_id
        )


        # ==================================
        # 3. INITIAL STATUS
        # ==================================

        status = memory_service.get_status(

            db,

            user_id,

            note_id
        )

        assert status["status"] == "pending"

        print("Initial status test passed.")


        # ==================================
        # 4. PRIVACY VALIDATION
        # ==================================

        blocked = memory_service.index_note(

            db,

            user_id,

            note_id
        )

        assert blocked["status"] == "failed"

        assert blocked["error"] == (
            "External processing not authorized."
        )

        print("Privacy validation passed.")


        # ==================================
        # 5. GENERATE AND STORE EMBEDDINGS
        # ==================================

        indexed = memory_service.index_note(

            db,

            user_id,

            note_id,

            allow_external_processing=True
        )

        print("\nIndexing result:")

        print(indexed)

        assert indexed["status"] == "embedded"

        assert indexed["chunk_count"] == 1


        # ==================================
        # 6. VERIFY PERSISTENCE
        # ==================================

        # Read using a completely new session.

        with SessionLocal() as verification_db:

            chunks = verification_db.execute(

                select(MemoryChunk).where(

                    MemoryChunk.note_id == note_id
                )

            ).scalars().all()

            assert len(chunks) == 1

            assert len(chunks[0].embedding) == 768

            assert chunks[0].embedding_model == (
                embedding_service.model
            )

            print(
                "Persistent vector dimension:",
                len(chunks[0].embedding)
            )

        print("Persistence test passed.")


        # ==================================
        # 7. IDEMPOTENCY
        # ==================================

        repeated = memory_service.index_note(

            db,

            user_id,

            note_id,

            allow_external_processing=True
        )

        assert repeated["status"] == (
            "already_embedded"
        )

        print("Idempotency test passed.")


        # ==================================
        # 8. OWNERSHIP ISOLATION
        # ==================================

        unauthorized = memory_service.index_note(

            db,

            user_id + 1000000,

            note_id,

            allow_external_processing=True
        )

        assert unauthorized["status"] == (
            "not_found"
        )

        print("Ownership validation passed.")


        # ==================================
        # 9. SIMULATE DOCUMENT UPDATE
        # ==================================

        note = db.get(
            Information,
            note_id
        )

        note.content = (

            "Your technical interview has been "
            "rescheduled to December 18 at 2 PM."
        )

        note.content_hash = make_hash(

            note.title + note.content
        )

        db.commit()

        stale = memory_service.get_status(

            db,

            user_id,

            note_id
        )

        assert stale["status"] == "stale"

        print("Stale memory detection passed.")


        # ==================================
        # 10. RE-INDEX UPDATED INFORMATION
        # ==================================

        refreshed = memory_service.index_note(

            db,

            user_id,

            note_id,

            allow_external_processing=True
        )

        assert refreshed["status"] == "embedded"

        chunks = db.execute(

            select(MemoryChunk).where(

                MemoryChunk.note_id == note_id
            )

        ).scalars().all()

        assert len(chunks) == 1

        assert "December 18" in chunks[0].content

        assert "December 15" not in chunks[0].content

        print("Memory synchronization passed.")


        # ==================================
        # 11. CASCADE DELETION
        # ==================================

        note = db.get(
            Information,
            note_id
        )

        db.delete(note)

        db.commit()

        count = db.execute(

            select(func.count())

            .select_from(MemoryChunk)

            .where(
                MemoryChunk.note_id == note_id
            )

        ).scalar_one()

        assert count == 0

        print("Cascade deletion passed.")

        print(
            "\nALL PERSISTENT MEMORY TESTS PASSED"
        )


    finally:

        db.rollback()

        # Clean up the synthetic note even if
        # an earlier assertion fails.

        if note_id is not None:

            note = db.execute(

                select(Information).where(

                    Information.note_id == note_id,

                    Information.user_id == user_id
                )

            ).scalar_one_or_none()

            if note is not None:

                db.delete(note)

                db.commit()

        db.close()

        embedding_service.close()


if __name__ == "__main__":

    main()
