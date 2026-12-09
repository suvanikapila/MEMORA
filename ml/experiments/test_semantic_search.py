
import hashlib
import uuid

import numpy as np

from unittest.mock import patch

from sqlalchemy import select, delete

from backend.app.database import SessionLocal

from backend.app.models.user import User
from backend.app.models.information import Information
from backend.app.models.memory_chunk import MemoryChunk

from backend.app.services.chunking_service import (
    chunking_service,
)

from backend.app.services.embedding_service import (
    embedding_service,
)

from backend.app.services.search_service import (
    search_service,
)


DOCUMENTS = [

    (
        "Resume submission",
        "Submit your updated resume by December 12.",
        "email",
    ),

    (
        "Technical interview",
        "Your technical interview is scheduled "
        "for December 15 at 11 AM.",
        "email",
    ),

    (
        "Electricity payment",
        "Pay your electricity bill of INR 2500 "
        "before December 20.",
        "note",
    ),

    (
        "Project meeting",
        "The project meeting is scheduled "
        "for tomorrow at 3 PM.",
        "calendar",
    ),

    (
        "Semester examinations",
        "Your semester examinations begin next Monday.",
        "document",
    ),

    (
        "Recruitment update",
        "Your job application has been shortlisted "
        "for the next recruitment round.",
        "email",
    ),

    (
        "Academic assignment",
        "Complete the academic assignment before Friday.",
        "note",
    ),

    (
        "Bank transaction",
        "Your bank transaction was completed successfully.",
        "email",
    ),

    (
        "Office announcement",
        "The office will remain closed on Friday.",
        "email",
    ),

    (
        "Birthday celebration",
        "Attend the birthday celebration "
        "on Saturday evening.",
        "calendar",
    ),
]


QUERIES = [

    ("When should I send my CV?", 0),

    ("What time is my job interview?", 1),

    ("When do I need to clear my power bill?", 2),

    ("When is the team discussion?", 3),

    ("When do my college exams start?", 4),

    ("Did I qualify for the recruitment round?", 5),

    ("What is my coursework deadline?", 6),

    ("Was my payment transaction successful?", 7),

    ("Is the workplace open on Friday?", 8),

    ("When is the birthday party?", 9),
]


UNRELATED_QUERIES = [

    "How do penguins survive in Antarctica?",

    "What is the distance between Earth and Mars?",

    "How do volcanoes erupt?",

    "Explain the history of ancient Egypt.",

    "How does photosynthesis work?",
]


def make_hash(text):

    return hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()


def require_success(response):

    if response["status"] != "embedded":

        raise RuntimeError(
            f"Embedding failed: {response['error']}"
        )

    return response["embeddings"]


def main():

    db = SessionLocal()

    created_note_ids = []

    user_id = None

    try:

        # ==================================
        # 1. FIND AN EXISTING TEST USER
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

        # Use an isolated test account so that
        # existing indexed memories do not affect
        # the controlled retrieval benchmark.

        existing_memory = db.execute(

            select(MemoryChunk.chunk_id)

            .join(
                Information,
                Information.note_id
                == MemoryChunk.note_id,
            )

            .where(
                Information.user_id == user_id
            )

            .limit(1)

        ).scalar_one_or_none()

        if existing_memory is not None:

            raise RuntimeError(
                "Use an isolated test user with "
                "no existing indexed memories."
            )


        # ==================================
        # 2. CREATE SYNTHETIC DOCUMENTS
        # ==================================

        records = []

        run_id = uuid.uuid4().hex

        for index, (title, content, source) in enumerate(
            DOCUMENTS
        ):

            note = Information(

                user_id=user_id,

                title=title,

                content=content,

                source=source,

                content_hash=make_hash(
                    run_id + str(index) + title + content
                ),
            )

            db.add(note)

            records.append(note)

        db.flush()

        created_note_ids = [
            note.note_id for note in records
        ]

        db.commit()

        print("Synthetic documents created:", len(records))


        # ==================================
        # 3. CHUNK ALL DOCUMENTS
        # ==================================

        chunk_records = []

        for note in records:

            chunks = chunking_service.chunk_document(

                note.title,

                note.content,
            )

            for chunk in chunks:

                chunk_records.append({

                    "note_id": note.note_id,

                    "source_hash": note.content_hash,

                    "chunk": chunk,
                })

        texts = [

            item["chunk"].content

            for item in chunk_records
        ]

        db.rollback()


        # ==================================
        # 4. BATCH DOCUMENT EMBEDDINGS
        # ==================================

        document_response = (
            embedding_service.embed_documents(

                texts,

                allow_external_processing=True,
            )
        )

        document_vectors = require_success(
            document_response
        )

        assert len(document_vectors) == len(chunk_records)


        # ==================================
        # 5. PERSIST ALL VECTORS
        # ==================================

        for item, vector in zip(
            chunk_records,
            document_vectors,
        ):

            chunk = item["chunk"]

            db.add(

                MemoryChunk(

                    note_id=item["note_id"],

                    chunk_index=chunk.chunk_index,

                    content=chunk.content,

                    start_char=chunk.start_char,

                    end_char=chunk.end_char,

                    content_hash=chunk.content_hash,

                    source_content_hash=item["source_hash"],

                    embedding=vector,

                    embedding_model=embedding_service.model,

                    embedding_version=embedding_service.VERSION,

                    chunking_version=chunking_service.VERSION,
                )
            )

        db.commit()

        print("Persistent chunks:", len(chunk_records))


        # ==================================
        # 6. BATCH QUERY EMBEDDINGS
        # ==================================

        query_texts = [

            query for query, _ in QUERIES

        ] + UNRELATED_QUERIES

        query_response = embedding_service.embed(

            query_texts,

            task_type="RETRIEVAL_QUERY",

            allow_external_processing=True,
        )

        query_vectors = require_success(
            query_response
        )

        assert len(query_vectors) == len(query_texts)

        vectors_by_query = dict(
            zip(query_texts, query_vectors)
        )


        # Reuse real Gemini embeddings instead of
        # making repeated network requests.

        def cached_query_embedding(
            query,
            allow_external_processing=False,
        ):

            assert allow_external_processing

            return {

                "status": "embedded",

                "embeddings": [
                    vectors_by_query[query]
                ],

                "latency_ms": 0.0,

                "error": None,
            }


        # ==================================
        # 7. EVALUATE DATABASE RETRIEVAL
        # ==================================

        top1 = 0

        recall3 = 0

        reciprocal_ranks = []

        database_latencies = []

        positive_scores = []

        negative_scores = []

        with patch.object(

            embedding_service,

            "embed_query",

            side_effect=cached_query_embedding,

        ) as mocked_embedding:

            print("\n=== RETRIEVAL RESULTS ===")

            for query, expected_index in QUERIES:

                expected_note_id = (
                    created_note_ids[expected_index]
                )

                result = search_service.search(

                    db,

                    user_id,

                    query,

                    top_k=3,

                    min_similarity=0.0,

                    allow_external_processing=True,
                )

                assert result["status"] == "success", result

                retrieved_ids = [

                    item["note_id"]

                    for item in result["results"]
                ]

                if retrieved_ids[0] == expected_note_id:

                    top1 += 1

                reciprocal_rank = 0.0

                if expected_note_id in retrieved_ids:

                    recall3 += 1

                    rank = (
                        retrieved_ids.index(
                            expected_note_id
                        ) + 1
                    )

                    reciprocal_rank = 1.0 / rank

                    positive_scores.append(

                        result["results"][rank - 1][
                            "similarity"
                        ]
                    )

                reciprocal_ranks.append(
                    reciprocal_rank
                )

                database_latencies.append(

                    result["database_latency_ms"]
                )

                print("\nQuery:", query)

                for item in result["results"]:

                    print(

                        item["rank"],

                        item["similarity"],

                        item["title"],
                    )


            # ==============================
            # 8. UNRELATED QUERIES
            # ==============================

            print("\n=== UNRELATED QUERIES ===")

            for query in UNRELATED_QUERIES:

                result = search_service.search(

                    db,

                    user_id,

                    query,

                    top_k=1,

                    min_similarity=0.0,

                    allow_external_processing=True,
                )

                assert result["status"] in (
                    "success",
                    "no_results",
                )

                score = (

                    result["results"][0]["similarity"]

                    if result["results"]

                    else 0.0
                )

                negative_scores.append(score)

                print(query, "->", score)


            # ==============================
            # 9. PRIVACY VALIDATION
            # ==============================

            calls_before = mocked_embedding.call_count

            blocked = search_service.search(

                db,

                user_id,

                QUERIES[0][0],
            )

            assert blocked["status"] == "failed"

            assert (
                mocked_embedding.call_count
                == calls_before
            )

            print("\nPrivacy validation passed.")


            # ==============================
            # 10. OWNERSHIP FILTER
            # ==============================

            isolated = search_service.search(

                db,

                user_id + 1000000,

                QUERIES[0][0],

                min_similarity=0.0,

                allow_external_processing=True,
            )

            assert isolated["status"] == "no_results"

            assert isolated["count"] == 0

            print("Ownership filter passed.")


            # ==============================
            # 11. SOURCE FILTER
            # ==============================

            filtered = search_service.search(

                db,

                user_id,

                QUERIES[0][0],

                source="calendar",

                min_similarity=0.0,

                allow_external_processing=True,
            )

            assert filtered["status"] == "success"

            assert all(

                item["source"] == "calendar"

                for item in filtered["results"]
            )

            print("Source filter passed.")


            # ==============================
            # 12. STALE MEMORY FILTER
            # ==============================

            changed_note = db.get(

                Information,

                created_note_ids[0],
            )

            changed_note.content = (
                "The resume deadline has been changed."
            )

            changed_note.content_hash = make_hash(

                changed_note.title
                + changed_note.content
            )

            db.commit()

            stale_search = search_service.search(

                db,

                user_id,

                QUERIES[0][0],

                top_k=20,

                min_similarity=0.0,

                allow_external_processing=True,
            )

            assert stale_search["status"] == "success"

            assert all(

                item["note_id"] != created_note_ids[0]

                for item in stale_search["results"]
            )

            print("Stale memory exclusion passed.")


        # ==================================
        # 13. RETRIEVAL METRICS
        # ==================================

        print("\n=== RETRIEVAL METRICS ===")

        print(
            "Top-1 accuracy:",
            top1 / len(QUERIES),
        )

        print(
            "Recall@3:",
            recall3 / len(QUERIES),
        )

        print(
            "MRR@3:",
            float(np.mean(reciprocal_ranks)),
        )

        print(
            "Mean database latency (ms):",
            round(
                float(np.mean(database_latencies)),
                3,
            ),
        )

        print(
            "P95 database latency (ms):",
            round(
                float(np.percentile(
                    database_latencies,
                    95,
                )),
                3,
            ),
        )

        print(
            "Document batch latency (ms):",
            document_response["latency_ms"],
        )

        print(
            "Query batch latency (ms):",
            query_response["latency_ms"],
        )


        # ==================================
        # 14. THRESHOLD EXPLORATION
        # ==================================

        print("\n=== THRESHOLD ANALYSIS ===")

        print("Threshold | Positive recall | Negative rejection")

        for threshold in [
            0.50,
            0.55,
            0.60,
            0.65,
            0.70,
            0.75,
            0.80,
        ]:

            positive_recall = sum(

                score >= threshold

                for score in positive_scores

            ) / len(QUERIES)

            negative_rejection = sum(

                score < threshold

                for score in negative_scores

            ) / len(UNRELATED_QUERIES)

            print(

                f"{threshold:.2f}      | "

                f"{positive_recall:.2%}          | "

                f"{negative_rejection:.2%}"
            )

        print(
            "\nSEMANTIC SEARCH EXPERIMENT COMPLETED"
        )


    finally:

        db.rollback()

        if created_note_ids and user_id is not None:

            db.execute(

                delete(Information).where(

                    Information.note_id.in_(
                        created_note_ids
                    ),

                    Information.user_id == user_id,
                )
            )

            db.commit()

            print("Synthetic test documents cleaned up.")

        db.close()

        embedding_service.close()


if __name__ == "__main__":

    main()
