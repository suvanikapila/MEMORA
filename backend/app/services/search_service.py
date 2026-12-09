
import logging
import time

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.information import Information
from backend.app.models.memory_chunk import MemoryChunk

from backend.app.services.embedding_service import (
    embedding_service,
)

from backend.app.services.chunking_service import (
    chunking_service,
)


logger = logging.getLogger("memora.search")


class SearchService:

    DIMENSION = 768

    DEFAULT_TOP_K = 5

    DEFAULT_THRESHOLD = 0.65

    VALID_SOURCES = {
        "note",
        "email",
        "document",
        "calendar",
    }


    def search(
        self,
        db: Session,
        user_id: int,
        query: str,
        top_k: int = DEFAULT_TOP_K,
        min_similarity: float = DEFAULT_THRESHOLD,
        source: str | None = None,
        allow_external_processing: bool = False,
    ):

        started = time.perf_counter()

        result = {
            "status": "failed",
            "query": query,
            "results": [],
            "count": 0,
            "embedding_latency_ms": None,
            "database_latency_ms": None,
            "total_latency_ms": None,
            "error": None,
        }

        try:

            # ==============================
            # 1. PRIVACY AND VALIDATION
            # ==============================

            if not allow_external_processing:

                result["error"] = (
                    "External processing not authorized."
                )

                return result

            if not isinstance(query, str):

                result["error"] = (
                    "Query must be a string."
                )

                return result

            query = query.strip()

            if not query or len(query) > 1000:

                result["error"] = (
                    "Query must contain 1-1000 characters."
                )

                return result

            if not 1 <= top_k <= 20:

                result["error"] = (
                    "top_k must be between 1 and 20."
                )

                return result

            if not 0 <= min_similarity <= 1:

                result["error"] = (
                    "Similarity threshold must be "
                    "between 0 and 1."
                )

                return result

            if (
                source is not None
                and source not in self.VALID_SOURCES
            ):

                result["error"] = "Invalid source."

                return result

            if embedding_service.dimension != self.DIMENSION:

                result["error"] = (
                    "Embedding dimension mismatch."
                )

                return result


            # ==============================
            # 2. GENERATE QUERY EMBEDDING
            # ==============================

            response = embedding_service.embed_query(

                query,

                allow_external_processing=True,
            )

            result["embedding_latency_ms"] = (
                response["latency_ms"]
            )

            if response["status"] != "embedded":

                result["error"] = (
                    "Query embedding generation failed."
                )

                return result

            query_vector = response["embeddings"][0]

            if len(query_vector) != self.DIMENSION:

                result["error"] = (
                    "Invalid query vector dimension."
                )

                return result


            # ==============================
            # 3. VECTOR DISTANCE EXPRESSION
            # ==============================

            distance = (
                MemoryChunk.embedding.cosine_distance(
                    query_vector
                )
            )

            similarity = (
                1.0 - distance
            ).label("similarity")


            # ==============================
            # 4. METADATA-FILTERED SEARCH
            # ==============================

            statement = (

                select(

                    MemoryChunk.chunk_id,

                    MemoryChunk.note_id,

                    MemoryChunk.chunk_index,

                    MemoryChunk.content,

                    MemoryChunk.start_char,

                    MemoryChunk.end_char,

                    Information.title,

                    Information.source,

                    Information.created_at,

                    similarity,
                )

                .join(

                    Information,

                    Information.note_id
                    == MemoryChunk.note_id,
                )

                .where(

                    Information.user_id == user_id,

                    MemoryChunk.source_content_hash
                    == Information.content_hash,

                    MemoryChunk.embedding_model
                    == embedding_service.model,

                    MemoryChunk.embedding_version
                    == embedding_service.VERSION,

                    MemoryChunk.chunking_version
                    == chunking_service.VERSION,

                    distance <= 1.0 - min_similarity,
                )
            )

            if source is not None:

                statement = statement.where(

                    Information.source == source
                )

            statement = (

                statement

                .order_by(
                    distance.asc(),
                    MemoryChunk.chunk_id.asc(),
                )

                .limit(top_k)
            )


            # ==============================
            # 5. EXECUTE DATABASE QUERY
            # ==============================

            database_started = time.perf_counter()

            rows = db.execute(
                statement
            ).mappings().all()

            result["database_latency_ms"] = round(

                (
                    time.perf_counter()
                    - database_started
                ) * 1000,

                3,
            )


            # ==============================
            # 6. FORMAT RETRIEVED MEMORIES
            # ==============================

            memories = []

            for rank, row in enumerate(
                rows,
                start=1,
            ):

                memories.append({

                    "rank": rank,

                    "chunk_id": row["chunk_id"],

                    "note_id": row["note_id"],

                    "chunk_index": row["chunk_index"],

                    "title": row["title"],

                    "content": row["content"],

                    "source": row["source"],

                    "similarity": round(
                        float(row["similarity"]),
                        6,
                    ),

                    "start_char": row["start_char"],

                    "end_char": row["end_char"],

                    "created_at": (
                        row["created_at"].isoformat()
                    ),
                })

            result["results"] = memories

            result["count"] = len(memories)

            result["status"] = (
                "success"
                if memories
                else "no_results"
            )

            return result


        except Exception as error:

            db.rollback()

            logger.error(

                "Semantic search failed. Type=%s",

                type(error).__name__,
            )

            result["error"] = (
                f"Semantic search failed: "
                f"{type(error).__name__}"
            )

            return result


        finally:

            result["total_latency_ms"] = round(

                (
                    time.perf_counter()
                    - started
                ) * 1000,

                3,
            )


search_service = SearchService()
