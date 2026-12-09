
import numpy as np

from backend.app.services.embedding_service import (
    embedding_service
)


DOCUMENTS = [

    "Submit your updated resume by December 12.",

    "Your technical interview is scheduled "
    "for December 15 at 11 AM.",

    "Pay your electricity bill of INR 2500 "
    "before December 20.",

    "The project meeting is scheduled "
    "for tomorrow at 3 PM.",

    "Your semester examinations begin "
    "next Monday.",

    "Your job application has been shortlisted "
    "for the next recruitment round.",

    "Complete the academic assignment "
    "before Friday.",

    "Your bank transaction was completed "
    "successfully.",

    "The office will remain closed on Friday.",

    "Attend the birthday celebration "
    "on Saturday evening."
]


TEST_CASES = [

    ("When should I send my CV?", 0),

    ("What time is my job interview?", 1),

    ("When do I need to clear my power bill?", 2),

    ("When is the team discussion?", 3),

    ("When do my college exams start?", 4),

    ("Did I qualify for the recruitment round?", 5),

    ("What is my coursework deadline?", 6),

    ("Was my payment transaction successful?", 7),

    ("Is the workplace open on Friday?", 8),

    ("When is the birthday party?", 9)
]


def require_success(result):

    if result["status"] != "embedded":

        raise RuntimeError(

            f"{result['error']} | "

            f"Code: {result['error_code']} | "

            f"Attempts: {result['attempts']}"
        )


def main():

    # ======================================
    # 1. SERVICE STATUS
    # ======================================

    print("=== EMBEDDING SERVICE ===")

    print(embedding_service.get_status())


    # ======================================
    # 2. PRIVACY VALIDATION
    # ======================================

    blocked = embedding_service.embed_documents(
        DOCUMENTS
    )

    assert blocked["status"] == "failed"

    assert blocked["attempts"] == 0

    assert blocked["error"] == (
        "External processing not authorized."
    )

    print("\nPrivacy validation passed.")


    # ======================================
    # 3. EMPTY INPUT VALIDATION
    # ======================================

    invalid = embedding_service.embed_documents(

        ["   "],

        allow_external_processing=True
    )

    assert invalid["status"] == "failed"

    assert invalid["attempts"] == 0

    print("Empty input validation passed.")


    # ======================================
    # 4. DOCUMENT EMBEDDINGS
    # ======================================

    document_result = (
        embedding_service.embed_documents(

            DOCUMENTS,

            allow_external_processing=True
        )
    )

    require_success(document_result)

    document_vectors = np.array(

        document_result["embeddings"],

        dtype=np.float32
    )

    print("\n=== DOCUMENT EMBEDDINGS ===")

    print("Status:", document_result["status"])

    print("Shape:", document_vectors.shape)

    print(
        "Latency:",
        document_result["latency_ms"],
        "ms"
    )

    print(
        "First 10 values:",
        document_vectors[0][:10]
    )

    print(
        "Vector norms:",
        np.linalg.norm(
            document_vectors,
            axis=1
        )
    )

    assert document_vectors.shape == (

        len(DOCUMENTS),

        embedding_service.dimension
    )

    assert np.allclose(

        np.linalg.norm(
            document_vectors,
            axis=1
        ),

        1.0,

        atol=1e-5
    )


    # ======================================
    # 5. BATCH QUERY EMBEDDINGS
    # ======================================

    queries = [

        query

        for query, _ in TEST_CASES
    ]

    query_result = embedding_service.embed(

        texts=queries,

        task_type="RETRIEVAL_QUERY",

        allow_external_processing=True
    )

    require_success(query_result)

    query_vectors = np.array(

        query_result["embeddings"],

        dtype=np.float32
    )

    print("\n=== QUERY EMBEDDINGS ===")

    print("Shape:", query_vectors.shape)

    print(
        "Batch latency:",
        query_result["latency_ms"],
        "ms"
    )


    # ======================================
    # 6. SIMILARITY MATRIX
    # ======================================

    similarity_matrix = (

        query_vectors @ document_vectors.T
    )

    print(
        "\nSimilarity matrix shape:",
        similarity_matrix.shape
    )

    assert similarity_matrix.shape == (

        len(TEST_CASES),

        len(DOCUMENTS)
    )


    # ======================================
    # 7. RETRIEVAL EVALUATION
    # ======================================

    top1_correct = 0

    top3_correct = 0

    reciprocal_ranks = []


    for index, (query, expected_id) in enumerate(
        TEST_CASES
    ):

        scores = similarity_matrix[index]

        ranked = np.argsort(-scores)[:3]

        print("\n" + "=" * 50)

        print("Query:", query)

        print("Expected document:", expected_id)

        if ranked[0] == expected_id:

            top1_correct += 1

        if expected_id in ranked:

            top3_correct += 1

            rank = (

                ranked.tolist().index(expected_id)

                + 1
            )

            reciprocal_ranks.append(1 / rank)

        else:

            reciprocal_ranks.append(0)


        for rank, document_id in enumerate(
            ranked,
            start=1
        ):

            print(

                f"\nRank {rank} | "

                f"Score: {scores[document_id]:.4f}"
            )

            print(DOCUMENTS[document_id])


    # ======================================
    # 8. METRICS
    # ======================================

    total = len(TEST_CASES)

    print("\n=== GEMINI RETRIEVAL METRICS ===")

    print(
        "Top-1 accuracy:",
        round(top1_correct / total, 4)
    )

    print(
        "Recall@3:",
        round(top3_correct / total, 4)
    )

    print(
        "MRR@3:",
        round(np.mean(reciprocal_ranks), 4)
    )

    print(
        "Document batch latency:",
        document_result["latency_ms"],
        "ms"
    )

    print(
        "Query batch latency:",
        query_result["latency_ms"],
        "ms"
    )


    # ======================================
    # 9. UNRELATED QUERY
    # ======================================

    unrelated = embedding_service.embed_query(

        "How do penguins survive in Antarctica?",

        allow_external_processing=True
    )

    require_success(unrelated)

    unrelated_vector = np.array(

        unrelated["embeddings"][0],

        dtype=np.float32
    )

    scores = document_vectors @ unrelated_vector

    ranked = np.argsort(-scores)[:3]

    print("\n=== UNRELATED QUERY ===")

    for document_id in ranked:

        print(

            round(float(scores[document_id]), 4),

            DOCUMENTS[document_id]
        )

    print(
        "\nGEMINI EMBEDDING EXPERIMENT COMPLETED"
    )


if __name__ == "__main__":

    try:

        main()

    finally:

        embedding_service.close()
