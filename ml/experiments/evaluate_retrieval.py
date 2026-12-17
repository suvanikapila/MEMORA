import argparse
import csv
import hashlib
import json
import math
import time
import uuid

from pathlib import Path
from statistics import mean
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

from backend.app.services.hybrid_service import (
    hybrid_service,
)

from backend.app.services.reranking_service import (
    reranking_service,
)


ROOT = Path(__file__).resolve().parents[2]

DATASET_PATH = (
    ROOT
    / "ml"
    / "datasets"
    / "retrieval_benchmark.json"
)

REPORTS = ROOT / "ml" / "reports"

K_VALUES = [1, 3, 5, 10]

BATCH_SIZE = 10

MODES = [
    "semantic",
    "hybrid",
    "hybrid_reranked",
]


# ==========================================
# FILE UTILITIES
# ==========================================

def load_dataset():

    return json.loads(
        DATASET_PATH.read_text(
            encoding="utf-8"
        )
    )


def make_hash(value):

    return hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()


def save_csv(path, rows):

    if not rows:
        return

    with path.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as file:

        writer = csv.DictWriter(

            file,

            fieldnames=list(rows[0].keys()),
        )

        writer.writeheader()

        writer.writerows(rows)


# ==========================================
# RETRIEVAL METRICS
# ==========================================

def calculate_metrics(
    retrieved,
    relevant,
    k,
):

    relevant = set(relevant)

    ranked = list(
        dict.fromkeys(retrieved)
    )[:k]

    # Unanswerable queries are evaluated
    # separately using empty-result rate.

    if not relevant:

        return {
            "precision": None,
            "recall": None,
            "hit_rate": None,
            "mrr": None,
            "ndcg": None,
        }

    relevance = [

        int(document_id in relevant)

        for document_id in ranked
    ]

    hits = sum(relevance)

    reciprocal_rank = 0.0

    for rank, is_relevant in enumerate(
        relevance,
        start=1,
    ):

        if is_relevant:

            reciprocal_rank = 1.0 / rank

            break

    dcg = sum(

        score / math.log2(rank + 1)

        for rank, score in enumerate(
            relevance,
            start=1,
        )
    )

    ideal_dcg = sum(

        1.0 / math.log2(rank + 1)

        for rank in range(
            1,
            min(len(relevant), k) + 1,
        )
    )

    return {

        "precision": hits / k,

        "recall": hits / len(relevant),

        "hit_rate": float(hits > 0),

        "mrr": reciprocal_rank,

        "ndcg": (
            dcg / ideal_dcg
            if ideal_dcg
            else 0.0
        ),
    }


# ==========================================
# EMBEDDINGS
# ==========================================

def require_embeddings(response):

    if response["status"] != "embedded":

        raise RuntimeError(

            "Embedding generation failed: "

            + str(response.get("error"))
        )

    return response["embeddings"]


def embed_in_batches(texts, query_mode=False):

    vectors = []

    started = time.perf_counter()

    # Store synthetic benchmark embeddings
    # outside the project repository.

    cache_directory = (

        Path.home()

        / ".memora-benchmark-cache"

        / "retrieval"
    )

    cache_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    model = getattr(
        embedding_service,
        "model",
        None,
    )

    if not model:

        raise RuntimeError(
            "Embedding model is not initialized."
        )

    task_type = (

        "RETRIEVAL_QUERY"

        if query_mode

        else "RETRIEVAL_DOCUMENT"
    )


    for offset in range(
        0,
        len(texts),
        BATCH_SIZE,
    ):

        batch = texts[
            offset:offset + BATCH_SIZE
        ]


        # ==================================
        # CACHE FINGERPRINT
        # ==================================

        fingerprint = make_hash(

            json.dumps({

                "model": model,

                "version": embedding_service.VERSION,

                "dimension": search_service.DIMENSION,

                "task_type": task_type,

                "texts": batch,

            }, sort_keys=True)
        )

        cache_path = (

            cache_directory

            / f"{fingerprint}.json"
        )

        batch_vectors = None


        # ==================================
        # LOAD EXISTING CHECKPOINT
        # ==================================

        if cache_path.exists():

            try:

                cached = json.loads(

                    cache_path.read_text(
                        encoding="utf-8"
                    )
                )

                if (

                    isinstance(cached, list)

                    and len(cached) == len(batch)

                    and all(

                        isinstance(vector, list)

                        and len(vector)
                        == search_service.DIMENSION

                        for vector in cached
                    )
                ):

                    batch_vectors = cached

                    print(

                        "[CACHE] Reusing batch:",

                        offset,

                        "-",

                        offset + len(batch),
                    )

            except (
                ValueError,
                TypeError,
                OSError,
            ):

                batch_vectors = None


        # ==================================
        # GENERATE ONLY MISSING EMBEDDINGS
        # ==================================

        if batch_vectors is None:

            # Conservative delay between
            # uncached external requests.

            print(
                "[API] Waiting 30 seconds..."
            )

            time.sleep(30)

            if query_mode:

                response = embedding_service.embed(

                    batch,

                    task_type="RETRIEVAL_QUERY",

                    allow_external_processing=True,
                )

            else:

                response = (
                    embedding_service.embed_documents(

                        batch,

                        allow_external_processing=True,
                    )
                )

            batch_vectors = require_embeddings(
                response
            )

            if len(batch_vectors) != len(batch):

                raise RuntimeError(
                    "Embedding count mismatch"
                )

            for vector in batch_vectors:

                if len(vector) != search_service.DIMENSION:

                    raise RuntimeError(
                        "Embedding dimension mismatch"
                    )


            # ==================================
            # SAVE COMPLETED CHECKPOINT
            # ==================================

            temporary_path = cache_path.with_suffix(
                ".tmp"
            )

            temporary_path.write_text(

                json.dumps(
                    batch_vectors,
                    allow_nan=False,
                ),

                encoding="utf-8",
            )

            temporary_path.replace(cache_path)

            print(
                "[CACHE] Batch checkpoint saved"
            )


        vectors.extend(batch_vectors)

        print(

            "Embedded:",

            len(vectors),

            "/",

            len(texts),
        )


    elapsed_ms = (
        time.perf_counter() - started
    ) * 1000

    return vectors, elapsed_ms


# ==========================================
# ISOLATED USER VALIDATION
# ==========================================

def ensure_empty_account(db, user_id):

    existing = db.execute(

        select(Information.note_id)

        .where(
            Information.user_id == user_id
        )

        .limit(1)

    ).scalar_one_or_none()

    if existing is not None:

        raise RuntimeError(

            "Benchmark account contains existing "
            "memories. Use an empty test account."
        )


def find_benchmark_user(db, email):

    user = db.execute(

        select(User)

        .where(User.email == email)

    ).scalar_one_or_none()

    if user is None:

        raise RuntimeError(
            "Benchmark test user not found."
        )

    user_id = user.user_id

    ensure_empty_account(db, user_id)

    db.rollback()

    return user_id


# ==========================================
# RETRIEVAL DISPATCH
# ==========================================

def retrieve(
    db,
    user_id,
    query,
    mode,
    min_similarity,
):

    common = {

        "db": db,

        "user_id": user_id,

        "query": query,

        "top_k": max(K_VALUES),

        "min_similarity": min_similarity,

        "allow_external_processing": True,
    }

    started = time.perf_counter()

    if mode == "semantic":

        result = search_service.search(
            **common
        )

    else:

        result = hybrid_service.search(

            **common,

            use_reranking=(
                mode == "hybrid_reranked"
            ),
        )

    latency_ms = (
        time.perf_counter() - started
    ) * 1000

    db.rollback()

    if result["status"] == "failed":

        raise RuntimeError(

            f"{mode} retrieval failed: "

            f"{result.get('error')}"
        )

    if (

        mode == "hybrid_reranked"

        and result["results"]

        and not result.get(
            "reranking_applied"
        )
    ):

        raise RuntimeError(

            "Reranking silently fell back to "
            "hybrid search. Benchmark stopped."
        )

    return result, latency_ms


# ==========================================
# MAIN EXPERIMENT
# ==========================================

def run(email, min_similarity):

    dataset = load_dataset()

    documents = dataset["documents"]

    queries = dataset["queries"]

    db = SessionLocal()

    created_note_ids = []

    id_mapping = {}

    user_id = None

    predictions = []

    run_id = uuid.uuid4().hex

    try:

        user_id = find_benchmark_user(

            db,

            email,
        )

        print("Benchmark account verified.")


        # ==================================
        # 1. CHUNK SYNTHETIC DOCUMENTS
        # ==================================

        prepared = []

        for document in documents:

            chunks = chunking_service.chunk_document(

                document["title"],

                document["content"],
            )

            # This controlled benchmark uses
            # exactly one chunk per document.

            if len(chunks) != 1:

                raise RuntimeError(

                    "Expected one chunk per document: "

                    + document["document_id"]
                )

            prepared.append({

                "document": document,

                "chunk": chunks[0],
            })


        # ==================================
        # 2. GENERATE DOCUMENT EMBEDDINGS
        # ==================================

        document_vectors, document_embedding_ms = (

            embed_in_batches([

                item["chunk"].content

                for item in prepared
            ])
        )


        # ==================================
        # 3. GENERATE REAL QUERY EMBEDDINGS
        # ==================================

        query_texts = [

            item["query"]

            for item in queries
        ]

        query_vectors, query_embedding_ms = (

            embed_in_batches(

                query_texts,

                query_mode=True,
            )
        )

        cached_vectors = dict(

            zip(query_texts, query_vectors)
        )


        # ==================================
        # 4. INSERT DOCUMENTS AND VECTORS
        # ==================================

        ensure_empty_account(db, user_id)

        for item, vector in zip(
            prepared,
            document_vectors,
        ):

            document = item["document"]

            chunk = item["chunk"]

            content_hash = make_hash(

                run_id

                + document["document_id"]

                + document["title"]

                + document["content"]
            )

            note = Information(

                user_id=user_id,

                title=document["title"],

                content=document["content"],

                source=document["source"],

                content_hash=content_hash,
            )

            db.add(note)

            db.flush()

            created_note_ids.append(note.note_id)

            id_mapping[note.note_id] = (
                document["document_id"]
            )

            db.add(

                MemoryChunk(

                    note_id=note.note_id,

                    chunk_index=chunk.chunk_index,

                    content=chunk.content,

                    start_char=chunk.start_char,

                    end_char=chunk.end_char,

                    content_hash=chunk.content_hash,

                    source_content_hash=content_hash,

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

        db.commit()

        print(

            "Synthetic documents inserted:",

            len(created_note_ids),
        )


        # ==================================
        # 5. LOAD RERANKING MODEL
        # ==================================

        started = time.perf_counter()

        reranking_service.initialize()

        reranker_loading_ms = (
            time.perf_counter() - started
        ) * 1000

        print("CrossEncoder initialized.")


        # ==================================
        # 6. REUSE IDENTICAL QUERY VECTORS
        # ==================================

        def cached_query_embedding(
            query,
            allow_external_processing=False,
        ):

            if not allow_external_processing:

                raise RuntimeError(
                    "External processing not authorized"
                )

            return {

                "status": "embedded",

                "embeddings": [
                    cached_vectors[query]
                ],

                "latency_ms": 0.0,

                "error": None,
            }


        with patch.object(

            embedding_service,

            "embed_query",

            side_effect=cached_query_embedding,
        ):

            # Warm-up each retrieval mode.

            for mode in MODES:

                retrieve(

                    db,

                    user_id,

                    queries[0]["query"],

                    mode,

                    min_similarity,
                )


            # ==============================
            # 7. EVALUATE ALL CONFIGURATIONS
            # ==============================

            for index, query in enumerate(
                queries,
                start=1,
            ):

                # Rotate mode order to reduce
                # systematic warm-cache effects.

                offset = (index - 1) % len(MODES)

                mode_order = (

                    MODES[offset:]

                    + MODES[:offset]
                )

                for mode in mode_order:

                    result, latency = retrieve(

                        db,

                        user_id,

                        query["query"],

                        mode,

                        min_similarity,
                    )

                    retrieved = []

                    for item in result["results"]:

                        note_id = item["note_id"]

                        if note_id not in id_mapping:

                            raise RuntimeError(

                                "Unexpected document "
                                "outside benchmark corpus"
                            )

                        retrieved.append(

                            id_mapping[note_id]
                        )

                    retrieved = list(
                        dict.fromkeys(retrieved)
                    )

                    for k in K_VALUES:

                        metrics = calculate_metrics(

                            retrieved,

                            query["relevant_document_ids"],

                            k,
                        )

                        predictions.append({

                            "query_id": query["query_id"],

                            "query_type": query["query_type"],

                            "query": query["query"],

                            "mode": mode,

                            "k": k,

                            "relevant": json.dumps(

                                query["relevant_document_ids"]
                            ),

                            "retrieved": json.dumps(

                                retrieved[:k]
                            ),

                            "retrieved_count": len(

                                retrieved[:k]
                            ),

                            "latency_ms": round(

                                latency,

                                3,
                            ),

                            **metrics,
                        })

                print(

                    f"Evaluated query "
                    f"{index}/{len(queries)}"
                )


        # ==================================
        # 8. AGGREGATED METRICS
        # ==================================

        summary = []

        for mode in MODES:

            for k in K_VALUES:

                rows = [

                    row for row in predictions

                    if row["mode"] == mode

                    and row["k"] == k
                ]

                positives = [

                    row for row in rows

                    if row["query_type"]
                    != "unanswerable"
                ]

                negatives = [

                    row for row in rows

                    if row["query_type"]
                    == "unanswerable"
                ]

                summary.append({

                    "mode": mode,

                    "k": k,

                    "precision": mean(

                        row["precision"]

                        for row in positives
                    ),

                    "recall": mean(

                        row["recall"]

                        for row in positives
                    ),

                    "hit_rate": mean(

                        row["hit_rate"]

                        for row in positives
                    ),

                    "mrr": mean(

                        row["mrr"]

                        for row in positives
                    ),

                    "ndcg": mean(

                        row["ndcg"]

                        for row in positives
                    ),

                    "negative_rejection_rate": (

                        sum(

                            row["retrieved_count"] == 0

                            for row in negatives
                        )

                        / len(negatives)
                    ),

                    "mean_retrieval_latency_ms": mean(

                        row["latency_ms"]

                        for row in rows
                    ),
                })


        # ==================================
        # 9. SAVE EXPERIMENT ARTIFACTS
        # ==================================

        REPORTS.mkdir(

            parents=True,

            exist_ok=True,
        )

        suffix = (

            ""

            if min_similarity == 0.65

            else f"_threshold_{min_similarity}"
        )

        save_csv(

            REPORTS / f"retrieval_metrics{suffix}.csv",

            summary,
        )

        save_csv(

            REPORTS / f"retrieval_predictions{suffix}.csv",

            predictions,
        )

        report = {

            "dataset": dataset["name"],

            "dataset_version": dataset["version"],

            "dataset_sha256": make_hash(

                DATASET_PATH.read_text(
                    encoding="utf-8"
                )
            ),

            "document_count": len(documents),

            "query_count": len(queries),

            "embedding_model": embedding_service.model,

            "embedding_version": embedding_service.VERSION,

            "chunking_version": chunking_service.VERSION,

            "reranking_model": reranking_service.MODEL_NAME,

            "rrf_k": hybrid_service.RRF_K,

            "candidate_limit": hybrid_service.CANDIDATE_LIMIT,

            "min_similarity": min_similarity,

            "document_embedding_ms": document_embedding_ms,

            "query_embedding_ms": query_embedding_ms,

            "reranker_loading_ms": reranker_loading_ms,

            "embedding_cached_during_retrieval": True,

            "maximum_retrieval_k": max(K_VALUES),

            "results": summary,
        }

        (
            REPORTS
            / f"retrieval_comparison{suffix}.json"
        ).write_text(

            json.dumps(report, indent=4),

            encoding="utf-8",
        )


        # ==================================
        # 10. PRINT RESULTS
        # ==================================

        print("\nMEMORA RETRIEVAL RESULTS")

        print("=" * 90)

        print(

            f"{'MODE':<20}"

            f"{'K':<5}"

            f"{'P@K':<10}"

            f"{'R@K':<10}"

            f"{'MRR':<10}"

            f"{'NDCG':<10}"

            f"{'LATENCY':<12}"
        )

        for row in summary:

            print(

                f"{row['mode']:<20}"

                f"{row['k']:<5}"

                f"{row['precision']:<10.3f}"

                f"{row['recall']:<10.3f}"

                f"{row['mrr']:<10.3f}"

                f"{row['ndcg']:<10.3f}"

                f"{row['mean_retrieval_latency_ms']:<12.2f}"
            )

        print("\nReports saved:", REPORTS)


    finally:

        try:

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

                print(

                    "[CLEANUP] Benchmark documents removed"
                )

        finally:

            db.close()

            embedding_service.close()


# ==========================================
# COMMAND LINE
# ==========================================

def main():

    parser = argparse.ArgumentParser(

        description="MEMORA Retrieval Benchmark"
    )

    parser.add_argument(

        "--user-email",

        required=True,
    )

    parser.add_argument(

        "--allow-external-processing",

        action="store_true",
    )

    parser.add_argument(

        "--min-similarity",

        type=float,

        default=0.65,
    )

    args = parser.parse_args()

    if not args.allow_external_processing:

        parser.error(

            "The benchmark sends synthetic text "
            "to Gemini for embedding. Explicitly "
            "provide --allow-external-processing."
        )

    if not 0 <= args.min_similarity <= 1:

        parser.error(

            "Similarity threshold must be between 0 and 1."
        )

    run(

        email=args.user_email,

        min_similarity=args.min_similarity,
    )


if __name__ == "__main__":

    main()