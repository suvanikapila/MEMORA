
import time
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.datasets import load_iris
from sklearn.preprocessing import StandardScaler, Normalizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import PCA, TruncatedSVD
from sklearn.cluster import (
    KMeans,
    AgglomerativeClustering,
    DBSCAN
)
from sklearn.metrics import (
    silhouette_score,
    davies_bouldin_score,
    calinski_harabasz_score,
    adjusted_rand_score,
    normalized_mutual_info_score
)

RANDOM_STATE = 42

ML_DIR = Path(__file__).resolve().parents[1]

DATASET_PATH = (
    ML_DIR / "datasets" / "information_dataset_v2.csv"
)

REPORT_DIR = ML_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

start_time = time.perf_counter()

# ==================================================
# 1. PCA EXPERIMENT ON NUMERICAL DATA
# ==================================================

print("\n===== PCA EXPERIMENT =====")

iris = load_iris()

X_numeric = iris.data
y_numeric = iris.target

scaler = StandardScaler()

X_scaled = scaler.fit_transform(X_numeric)

pca = PCA(n_components=2)

X_pca = pca.fit_transform(X_scaled)

print("Original shape:", X_numeric.shape)
print("Reduced shape:", X_pca.shape)

print(
    "Explained variance ratio:",
    pca.explained_variance_ratio_.round(4)
)

print(
    "Total variance retained:",
    round(pca.explained_variance_ratio_.sum(), 4)
)

plt.figure(figsize=(9, 6))

for label, name in enumerate(iris.target_names):

    mask = y_numeric == label

    plt.scatter(
        X_pca[mask, 0],
        X_pca[mask, 1],
        label=name,
        alpha=0.75
    )

plt.xlabel("Principal Component 1")
plt.ylabel("Principal Component 2")
plt.title("PCA - Iris Dataset")
plt.legend()
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "pca_visualization.png",
    dpi=150
)

plt.close()

# ==================================================
# 2. LOAD MEMORA DEVELOPMENT DATASET
# ==================================================

print("\n===== MEMORA DATASET =====")

df = pd.read_csv(DATASET_PATH)

# Use one representative per scenario group to reduce
# the influence of repeated template variations.

df = df.drop_duplicates(
    subset=["group_id"]
).reset_index(drop=True)

X = (
    df["title"].fillna("")
    + " "
    + df["content"].fillna("")
)

y = df["category"].to_numpy()

print("Representative documents:", len(df))
print("Known categories:", df["category"].nunique())

# ==================================================
# 3. TF-IDF VECTORIZATION
# ==================================================

vectorizer = TfidfVectorizer(
    ngram_range=(1, 1),
    min_df=1
)

X_tfidf = vectorizer.fit_transform(X)

print("\n===== TF-IDF REPRESENTATION =====")

print("TF-IDF shape:", X_tfidf.shape)
print("Vocabulary size:", len(vectorizer.vocabulary_))

total_elements = (
    X_tfidf.shape[0] * X_tfidf.shape[1]
)

sparsity = 1 - (
    X_tfidf.nnz / total_elements
)

print("Sparsity:", round(sparsity * 100, 2), "%")

# ==================================================
# 4. TRUNCATED SVD
# ==================================================

print("\n===== TRUNCATED SVD =====")

component_options = [2, 5, 10, 20, 30, 50]

svd_results = []

max_components = min(
    X_tfidf.shape[0] - 1,
    X_tfidf.shape[1] - 1
)

for n_components in component_options:

    if n_components > max_components:
        continue

    svd = TruncatedSVD(
        n_components=n_components,
        random_state=RANDOM_STATE
    )

    X_reduced = svd.fit_transform(X_tfidf)

    retained_variance = (
        svd.explained_variance_ratio_.sum()
    )

    reduction = (
        1 - n_components / X_tfidf.shape[1]
    )

    svd_results.append({
        "components": n_components,
        "explained_variance": retained_variance,
        "feature_reduction_percent": reduction * 100
    })

svd_df = pd.DataFrame(svd_results)

print(svd_df.round(4).to_string(index=False))

svd_df.to_csv(
    REPORT_DIR / "svd_comparison.csv",
    index=False
)

plt.figure(figsize=(9, 6))

plt.plot(
    svd_df["components"],
    svd_df["explained_variance"] * 100,
    marker="o"
)

plt.xlabel("Number of Components")
plt.ylabel("Explained Variance (%)")
plt.title("Truncated SVD - Variance Retention")
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "svd_explained_variance.png",
    dpi=150
)

plt.close()

# Use 30 components for exploratory clustering.
# This is an experimental choice, not an optimized value.

n_components = min(30, max_components)

svd = TruncatedSVD(
    n_components=n_components,
    random_state=RANDOM_STATE
)

X_svd = svd.fit_transform(X_tfidf)

# Normalize reduced document vectors.

normalizer = Normalizer()

X_cluster = normalizer.fit_transform(X_svd)

print("\nSelected SVD components:", n_components)
print("Reduced shape:", X_cluster.shape)

# ==================================================
# 5. K-MEANS: SELECT NUMBER OF CLUSTERS
# ==================================================

print("\n===== K-MEANS EXPERIMENT =====")

kmeans_results = []

for k in range(2, 11):

    model = KMeans(
        n_clusters=k,
        n_init=10,
        random_state=RANDOM_STATE
    )

    labels = model.fit_predict(X_cluster)

    silhouette = silhouette_score(
        X_cluster,
        labels
    )

    kmeans_results.append({
        "k": k,
        "inertia": model.inertia_,
        "silhouette": silhouette
    })

kmeans_df = pd.DataFrame(kmeans_results)

print(
    kmeans_df.round(4).to_string(index=False)
)

kmeans_df.to_csv(
    REPORT_DIR / "kmeans_cluster_selection.csv",
    index=False
)

best_k = int(
    kmeans_df.loc[
        kmeans_df["silhouette"].idxmax(),
        "k"
    ]
)

print("\nBest K by Silhouette Score:", best_k)

# Elbow plot

plt.figure(figsize=(9, 6))

plt.plot(
    kmeans_df["k"],
    kmeans_df["inertia"],
    marker="o"
)

plt.xlabel("Number of Clusters")
plt.ylabel("WCSS / Inertia")
plt.title("K-Means - Elbow Method")
plt.xticks(range(2, 11))
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "kmeans_elbow.png",
    dpi=150
)

plt.close()

# Silhouette plot

plt.figure(figsize=(9, 6))

plt.plot(
    kmeans_df["k"],
    kmeans_df["silhouette"],
    marker="o"
)

plt.axvline(
    best_k,
    linestyle="--",
    label=f"Best K = {best_k}"
)

plt.xlabel("Number of Clusters")
plt.ylabel("Silhouette Score")
plt.title("K-Means - Silhouette Analysis")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "kmeans_silhouette.png",
    dpi=150
)

plt.close()

# ==================================================
# 6. COMPARE CLUSTERING ALGORITHMS
# ==================================================

print("\n===== CLUSTERING MODEL COMPARISON =====")

models = {
    "K-Means": KMeans(
        n_clusters=best_k,
        n_init=10,
        random_state=RANDOM_STATE
    ),

    "K-Means (6 clusters)": KMeans(
        n_clusters=6,
        n_init=10,
        random_state=RANDOM_STATE
    ),

    "Hierarchical": AgglomerativeClustering(
        n_clusters=best_k,
        linkage="ward"
    ),

    "DBSCAN": DBSCAN(
        eps=0.5,
        min_samples=3,
        metric="cosine"
    )
}

comparison_results = []
cluster_assignments = {}

for name, model in models.items():

    labels = model.fit_predict(X_cluster)

    cluster_assignments[name] = labels

    # DBSCAN uses -1 for noise.

    valid_mask = labels != -1

    valid_labels = labels[valid_mask]
    valid_data = X_cluster[valid_mask]

    n_clusters = len(np.unique(valid_labels))

    noise_count = int(np.sum(labels == -1))

    silhouette = np.nan
    davies_bouldin = np.nan
    calinski_harabasz = np.nan

    # Internal metrics require at least two clusters
    # and fewer clusters than valid samples.

    if 2 <= n_clusters < len(valid_data):

        silhouette = silhouette_score(
            valid_data,
            valid_labels
        )

        davies_bouldin = davies_bouldin_score(
            valid_data,
            valid_labels
        )

        calinski_harabasz = calinski_harabasz_score(
            valid_data,
            valid_labels
        )

    # External metrics compare discovered clusters
    # against the known category labels.
    # Noise is included as an additional label.

    ari = adjusted_rand_score(y, labels)

    nmi = normalized_mutual_info_score(y, labels)

    comparison_results.append({
        "algorithm": name,
        "clusters": n_clusters,
        "noise_points": noise_count,
        "coverage": valid_mask.mean(),
        "silhouette": silhouette,
        "davies_bouldin": davies_bouldin,
        "calinski_harabasz": calinski_harabasz,
        "ari": ari,
        "nmi": nmi
    })

comparison_df = pd.DataFrame(comparison_results)

print(
    comparison_df.round(4).to_string(index=False)
)

comparison_df.to_csv(
    REPORT_DIR / "clustering_comparison.csv",
    index=False
)

# ==================================================
# 7. VISUALIZE DOCUMENT CLUSTERS
# ==================================================

# PCA projects the reduced document vectors into
# two dimensions for visualization only.

visualization_pca = PCA(n_components=2)

X_visual = visualization_pca.fit_transform(
    X_cluster
)

for name, labels in cluster_assignments.items():

    plt.figure(figsize=(9, 6))

    for cluster_id in np.unique(labels):

        mask = labels == cluster_id

        label_name = (
            "Noise"
            if cluster_id == -1
            else f"Cluster {cluster_id}"
        )

        plt.scatter(
            X_visual[mask, 0],
            X_visual[mask, 1],
            label=label_name,
            alpha=0.7
        )

    plt.xlabel("Visualization Component 1")
    plt.ylabel("Visualization Component 2")
    plt.title(f"MEMORA - {name}")
    plt.legend(fontsize=8)
    plt.tight_layout()

    safe_name = (
        name.lower()
        .replace(" ", "_")
        .replace("(", "")
        .replace(")", "")
    )

    plt.savefig(
        REPORT_DIR / f"{safe_name}_clusters.png",
        dpi=150
    )

    plt.close()

# ==================================================
# 8. UNDERSTAND DISCOVERED CLUSTERS
# ==================================================

print("\n===== CLUSTER INTERPRETATION =====")

kmeans_labels = cluster_assignments["K-Means"]

df["cluster_id"] = kmeans_labels

cluster_category_table = pd.crosstab(
    df["cluster_id"],
    df["category"]
)

print("\nCluster vs actual category:")
print(cluster_category_table)

cluster_category_table.to_csv(
    REPORT_DIR / "cluster_category_distribution.csv"
)

# Calculate the mean original TF-IDF representation
# of each discovered cluster.

feature_names = np.array(
    vectorizer.get_feature_names_out()
)

for cluster_id in sorted(df["cluster_id"].unique()):

    mask = kmeans_labels == cluster_id

    mean_vector = np.asarray(
        X_tfidf[mask].mean(axis=0)
    ).ravel()

    top_indices = mean_vector.argsort()[-8:][::-1]

    top_words = [
        feature_names[i]
        for i in top_indices
        if mean_vector[i] > 0
    ]

    print(f"\nCluster {cluster_id}")

    print("Documents:", int(mask.sum()))

    print("Top terms:", ", ".join(top_words))

    print("Example documents:")

    examples = df.loc[
        mask,
        ["content", "category"]
    ].head(3)

    for _, row in examples.iterrows():

        print(
            f"- [{row['category']}] "
            f"{row['content']}"
        )

df.to_csv(
    REPORT_DIR / "document_cluster_assignments.csv",
    index=False
)

# ==================================================
# 9. COMPLETION
# ==================================================

elapsed_time = time.perf_counter() - start_time

print("\n===== EXPERIMENT COMPLETED =====")

print(
    "Total runtime:",
    round(elapsed_time, 2),
    "seconds"
)

print("Reports saved in:", REPORT_DIR)

print(
    "Only development data was used. "
    "The benchmark remains excluded."
)
