import numpy as np


# ==========================================
# 1. SIMILARITY AND DISTANCE FUNCTIONS
# ==========================================

def dot_product(a, b):

    return float(np.dot(a, b))


def cosine_similarity(a, b):

    denominator = (
        np.linalg.norm(a)
        * np.linalg.norm(b)
    )

    if denominator == 0:

        raise ValueError(
            "Cosine similarity is undefined "
            "for zero vectors."
        )

    return float(
        np.clip(
            np.dot(a, b) / denominator,
            -1.0,
            1.0
        )
    )


def euclidean_distance(a, b):

    return float(
        np.linalg.norm(a - b)
    )


def manhattan_distance(a, b):

    return float(
        np.sum(np.abs(a - b))
    )


def l2_normalize(vector):

    norm = np.linalg.norm(vector)

    if norm == 0:

        raise ValueError(
            "Cannot normalize a zero vector."
        )

    return vector / norm


# ==========================================
# 2. BASIC NUMERICAL EXPERIMENT
# ==========================================

a = np.array([1, 2, 3], dtype=float)

b = np.array([2, 3, 4], dtype=float)


print("=== BASIC VECTOR METRICS ===")

print("Vector A:", a)

print("Vector B:", b)

print("Dot product:", dot_product(a, b))

print(
    "Cosine similarity:",
    round(cosine_similarity(a, b), 4)
)

print(
    "Euclidean distance:",
    round(euclidean_distance(a, b), 4)
)

print(
    "Manhattan distance:",
    manhattan_distance(a, b)
)


# ==========================================
# 3. MAGNITUDE EXPERIMENT
# ==========================================

b_scaled = a * 10

print("\n=== MAGNITUDE EXPERIMENT ===")

print("Original vector:", a)

print("Scaled vector:", b_scaled)

print(
    "Cosine similarity:",
    round(cosine_similarity(a, b_scaled), 4)
)

print(
    "Dot product:",
    dot_product(a, b_scaled)
)

print(
    "Euclidean distance:",
    round(euclidean_distance(a, b_scaled), 4)
)


# ==========================================
# 4. NORMALIZATION
# ==========================================

a_normalized = l2_normalize(a)

b_normalized = l2_normalize(b)

print("\n=== NORMALIZATION ===")

print("Normalized A:", a_normalized)

print("Normalized B:", b_normalized)

print(
    "Norm A:",
    np.linalg.norm(a_normalized)
)

print(
    "Norm B:",
    np.linalg.norm(b_normalized)
)

assert np.isclose(
    np.linalg.norm(a_normalized),
    1.0
)

assert np.isclose(
    np.linalg.norm(b_normalized),
    1.0
)


# ==========================================
# 5. VERIFY MATHEMATICAL RELATIONSHIPS
# ==========================================

cosine = cosine_similarity(a, b)

normalized_dot = dot_product(
    a_normalized,
    b_normalized
)

normalized_euclidean = euclidean_distance(
    a_normalized,
    b_normalized
)

derived_euclidean = np.sqrt(
    max(0.0, 2 - 2 * cosine)
)

assert np.isclose(
    cosine,
    normalized_dot
)

assert np.isclose(
    normalized_euclidean,
    derived_euclidean
)

print("\n=== MATHEMATICAL VERIFICATION ===")

print("Cosine similarity:", cosine)

print("Normalized dot product:", normalized_dot)

print("Normalized L2:", normalized_euclidean)

print("Derived L2:", derived_euclidean)

print("All mathematical identities verified.")


# ==========================================
# 6. RANKING EXPERIMENT
# ==========================================

query = np.array([1, 2], dtype=float)

documents = np.array([

    [1, 2],

    [10, 20],

    [2, 1],

    [-1, -2],

    [0, 3]

], dtype=float)

names = [
    "Document A",
    "Document B",
    "Document C",
    "Document D",
    "Document E"
]


def compare_rankings(query, documents):

    metrics = {

        "Cosine similarity": (
            cosine_similarity, True
        ),

        "Dot product": (
            dot_product, True
        ),

        "Euclidean distance": (
            euclidean_distance, False
        ),

        "Manhattan distance": (
            manhattan_distance, False
        )
    }

    for metric, (function, descending) in (
        metrics.items()
    ):

        scores = [

            (name, function(query, document))

            for name, document in zip(
                names,
                documents
            )
        ]

        scores.sort(
            key=lambda item: item[1],
            reverse=descending
        )

        print(f"\n{metric}:")

        for rank, (name, score) in enumerate(
            scores,
            start=1
        ):

            print(
                f"{rank}. {name}: {score:.4f}"
            )


print("\n=== UNNORMALIZED RANKINGS ===")

compare_rankings(query, documents)


normalized_documents = np.array([

    l2_normalize(document)

    for document in documents
])

normalized_query = l2_normalize(query)

print("\n=== NORMALIZED RANKINGS ===")

compare_rankings(
    normalized_query,
    normalized_documents
)


# ==========================================
# 7. HIGH-DIMENSIONAL EXPERIMENT
# ==========================================

rng = np.random.default_rng(42)

print("\n=== DISTANCE CONCENTRATION ===")

for dimension in [2, 10, 100, 384, 768, 3072]:

    vectors = rng.standard_normal(
        (1000, dimension)
    )

    query = rng.standard_normal(dimension)

    distances = np.linalg.norm(
        vectors - query,
        axis=1
    )

    mean = np.mean(distances)

    std = np.std(distances)

    relative_spread = std / mean

    print(
        f"Dimensions: {dimension:4d} | "
        f"Mean: {mean:8.3f} | "
        f"Std: {std:6.3f} | "
        f"Relative spread: "
        f"{relative_spread:.4f}"
    )


# ==========================================
# 8. ZERO VECTOR VALIDATION
# ==========================================

try:

    cosine_similarity(
        np.zeros(3),
        a
    )

except ValueError as error:

    print("\nZero-vector handling:", error)

else:

    raise AssertionError(
        "Zero-vector validation failed."
    )


print("\nVECTOR SIMILARITY EXPERIMENT COMPLETED")