import argparse
import hashlib
import inspect
import json
import re
import uuid

from datetime import datetime
from pathlib import Path
from statistics import mean
from unittest.mock import patch
from zoneinfo import ZoneInfo

from sqlalchemy import delete

from backend.app.database import SessionLocal

from backend.app.models.information import Information
from backend.app.models.memory_chunk import MemoryChunk

from backend.app.services.chunking_service import (
    chunking_service,
)

from backend.app.services.embedding_service import (
    embedding_service,
)

from backend.app.services.rag_service import (
    rag_service,
)

from backend.app.services.reranking_service import (
    reranking_service,
)

# Reuse the existing retrieval benchmark framework.

from ml.experiments.evaluate_retrieval import (
    load_dataset,
    embed_in_batches,
    find_benchmark_user,
    ensure_empty_account,
    make_hash,
    save_csv,
)


ROOT = Path(__file__).resolve().parents[2]

REPORTS = ROOT / "ml" / "reports"

REPORTS.mkdir(
    parents=True,
    exist_ok=True,
)

TOP_K = 3

MIN_SIMILARITY = 0.65


CONFIGURATIONS = {

    "rag_semantic": {
        "retrieval_mode": "semantic",
        "use_reranking": False,
    },

    "rag_hybrid": {
        "retrieval_mode": "hybrid",
        "use_reranking": False,
    },

    "rag_reranked": {
        "retrieval_mode": "hybrid",
        "use_reranking": True,
    },
}


# ==========================================
# FIXED EVALUATION SUBSET
# ==========================================

def select_queries(queries):

    selected_groups = {
        "01",
        "05",
        "09",
        "13",
        "17",
    }

    return [

        query

        for query in queries

        if (

            query["query_type"] == "unanswerable"

            or query["query_id"][1:3]
            in selected_groups
        )
    ]


# ==========================================
# FACT EXTRACTION
# ==========================================

def extract_dates(text):

    dates = set()

    patterns = [

        (
            r"\b(?:January|Jan\.?)\s+"
            r"(\d{1,2})(?:st|nd|rd|th)?"
            r",?\s+2027\b"
        ),

        (
            r"\b(\d{1,2})(?:st|nd|rd|th)?"
            r"\s+(?:January|Jan\.?)"
            r",?\s+2027\b"
        ),

        (
            r"\b2027-01-(\d{2})\b"
        ),
    ]

    for pattern in patterns:

        for value in re.findall(

            pattern,

            text,

            flags=re.IGNORECASE,
        ):

            day = int(value)

            if 1 <= day <= 31:

                dates.add(
                    f"2027-01-{day:02d}"
                )

    return dates


def extract_emails(text):

    return set(

        value.lower()

        for value in re.findall(

            r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",

            text,
        )
    )


# ==========================================
# EXPECTED ANSWER FACTS
# ==========================================

def expected_facts(
    query,
    document_lookup,
):

    relevant_text = "\n".join(

        document_lookup[document_id]["content"]

        for document_id in query[
            "relevant_document_ids"
        ]
    )

    return {

        "dates": extract_dates(
            relevant_text
        ),

        "emails": extract_emails(
            relevant_text
        ),
    }


# ==========================================
# EVALUATE A GENERATED RESPONSE
# ==========================================

def evaluate_response(

    query,

    mode,

    result,

    id_mapping,

    document_lookup,
):

    status = result["status"]

    answer = result.get(
        "answer",
        "",
    )

    relevant = set(

        query["relevant_document_ids"]
    )

    expected_answerable = bool(relevant)

    cited_sources = []

    for source in result.get(
        "sources",
        [],
    ):

        note_id = source["note_id"]

        if note_id not in id_mapping:

            raise RuntimeError(

                "Unexpected citation outside "
                "the benchmark corpus."
            )

        cited_sources.append({

            "source_id": source["source_id"],

            "document_id": id_mapping[note_id],

            "title": source["title"],

            "content": source["content"],
        })

    cited_documents = {

        source["document_id"]

        for source in cited_sources
    }

    # Verify citation identifiers.

    answer_ids = {

        int(value)

        for value in re.findall(

            r"\[(\d+)\]",

            answer,
        )
    }

    returned_ids = {

        source["source_id"]

        for source in cited_sources
    }

    citation_ids_valid = (

        bool(answer_ids)

        and answer_ids == returned_ids

    ) if status == "answered" else None


    # Expected facts from annotated evidence.

    expected = expected_facts(

        query,

        document_lookup,
    )

    actual_dates = extract_dates(answer)

    actual_emails = extract_emails(answer)

    required_facts_present = None

    strict_fact_match = None

    unexpected_facts = []

    if expected_answerable and status == "answered":

        required_facts_present = (

            expected["dates"].issubset(
                actual_dates
            )

            and expected["emails"].issubset(
                actual_emails
            )
        )

        unexpected_facts = sorted(

            (
                actual_dates
                - expected["dates"]
            )

            |

            (
                actual_emails
                - expected["emails"]
            )
        )

        strict_fact_match = (

            required_facts_present

            and not unexpected_facts
        )


    # Citation relevance, not semantic entailment.

    citation_precision = None

    if cited_documents:

        citation_precision = (

            len(cited_documents & relevant)

            / len(cited_documents)
        )

    evidence_coverage = (

        len(cited_documents & relevant)

        / len(relevant)

    ) if relevant else None


    # Decision evaluation.

    correct_abstention = (

        not expected_answerable

        and status == "insufficient_context"
    )

    unsupported_answer_on_negative = (

        not expected_answerable

        and status == "answered"
    )

    successful_case = (

        (
            status == "answered"

            and strict_fact_match is True
        )

        if expected_answerable

        else correct_abstention
    )


    return {

        "query_id": query["query_id"],

        "query_type": query["query_type"],

        "query": query["query"],

        "mode": mode,

        "status": status,

        "answer": answer,

        "expected_answerable": expected_answerable,

        "expected_dates": json.dumps(

            sorted(expected["dates"])
        ),

        "actual_dates": json.dumps(

            sorted(actual_dates)
        ),

        "expected_emails": json.dumps(

            sorted(expected["emails"])
        ),

        "actual_emails": json.dumps(

            sorted(actual_emails)
        ),

        "required_facts_present": required_facts_present,

        "strict_fact_match": strict_fact_match,

        "unexpected_facts": json.dumps(
            unexpected_facts
        ),

        "citation_ids_valid": citation_ids_valid,

        "citation_relevance_precision": citation_precision,

        "citation_evidence_coverage": evidence_coverage,

        "correct_abstention": correct_abstention,

        "unsupported_answer_on_negative":
            unsupported_answer_on_negative,

        "successful_case": successful_case,

        "cited_documents": json.dumps(

            sorted(cited_documents)
        ),

        "cited_evidence": json.dumps(

            cited_sources,

            ensure_ascii=False,
        ),

        "retrieved_count": result.get(
            "retrieved_count",
            0,
        ),

        "reranking_applied": result.get(
            "reranking_applied",
            False,
        ),

        "retrieval_latency_ms": result.get(
            "retrieval_latency_ms"
        ),

        "generation_latency_ms": result.get(
            "generation_latency_ms"
        ),

        "total_latency_ms": result.get(
            "total_latency_ms"
        ),

        "input_tokens": result.get(
            "input_tokens"
        ),

        "output_tokens": result.get(
            "output_tokens"
        ),

        "error": result.get(
            "error"
        ),
    }


# ==========================================
# CHECKPOINT MANAGEMENT
# ==========================================

def checkpoint_path(dataset):

    directory = (

        Path.home()

        / ".memora-benchmark-cache"

        / "rag"
    )

    directory.mkdir(

        parents=True,

        exist_ok=True,
    )

    fingerprint = hashlib.sha256(

        json.dumps({

            "dataset": dataset,

            "configurations": CONFIGURATIONS,

            "top_k": TOP_K,

            "min_similarity": MIN_SIMILARITY,

            "generation_model": rag_service.model,

            "embedding_model": embedding_service.model,

            "embedding_version": embedding_service.VERSION,

            "rag_service_code": inspect.getsource(
                type(rag_service)
            ),

            "reference_date": datetime.now(

                ZoneInfo("Asia/Kolkata")

            ).date().isoformat(),

        }, sort_keys=True).encode("utf-8")

    ).hexdigest()

    return directory / f"{fingerprint}.json"


def save_checkpoint(path, records):

    temporary = path.with_suffix(".tmp")

    temporary.write_text(

        json.dumps(

            list(records.values()),

            indent=2,

            ensure_ascii=False,
        ),

        encoding="utf-8",
    )

    temporary.replace(path)


# ==========================================
# REPORT AGGREGATION
# ==========================================

def average(values):

    valid = [

        value

        for value in values

        if value is not None
    ]

    return mean(valid) if valid else None


def summarize(records):

    summary = []

    for mode in CONFIGURATIONS:

        rows = [

            row for row in records

            if row["mode"] == mode
        ]

        if not rows:
            continue

        positives = [

            row for row in rows

            if row["expected_answerable"]
        ]

        negatives = [

            row for row in rows

            if not row["expected_answerable"]
        ]

        answered = [

            row for row in rows

            if row["status"] == "answered"
        ]

        generated = [

            row for row in rows

            if row["generation_latency_ms"]
            is not None
        ]

        correct = sum(

            row["successful_case"]

            for row in rows
        )

        summary.append({

            "mode": mode,

            "evaluated": len(rows),

            "answered": len(answered),

            "abstained": sum(

                row["status"]
                == "insufficient_context"

                for row in rows
            ),

            "failed": sum(

                row["status"] == "failed"

                for row in rows
            ),

            "positive_fact_accuracy": (

                sum(

                    row["strict_fact_match"] is True

                    for row in positives
                )

                / len(positives)

                if positives

                else None
            ),

            "negative_abstention_rate": (

                sum(

                    row["correct_abstention"]

                    for row in negatives
                )

                / len(negatives)

                if negatives

                else None
            ),

            "unsupported_negative_answer_rate": (

                sum(

                    row["unsupported_answer_on_negative"]

                    for row in negatives
                )

                / len(negatives)

                if negatives

                else None
            ),

            "overall_case_success": (

                correct / len(rows)
            ),

            "citation_id_validity": average([

                row["citation_ids_valid"]

                for row in answered
            ]),

            "citation_relevance_precision": average([

                row["citation_relevance_precision"]

                for row in answered
            ]),

            "citation_evidence_coverage": average([

                row["citation_evidence_coverage"]

                for row in positives
            ]),

            "mean_total_latency_ms": average([

                row["total_latency_ms"]

                for row in rows
            ]),

            "mean_generation_latency_ms": average([

                row["generation_latency_ms"]

                for row in generated
            ]),

            "mean_input_tokens": average([

                row["input_tokens"]

                for row in generated
            ]),

            "mean_output_tokens": average([

                row["output_tokens"]

                for row in generated
            ]),
        })

    return summary


def write_reports(records):

    summary = summarize(records)

    save_csv(

        REPORTS / "rag_predictions.csv",

        records,
    )

    save_csv(

        REPORTS / "rag_evaluation_metrics.csv",

        summary,
    )

    review_path = (
        REPORTS / "rag_human_review.csv"
    )

    # Preserve previously completed manual reviews.

    existing_reviews = {}

    if review_path.exists():

        import csv

        with review_path.open(
            encoding="utf-8",
            newline="",
        ) as file:

            for row in csv.DictReader(file):

                existing_reviews[

                    (row["query_id"], row["mode"])

                ] = row

    review = []

    for row in records:

        if row["status"] != "answered":
            continue

        previous = existing_reviews.get(

            (row["query_id"], row["mode"]),

            {},
        )

        same_answer = (

            previous.get("answer") == row["answer"]

            and previous.get("cited_evidence")
            == row["cited_evidence"]
        )

        review.append({

            "query_id": row["query_id"],

            "mode": row["mode"],

            "query": row["query"],

            "answer": row["answer"],

            "cited_evidence": row["cited_evidence"],

            "human_grounded": (

                previous.get("human_grounded", "")

                if same_answer

                else ""
            ),

            "human_correct": (

                previous.get("human_correct", "")

                if same_answer

                else ""
            ),

            "human_notes": (

                previous.get("human_notes", "")

                if same_answer

                else ""
            ),
        })

    save_csv(review_path, review)

    report = {

        "model": rag_service.model,

        "top_k": TOP_K,

        "min_similarity": MIN_SIMILARITY,

        "query_embeddings_cached": True,

        "expected_evaluations": 60,

        "completed_successfully": sum(

            row["status"] != "failed"

            for row in records
        ),

        "complete": (

            len(records) == 60

            and all(

                row["status"] != "failed"

                for row in records
            )
        ),

        "results": summary,
    }

    (
        REPORTS / "rag_comparison.json"

    ).write_text(

        json.dumps(report, indent=4),

        encoding="utf-8",
    )

    print("\nRAG EVALUATION RESULTS")
    print("=" * 75)

    print(json.dumps(summary, indent=4))


# ==========================================
# MAIN EXPERIMENT
# ==========================================

def run(email):

    dataset = load_dataset()

    documents = dataset["documents"]

    all_queries = dataset["queries"]

    queries = select_queries(all_queries)

    if len(queries) != 20:

        raise RuntimeError(

            "Expected exactly 20 benchmark queries."
        )

    document_lookup = {

        item["document_id"]: item

        for item in documents
    }

    path = checkpoint_path(dataset)

    completed = {}

    if path.exists():

        for row in json.loads(

            path.read_text(
                encoding="utf-8"
            )
        ):

            completed[

                (row["mode"], row["query_id"])

            ] = row

    db = SessionLocal()

    user_id = None

    created_note_ids = []

    id_mapping = {}

    run_id = uuid.uuid4().hex

    try:

        # ==================================
        # 1. VERIFY BENCHMARK ACCOUNT
        # ==================================

        user_id = find_benchmark_user(

            db,

            email,
        )

        print("Benchmark account verified.")


        # ==================================
        # 2. PREPARE DOCUMENTS
        # ==================================

        chunks = []

        for document in documents:

            result = chunking_service.chunk_document(

                document["title"],

                document["content"],
            )

            if len(result) != 1:

                raise RuntimeError(

                    "Expected one chunk per document."
                )

            chunks.append(result[0])


        # ==================================
        # 3. REUSE CACHED EMBEDDINGS
        # ==================================

        document_vectors, _ = embed_in_batches([

            chunk.content

            for chunk in chunks
        ])

        # Use the original full query order so
        # the existing embedding cache is reused.

        query_texts = [

            item["query"]

            for item in all_queries
        ]

        query_vectors, _ = embed_in_batches(

            query_texts,

            query_mode=True,
        )

        cached_vectors = dict(

            zip(query_texts, query_vectors)
        )


        # ==================================
        # 4. INSERT BENCHMARK CORPUS
        # ==================================

        ensure_empty_account(db, user_id)

        for document, chunk, vector in zip(

            documents,

            chunks,

            document_vectors,
        ):

            content_hash = make_hash(

                run_id

                + document["document_id"]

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

                    embedding_model=embedding_service.model,

                    embedding_version=embedding_service.VERSION,

                    chunking_version=chunking_service.VERSION,
                )
            )

        db.commit()

        print(

            "Synthetic documents inserted:",

            len(created_note_ids),
        )

        reranking_service.initialize()


        # ==================================
        # 5. PATCH QUERY EMBEDDINGS ONLY
        # ==================================

        def cached_embedding(
            query,
            allow_external_processing=False,
        ):

            if not allow_external_processing:

                raise RuntimeError(
                    "Embedding consent is required"
                )

            return {

                "status": "embedded",

                "embeddings": [
                    cached_vectors[query]
                ],

                "latency_ms": 0.0,

                "error": None,
            }


        # ==================================
        # 6. EXECUTE PRODUCTION RAG PIPELINE
        # ==================================

        mode_names = list(CONFIGURATIONS)

        with patch.object(

            embedding_service,

            "embed_query",

            side_effect=cached_embedding,
        ):

            for index, query in enumerate(queries):

                offset = index % len(mode_names)

                order = (

                    mode_names[offset:]

                    + mode_names[:offset]
                )

                for mode in order:

                    key = (
                        mode,
                        query["query_id"],
                    )

                    if (

                        key in completed

                        and completed[key]["status"]
                        != "failed"
                    ):

                        print(

                            "[CACHE]",

                            mode,

                            query["query_id"],
                        )

                        continue

                    result = rag_service.answer(

                        db=db,

                        user_id=user_id,

                        question=query["query"],

                        top_k=TOP_K,

                        min_similarity=MIN_SIMILARITY,

                        allow_external_processing=True,

                        history=[],

                        **CONFIGURATIONS[mode],
                    )

                    db.rollback()

                    if (

                        mode == "rag_reranked"

                        and result["retrieved_count"] > 0

                        and not result["reranking_applied"]
                    ):

                        raise RuntimeError(

                            "Reranking unavailable. "
                            "Benchmark stopped."
                        )

                    row = evaluate_response(

                        query,

                        mode,

                        result,

                        id_mapping,

                        document_lookup,
                    )

                    completed[key] = row

                    save_checkpoint(

                        path,

                        completed,
                    )

                    print(

                        mode,

                        query["query_id"],

                        result["status"],

                        "correct:",

                        row["successful_case"],
                    )

                    if result["status"] == "failed":

                        print(

                            "Generation failed. "
                            "Progress has been saved."
                        )

                        return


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

                    "[CLEANUP] Synthetic corpus removed"
                )

        finally:

            db.close()

            rag_service.close()

            embedding_service.close()

            write_reports(
                list(completed.values())
            )


# ==========================================
# COMMAND LINE
# ==========================================

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(

        "--user-email",

        required=True,
    )

    parser.add_argument(

        "--allow-external-processing",

        action="store_true",
    )

    args = parser.parse_args()

    if not args.allow_external_processing:

        parser.error(

            "Explicit external processing consent "
            "is required for this benchmark."
        )

    run(args.user_email)


if __name__ == "__main__":

    main()