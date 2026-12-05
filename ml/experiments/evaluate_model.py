from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
    log_loss
)

ML_DIR = Path(__file__).resolve().parents[1]

DATASET_PATH = (
    ML_DIR / "datasets" / "information_dataset.csv"
)

REPORT_DIR = ML_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# 1. Load dataset
df = pd.read_csv(DATASET_PATH)

X = (
    df["title"].fillna("")
    + " "
    + df["content"].fillna("")
)

y = df["category"]

# 2. Reproduce original split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# 3. Reconstruct selected model
model = Pipeline([
    ("vectorizer", TfidfVectorizer(
        ngram_range=(1, 2)
    )),
    ("classifier", LogisticRegression(
        C=1.0,
        solver="lbfgs",
        max_iter=1000
    ))
])

# 4. Train model
model.fit(X_train, y_train)

# 5. Generate predictions
train_predictions = model.predict(X_train)

test_predictions = model.predict(X_test)

test_probabilities = model.predict_proba(X_test)

labels = model.classes_

# 6. Calculate evaluation metrics
metrics = {
    "training_accuracy": accuracy_score(
        y_train, train_predictions
    ),

    "test_accuracy": accuracy_score(
        y_test, test_predictions
    ),

    "macro_precision": precision_score(
        y_test,
        test_predictions,
        average="macro",
        zero_division=0
    ),

    "macro_recall": recall_score(
        y_test,
        test_predictions,
        average="macro",
        zero_division=0
    ),

    "macro_f1": f1_score(
        y_test,
        test_predictions,
        average="macro",
        zero_division=0
    ),

    "weighted_f1": f1_score(
        y_test,
        test_predictions,
        average="weighted",
        zero_division=0
    ),

    "log_loss": log_loss(
        y_test,
        test_probabilities,
        labels=labels
    )
}

print("\n===== FINAL EVALUATION =====")

for name, value in metrics.items():
    print(f"{name}: {value:.4f}")

pd.DataFrame([metrics]).to_csv(
    REPORT_DIR / "evaluation_metrics.csv",
    index=False
)

# 7. Classification report
print("\n===== CLASSIFICATION REPORT =====")

print(classification_report(
    y_test,
    test_predictions,
    labels=labels,
    zero_division=0
))

report = classification_report(
    y_test,
    test_predictions,
    labels=labels,
    output_dict=True,
    zero_division=0
)

pd.DataFrame(report).transpose().to_csv(
    REPORT_DIR / "classification_report.csv"
)

# 8. Confusion matrix
cm = confusion_matrix(
    y_test,
    test_predictions,
    labels=labels
)

print("\n===== CONFUSION MATRIX =====")
print(cm)

plt.figure(figsize=(9, 7))

sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues",
    xticklabels=labels,
    yticklabels=labels
)

plt.xlabel("Predicted Category")
plt.ylabel("Actual Category")
plt.title("MEMORA Classification Confusion Matrix")

plt.tight_layout()

plt.savefig(
    REPORT_DIR / "confusion_matrix.png",
    dpi=150
)

plt.close()

# 9. Error analysis
results = pd.DataFrame({
    "text": X_test.to_numpy(),
    "actual_category": y_test.to_numpy(),
    "predicted_category": test_predictions,
    "max_probability": test_probabilities.max(axis=1)
})

results["correct"] = (
    results["actual_category"]
    == results["predicted_category"]
)

results.to_csv(
    REPORT_DIR / "test_predictions.csv",
    index=False
)

errors = results[~results["correct"]]

print("\n===== ERROR ANALYSIS =====")

print("Total test samples:", len(results))
print("Correct predictions:", results["correct"].sum())
print("Incorrect predictions:", len(errors))

print("\nMisclassified documents:")

print(errors.to_string(index=False))

errors.to_csv(
    REPORT_DIR / "misclassified_samples.csv",
    index=False
)

# 10. Model interpretability
vectorizer = model.named_steps["vectorizer"]

classifier = model.named_steps["classifier"]

features = vectorizer.get_feature_names_out()

print("\n===== IMPORTANT FEATURES =====")

for index, category in enumerate(classifier.classes_):

    weights = classifier.coef_[index]

    top_indices = weights.argsort()[-8:][::-1]

    print("\nCategory:", category)

    for feature_index in top_indices:
        print(
            features[feature_index],
            ":",
            round(float(weights[feature_index]), 4)
        )

print("\nEvaluation completed successfully!")

print("Reports saved in:", REPORT_DIR)