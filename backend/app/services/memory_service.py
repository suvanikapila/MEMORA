
import logging
import time

from sqlalchemy import select, delete

from sqlalchemy.orm import Session

from backend.app.models.information import Information

from backend.app.models.memory_chunk import MemoryChunk

from backend.app.services.chunking_service import (
    chunking_service,
)

from backend.app.services.embedding_service import (
    embedding_service,
)


logger = logging.getLogger("memora.memory")


class MemoryService:

    DIMENSION = 768


    # ======================================
    # 1. OWNERSHIP VALIDATION
    # ======================================

    @staticmethod
    def find_owned_note(
        db,
        user_id,
        note_id,
        lock=False
    ):

        statement = select(Information).where(

            Information.note_id == note_id,

            Information.user_id == user_id,
        )

        if lock:

            statement = statement.with_for_update()

        return db.execute(
            statement.execution_options(
                populate_existing=True
            )
        ).scalar_one_or_none()


    # ======================================
    # 2. MEMORY STATUS
    # ======================================

    def get_status(
        self,
        db: Session,
        user_id: int,
        note_id: int
    ):

        note = self.find_owned_note(
            db,
            user_id,
            note_id
        )

        if note is None:

            return {
                "status": "not_found",
                "note_id": note_id,
                "chunk_count": 0,
            }

        chunks = db.execute(

            select(MemoryChunk)

            .where(
                MemoryChunk.note_id == note_id
            )

            .order_by(
                MemoryChunk.chunk_index
            )

        ).scalars().all()

        if not chunks:

            status = "pending"

        else:

            expected = chunking_service.chunk_document(
                note.title,
                note.content
            )

            valid = (

                len(chunks) == len(expected)

                and all(

                    stored.source_content_hash
                    == note.content_hash

                    and stored.embedding_model
                    == embedding_service.model

                    and stored.embedding_version
                    == embedding_service.VERSION

                    and stored.chunking_version
                    == chunking_service.VERSION

                    and stored.chunk_index
                    == current.chunk_index

                    and stored.content_hash
                    == current.content_hash

                    for stored, current in zip(
                        chunks,
                        expected
                    )
                )
            )

            status = (
                "embedded"
                if valid
                else "stale"
            )

        return {

            "status": status,

            "note_id": note_id,

            "chunk_count": len(chunks),

            "model": embedding_service.model,

            "dimension": self.DIMENSION,
        }


    # ======================================
    # 3. GENERATE AND STORE MEMORY
    # ======================================

    def index_note(
        self,
        db: Session,
        user_id: int,
        note_id: int,
        allow_external_processing=False,
        force=False
    ):

        start = time.perf_counter()

        result = {

            "status": "failed",

            "note_id": note_id,

            "chunk_count": 0,

            "model": embedding_service.model,

            "dimension": self.DIMENSION,

            "latency_ms": None,

            "error": None,
        }

        try:

            # Do not commit unrelated pending changes.

            if db.new or db.dirty or db.deleted:

                result["error"] = (
                    "Use a dedicated clean database session."
                )

                return result


            # Ownership check

            note = self.find_owned_note(
                db,
                user_id,
                note_id
            )

            if note is None:

                db.rollback()

                result["status"] = "not_found"

                result["error"] = (
                    "Information not found."
                )

                return result


            # Privacy authorization

            if not allow_external_processing:

                db.rollback()

                result["error"] = (
                    "External processing not authorized."
                )

                return result


            # Configuration validation

            if embedding_service.dimension != self.DIMENSION:

                db.rollback()

                result["error"] = (
                    "Embedding dimension does not "
                    "match database schema."
                )

                return result


            # Avoid unnecessary re-embedding

            current = self.get_status(
                db,
                user_id,
                note_id
            )

            if (
                current["status"] == "embedded"
                and not force
            ):

                result["status"] = "already_embedded"

                result["chunk_count"] = (
                    current["chunk_count"]
                )

                db.rollback()

                return result


            # Capture source snapshot

            title = note.title

            content = note.content

            source_hash = note.content_hash


            # Release read transaction before API calls.

            db.rollback()


            # Generate chunks

            chunks = chunking_service.chunk_document(
                title,
                content
            )

            if not chunks:

                result["error"] = (
                    "No valid chunks generated."
                )

                return result


            # Generate embeddings in batches.

            vectors = []

            batch_size = (
                embedding_service.MAX_BATCH_SIZE
            )

            for start_index in range(
                0,
                len(chunks),
                batch_size
            ):

                batch = chunks[
                    start_index:start_index + batch_size
                ]

                texts = [
                    chunk.content
                    for chunk in batch
                ]

                response = (
                    embedding_service.embed_documents(

                        texts,

                        allow_external_processing=True
                    )
                )

                if response["status"] != "embedded":

                    result["error"] = response["error"]

                    return result

                vectors.extend(
                    response["embeddings"]
                )


            if len(vectors) != len(chunks):

                result["error"] = (
                    "Embedding count mismatch."
                )

                return result


            # ==================================
            # 4. FINAL TRANSACTION
            # ==================================

            # Lock the parent record while replacing
            # its memory chunks.

            current_note = self.find_owned_note(

                db,

                user_id,

                note_id,

                lock=True
            )

            if current_note is None:

                db.rollback()

                result["status"] = "not_found"

                result["error"] = (
                    "Information was deleted."
                )

                return result


            # Reject embeddings generated from old data.

            if (
                current_note.content_hash
                != source_hash
            ):

                db.rollback()

                result["status"] = "stale"

                result["error"] = (
                    "Information changed during indexing."
                )

                return result


            # Replace previous chunks atomically.

            db.execute(

                delete(MemoryChunk).where(

                    MemoryChunk.note_id == note_id
                )
            )

            records = []

            for chunk, vector in zip(
                chunks,
                vectors
            ):

                records.append(

                    MemoryChunk(

                        note_id=note_id,

                        chunk_index=chunk.chunk_index,

                        content=chunk.content,

                        start_char=chunk.start_char,

                        end_char=chunk.end_char,

                        content_hash=chunk.content_hash,

                        source_content_hash=source_hash,

                        embedding=vector,

                        embedding_model=(
                            embedding_service.model
                        ),

                        embedding_version=(
                            embedding_service.VERSION
                        ),

                        chunking_version=(
                            chunking_service.VERSION
                        ),
                    )
                )

            db.add_all(records)

            db.commit()

            result["status"] = "embedded"

            result["chunk_count"] = len(records)

            return result


        except Exception as error:

            db.rollback()

            logger.error(

                "Memory indexing failed. Type=%s",

                type(error).__name__
            )

            result["error"] = (
                f"Memory indexing failed: "
                f"{type(error).__name__}"
            )

            return result


        finally:

            result["latency_ms"] = round(

                (time.perf_counter() - start) * 1000,

                3
            )


    # ======================================
    # 5. DELETE SEMANTIC MEMORY
    # ======================================

    def delete_memory(
        self,
        db: Session,
        user_id: int,
        note_id: int
    ):

        if db.new or db.dirty or db.deleted:

            raise ValueError(
                "Use a dedicated clean database session."
            )

        try:

            note = self.find_owned_note(

                db,

                user_id,

                note_id,

                lock=True
            )

            if note is None:

                db.rollback()

                return None

            deleted = db.execute(

                delete(MemoryChunk).where(

                    MemoryChunk.note_id == note_id
                )
            )

            count = deleted.rowcount

            db.commit()

            return count

        except Exception:

            db.rollback()

            raise


memory_service = MemoryService()
