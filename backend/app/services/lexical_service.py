import re

from rank_bm25 import BM25Okapi
from sqlalchemy import select

from backend.app.models.information import Information
from backend.app.models.memory_chunk import MemoryChunk
from backend.app.services.embedding_service import embedding_service
from backend.app.services.chunking_service import chunking_service


class LexicalService:

    @staticmethod
    def tokenize(text):

        return re.findall(
            r"\w+",
            text.lower()
        )

    def search(
        self,
        db,
        user_id,
        query,
        top_k=20,
        source=None,
    ):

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
            )
            .join(
                Information,
                Information.note_id == MemoryChunk.note_id,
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
            )
        )

        if source is not None:

            statement = statement.where(
                Information.source == source
            )

        rows = db.execute(
            statement
        ).mappings().all()

        if not rows:
            return []

        documents = [
            self.tokenize(row["content"])
            for row in rows
        ]

        query_tokens = self.tokenize(query)

        if not query_tokens or not any(documents):
            return []

        bm25 = BM25Okapi(documents)

        scores = bm25.get_scores(query_tokens)

        ranked_indices = sorted(
            range(len(scores)),
            key=lambda i: (
                -float(scores[i]),
                rows[i]["chunk_id"],
            ),
        )

        results = []

        query_terms = set(query_tokens)

        for index in ranked_indices:

            # Require at least one matching term.
            if not query_terms.intersection(
                documents[index]
            ):
                continue

            row = dict(rows[index])

            row["created_at"] = (
                row["created_at"].isoformat()
            )

            row["lexical_score"] = float(
                scores[index]
            )

            row["lexical_rank"] = len(results) + 1

            results.append(row)

            if len(results) >= top_k:
                break

        return results


lexical_service = LexicalService()