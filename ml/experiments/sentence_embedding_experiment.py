import time
import numpy as np

from sentence_transformers import SentenceTransformer


# ==========================================
# 1. LOAD PRETRAINED MODEL
# ==========================================

MODEL_NAME = (
    "sentence-transformers/all-MiniLM-L6-v2"
)

start = time.perf_counter()

model = SentenceTransformer(
    MODEL_NAME,
    device="cpu"
)

print("Model:", MODEL_NAME)

print(
    "Loading time:",
    round(time.perf_counter() - start, 3),
    "seconds"
)

print(
    "Embedding dimension:",
    model.get_sentence_embedding_dimension()
)


# ==========================================
# 2. SYNTHETIC MEMORA DOCUMENTS
# ==========================================

documents = [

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


# ==========================================
# 3. GENERATE DOCUMENT EMBEDDINGS
# ==========================================

start = time.perf_counter()

document_embeddings = model.encode(
    documents,
    normalize_embeddings=True,
    convert_to_numpy=True,
    show_progress_bar=False
)

print("\n=== DOCUMENT EMBEDDINGS ===")

print("Documents:", len(documents))

print(
    "Embedding matrix shape:",
    document_embeddings.shape
)

print(
    "Encoding time:",
    round(time.perf_counter() - start, 3),
    "seconds"
)

print(
    "First 10 embedding values:",
    document_embeddings[0][:10]
)


# ==========================================
# 4. VERIFY NORMALIZATION
# ==========================================

norms = np.linalg.norm(
    document_embeddings,
    axis=1
)

print("\nVector norms:", norms)

assert np.allclose(
    norms,
    1.0,
    atol=1e-5
)

assert np.isfinite(
    document_embeddings
).all()


# ==========================================
# 5. SEMANTIC SEARCH FUNCTION
# ==========================================

def semantic_search(query, top_k=3):

    start = time.perf_counter()

    query_embedding = model.encode(
        query,
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    # Dot product equals cosine similarity
    # when both vectors are normalized.

    scores = (
        document_embeddings
        @ query_embedding
    )

    ranked_indices = np.argsort(
        -scores
    )[:top_k]

    latency = (
        time.perf_counter() - start
    ) * 1000

    results = []

    for index in ranked_indices:

        results.append({
            "document_id": int(index),
            "document": documents[index],
            "score": float(scores[index])
        })

    return results, latency


# ==========================================
# 6. RETRIEVAL EVALUATION QUERIES
# ==========================================

test_cases = [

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


top1_correct = 0

top3_correct = 0

reciprocal_ranks = []

latencies = []


for query, expected_id in test_cases:

    results, latency = semantic_search(
        query,
        top_k=3
    )

    latencies.append(latency)

    retrieved_ids = [
        result["document_id"]
        for result in results
    ]

    if retrieved_ids[0] == expected_id:

        top1_correct += 1

    if expected_id in retrieved_ids:

        top3_correct += 1

        rank = (
            retrieved_ids.index(expected_id) + 1
        )

        reciprocal_ranks.append(1 / rank)

    else:

        reciprocal_ranks.append(0)

    print("\n" + "=" * 50)

    print("QUERY:", query)

    print("Expected document:", expected_id)

    for rank, result in enumerate(
        results,
        start=1
    ):

        print(
            f"\nRank {rank} | "
            f"Score: {result['score']:.4f}"
        )

        print(result["document"])

    print(
        "\nLatency:",
        round(latency, 2),
        "ms"
    )


# ==========================================
# 7. EVALUATION METRICS
# ==========================================

total = len(test_cases)

print("\n=== RETRIEVAL EVALUATION ===")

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
    "Average latency:",
    round(np.mean(latencies), 2),
    "ms"
)


# ==========================================
# 8. UNRELATED QUERY EXPERIMENT
# ==========================================

query = "How do penguins survive in Antarctica?"

results, _ = semantic_search(query)

print("\n=== UNRELATED QUERY ===")

print("Query:", query)

for result in results:

    print(
        round(result["score"], 4),
        result["document"]
    )


print("\nSENTENCE EMBEDDING EXPERIMENT COMPLETED")