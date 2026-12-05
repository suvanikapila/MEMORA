from pathlib import Path

import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import (
    CountVectorizer,
    TfidfVectorizer
)

ML_DIR = Path(__file__).resolve().parents[1]

DATASET_PATH = (
    ML_DIR / "datasets" / "information_dataset.csv"
)

# 1. Load dataset
df = pd.read_csv(DATASET_PATH)

# 2. Prepare input and target
X = (
    df["title"].fillna("")
    + " "
    + df["content"].fillna("")
)

y = df["category"]

# 3. Split before vectorization
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("\n===== DATA SPLITTING =====")

print("Total samples:", len(X))
print("Training samples:", len(X_train))
print("Testing samples:", len(X_test))

print("\nTraining category distribution:")
print(y_train.value_counts())

print("\nTesting category distribution:")
print(y_test.value_counts())

# 4. Bag of Words
bow_vectorizer = CountVectorizer(
    lowercase=True,
    ngram_range=(1, 2)
)

X_train_bow = bow_vectorizer.fit_transform(X_train)
X_test_bow = bow_vectorizer.transform(X_test)

print("\n===== BAG OF WORDS =====")

print("Training matrix:", X_train_bow.shape)
print("Testing matrix:", X_test_bow.shape)

bow_features = bow_vectorizer.get_feature_names_out()

print("Vocabulary size:", len(bow_features))
print("Sample features:", bow_features[:20])

# 5. TF-IDF
tfidf_vectorizer = TfidfVectorizer(
    lowercase=True,
    ngram_range=(1, 2),
    smooth_idf=True,
    norm="l2"
)

X_train_tfidf = tfidf_vectorizer.fit_transform(X_train)
X_test_tfidf = tfidf_vectorizer.transform(X_test)

print("\n===== TF-IDF =====")

print("Training matrix:", X_train_tfidf.shape)
print("Testing matrix:", X_test_tfidf.shape)

tfidf_features = (
    tfidf_vectorizer.get_feature_names_out()
)

print("Vocabulary size:", len(tfidf_features))

# 6. Analyze matrix sparsity
def calculate_sparsity(matrix):

    total_elements = (
        matrix.shape[0] * matrix.shape[1]
    )

    nonzero_elements = matrix.nnz

    sparsity = (
        1 - nonzero_elements / total_elements
    ) * 100

    return sparsity


print("\n===== SPARSITY =====")

print(
    "BoW sparsity:",
    round(calculate_sparsity(X_train_bow), 2),
    "%"
)

print(
    "TF-IDF sparsity:",
    round(calculate_sparsity(X_train_tfidf), 2),
    "%"
)

# 7. Inspect one training document
sample_text = X_train.iloc[0]
sample_label = y_train.iloc[0]

print("\n===== SAMPLE DOCUMENT =====")

print("Text:", sample_text)
print("Category:", sample_label)

sample_bow = X_train_bow[0].tocoo()
sample_tfidf = X_train_tfidf[0].tocoo()

print("\nBag of Words features:")

for index, value in zip(
    sample_bow.col,
    sample_bow.data
):
    print(
        bow_features[index],
        ":",
        value
    )

print("\nTop TF-IDF features:")

top_features = sorted(
    zip(
        sample_tfidf.col,
        sample_tfidf.data
    ),
    key=lambda item: item[1],
    reverse=True
)[:10]

for index, value in top_features:
    print(
        tfidf_features[index],
        ":",
        round(float(value), 4)
    )

# 8. Test unseen vocabulary
new_text = [
    "Microsoft technical interview tomorrow",
    "xyzunknownword"
]

new_vectors = tfidf_vectorizer.transform(new_text)

print("\n===== UNSEEN TEXT =====")

for index, text in enumerate(new_text):

    print("Text:", text)

    print(
        "Recognized features:",
        new_vectors[index].nnz
    )

# 9. Check L2 normalization
sample_norm = np.sqrt(
    X_train_tfidf[0].multiply(
        X_train_tfidf[0]
    ).sum()
)

print("\n===== VECTOR NORMALIZATION =====")
print("Sample L2 norm:", round(float(sample_norm), 4))

print("\nVectorization completed successfully!")