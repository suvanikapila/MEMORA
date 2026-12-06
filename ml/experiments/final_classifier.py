
import json
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.base import clone
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import Normalizer, label_binarize

from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.naive_bayes import MultinomialNB

from sklearn.model_selection import (
    StratifiedGroupKFold,
    cross_validate
)

from sklearn.calibration import CalibratedClassifierCV

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
    roc_auc_score,
    roc_curve,
    average_precision_score,
    log_loss
)


RANDOM_STATE = 42

ML_DIR = Path(__file__).resolve().parents[1]

DATASET_DIR = ML_DIR / "datasets"
ARTIFACT_DIR = ML_DIR / "artifacts"
REPORT_DIR = ML_DIR / "reports"

ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

start_time = time.perf_counter()


# ==================================================
# 1. LOAD DEVELOPMENT DATA
# ==================================================

print("\n===== DEVELOPMENT DATASET =====")

df = pd.read_csv(
    DATASET_DIR / "information_dataset_v2.csv"
)

X = (
    df["title"].fillna("")
    + " "
    + df["content"].fillna("")
).to_numpy()

y = df["category"].to_numpy()
groups = df["group_id"].to_numpy()

classes = np.unique(y)

print("Development samples:", len(X))
print("Unique groups:", len(np.unique(groups)))
print("Categories:", classes.tolist())


# ==================================================
# 2. DEFINE GROUP-AWARE CROSS-VALIDATION
# ==================================================

cv = StratifiedGroupKFold(
    n_splits=4,
    shuffle=True,
    random_state=RANDOM_STATE
)

splits = list(cv.split(X, y, groups))

for train_idx, val_idx in splits:

    assert not set(groups[train_idx]).intersection(
        groups[val_idx]
    ), "Group leakage detected"

    assert set(y[train_idx]) == set(classes)
    assert set(y[val_idx]) == set(classes)

print("Group-aware validation checks passed.")


# ==================================================
# 3. DEFINE CANDIDATE PIPELINES
# ==================================================

def create_vectorizer():

    return TfidfVectorizer(
        ngram_range=(1, 1),
        min_df=1,
        sublinear_tf=True
    )


models = {

    "Logistic Regression": Pipeline([
        ("vectorizer", create_vectorizer()),
        ("classifier", LogisticRegression(
            C=100,
            max_iter=3000,
            random_state=RANDOM_STATE
        ))
    ]),

    "Linear SVM": Pipeline([
        ("vectorizer", create_vectorizer()),
        ("classifier", LinearSVC(
            C=10,
            max_iter=5000,
            random_state=RANDOM_STATE
        ))
    ]),

    "Naive Bayes": Pipeline([
        ("vectorizer", create_vectorizer()),
        ("classifier", MultinomialNB(
            alpha=0.5
        ))
    ]),

    "SVD + Linear SVM": Pipeline([
        ("vectorizer", create_vectorizer()),
        ("reduction", TruncatedSVD(
            n_components=30,
            random_state=RANDOM_STATE
        )),
        ("normalizer", Normalizer()),
        ("classifier", LinearSVC(
            C=10,
            max_iter=5000,
            random_state=RANDOM_STATE
        ))
    ])
}


# ==================================================
# 4. COMPARE MODELS
# ==================================================

print("\n===== MODEL COMPARISON =====")

comparison_results = []

for name, model in models.items():

    print("Evaluating:", name)

    scores = cross_validate(
        model,
        X,
        y,
        cv=splits,
        scoring={
            "accuracy": "accuracy",
            "macro_f1": "f1_macro"
        },
        return_train_score=True,
        n_jobs=1,
        error_score="raise"
    )

    train_f1 = scores[
        "train_macro_f1"
    ].mean()

    validation_f1 = scores[
        "test_macro_f1"
    ].mean()

    comparison_results.append({
        "model": name,
        "train_macro_f1": train_f1,
        "cv_accuracy": scores[
            "test_accuracy"
        ].mean(),
        "cv_macro_f1": validation_f1,
        "std_macro_f1": scores[
            "test_macro_f1"
        ].std(),
        "generalization_gap": (
            train_f1 - validation_f1
        ),
        "mean_fit_time": scores[
            "fit_time"
        ].mean()
    })

comparison_df = pd.DataFrame(
    comparison_results
).sort_values(
    "cv_macro_f1",
    ascending=False
).reset_index(drop=True)

print(
    comparison_df.round(4).to_string(
        index=False
    )
)

comparison_df.to_csv(
    REPORT_DIR / "final_model_comparison.csv",
    index=False
)

best_name = comparison_df.iloc[0]["model"]

best_pipeline = models[best_name]

print("\nSelected model:", best_name)

plt.figure(figsize=(10, 6))

plt.barh(
    comparison_df["model"],
    comparison_df["cv_macro_f1"],
    xerr=comparison_df["std_macro_f1"],
    capsize=4
)

plt.gca().invert_yaxis()
plt.xlabel("Cross-Validation Macro-F1")
plt.title("MEMORA - Final Model Comparison")
plt.xlim(0, 1.05)
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "final_model_comparison.png",
    dpi=150
)

plt.close()


# ==================================================
# 5. PROBABILITY CALIBRATION
# ==================================================

def fit_calibrated_model(
    pipeline,
    X_train,
    y_train,
    train_groups
):

    inner_cv = StratifiedGroupKFold(
        n_splits=3,
        shuffle=True,
        random_state=RANDOM_STATE
    )

    inner_splits = list(
        inner_cv.split(
            X_train,
            y_train,
            train_groups
        )
    )

    for fit_idx, cal_idx in inner_splits:

        assert not set(
            train_groups[fit_idx]
        ).intersection(
            train_groups[cal_idx]
        )

        assert set(y_train[fit_idx]) == set(classes)
        assert set(y_train[cal_idx]) == set(classes)

    calibrated = CalibratedClassifierCV(
        estimator=clone(pipeline),
        method="sigmoid",
        cv=inner_splits,
        ensemble=False,
        n_jobs=1
    )

    calibrated.fit(X_train, y_train)

    return calibrated


# ==================================================
# 6. OUT-OF-FOLD PROBABILITY ESTIMATION
# ==================================================

print("\n===== CALIBRATED OOF PREDICTIONS =====")

oof_probabilities = np.zeros(
    (len(X), len(classes))
)

oof_recognized = np.zeros(
    len(X),
    dtype=int
)

for fold, (train_idx, val_idx) in enumerate(
    splits,
    start=1
):

    print(f"Calibrating outer fold {fold}/4")

    calibrated = fit_calibrated_model(
        best_pipeline,
        X[train_idx],
        y[train_idx],
        groups[train_idx]
    )

    assert np.array_equal(
        calibrated.classes_,
        classes
    )

    oof_probabilities[val_idx] = (
        calibrated.predict_proba(
            X[val_idx]
        )
    )

    # Fit vocabulary only on this fold's training data.

    vocabulary_checker = clone(
        best_pipeline.named_steps["vectorizer"]
    )

    vocabulary_checker.fit(X[train_idx])

    validation_vectors = (
        vocabulary_checker.transform(
            X[val_idx]
        )
    )

    oof_recognized[val_idx] = (
        validation_vectors.getnnz(axis=1)
    )

oof_predictions = classes[
    np.argmax(oof_probabilities, axis=1)
]

oof_confidence = np.max(
    oof_probabilities,
    axis=1
)

sorted_probabilities = np.sort(
    oof_probabilities,
    axis=1
)

oof_margin = (
    sorted_probabilities[:, -1]
    - sorted_probabilities[:, -2]
)

print(
    "Calibrated OOF accuracy:",
    round(
        accuracy_score(y, oof_predictions),
        4
    )
)

print(
    "Calibrated OOF Macro-F1:",
    round(
        f1_score(
            y,
            oof_predictions,
            average="macro"
        ),
        4
    )
)

print(
    "OOF Log Loss:",
    round(
        log_loss(
            y,
            oof_probabilities,
            labels=classes
        ),
        4
    )
)


# ==================================================
# 7. OPTIMIZE ABSTENTION THRESHOLDS
# ==================================================

print("\n===== THRESHOLD OPTIMIZATION =====")

threshold_results = []

for confidence_threshold in np.arange(
    0.30, 0.96, 0.05
):

    for margin_threshold in [
        0.00, 0.05, 0.10, 0.15
    ]:

        accepted = (
            (oof_recognized > 0)
            & (
                oof_confidence
                >= confidence_threshold
            )
            & (
                oof_margin
                >= margin_threshold
            )
        )

        accepted_count = int(
            accepted.sum()
        )

        coverage = accepted.mean()

        if accepted_count > 0:

            selective_accuracy = (
                oof_predictions[accepted]
                == y[accepted]
            ).mean()

        else:

            selective_accuracy = np.nan

        threshold_results.append({
            "confidence_threshold": round(
                float(confidence_threshold), 2
            ),
            "margin_threshold": margin_threshold,
            "coverage": coverage,
            "accepted_count": accepted_count,
            "selective_accuracy": selective_accuracy
        })

threshold_df = pd.DataFrame(
    threshold_results
)

threshold_df.to_csv(
    REPORT_DIR / "threshold_analysis.csv",
    index=False
)

# Design objective:
# Target at least 85% accuracy among accepted
# predictions while maintaining 50% coverage.

TARGET_ACCURACY = 0.85
MIN_COVERAGE = 0.50

eligible = threshold_df[
    (
        threshold_df["selective_accuracy"]
        >= TARGET_ACCURACY
    )
    & (
        threshold_df["coverage"]
        >= MIN_COVERAGE
    )
]

if not eligible.empty:

    selected = eligible.sort_values(
        ["coverage", "selective_accuracy"],
        ascending=False
    ).iloc[0]

    target_met = True

else:

    # If the target is not achievable, maximize
    # selective accuracy subject to minimum coverage.

    fallback = threshold_df[
        threshold_df["coverage"]
        >= MIN_COVERAGE
    ]

    if fallback.empty:

        fallback = threshold_df[
            threshold_df["accepted_count"] > 0
        ]

    if fallback.empty:

        # Conservative fallback: abstain on all inputs.

        selected = pd.Series({
            "confidence_threshold": 1.01,
            "margin_threshold": 0.0,
            "coverage": 0.0,
            "accepted_count": 0,
            "selective_accuracy": np.nan
        })

    else:

        selected = fallback.sort_values(
            ["selective_accuracy", "coverage"],
            ascending=False
        ).iloc[0]

    target_met = False

CONFIDENCE_THRESHOLD = float(
    selected["confidence_threshold"]
)

MARGIN_THRESHOLD = float(
    selected["margin_threshold"]
)

print(
    "Selected confidence threshold:",
    CONFIDENCE_THRESHOLD
)

print(
    "Selected margin threshold:",
    MARGIN_THRESHOLD
)

print(
    "Development coverage:",
    round(float(selected["coverage"]), 4)
)

print(
    "Development selective accuracy:",
    round(
        float(selected["selective_accuracy"]),
        4
    )
)

print("Development target achieved:", target_met)

plt.figure(figsize=(9, 6))

for margin, subset in threshold_df.groupby(
    "margin_threshold"
):

    plt.plot(
        subset["coverage"],
        subset["selective_accuracy"],
        marker="o",
        label=f"Margin = {margin}"
    )

plt.xlabel("Coverage")
plt.ylabel("Selective Accuracy")
plt.title("Coverage vs Selective Accuracy")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "risk_coverage_analysis.png",
    dpi=150
)

plt.close()


# ==================================================
# 8. TRAIN AND FREEZE FINAL MODEL
# ==================================================

print("\n===== FINAL MODEL TRAINING =====")

final_model = fit_calibrated_model(
    best_pipeline,
    X,
    y,
    groups
)

# A separate vocabulary checker is used for
# zero-recognized-feature detection.

final_vectorizer = clone(
    best_pipeline.named_steps["vectorizer"]
)

final_vectorizer.fit(X)

bundle = {
    "model": final_model,
    "vectorizer": final_vectorizer,
    "model_name": best_name,
    "classes": classes.tolist(),
    "confidence_threshold": CONFIDENCE_THRESHOLD,
    "margin_threshold": MARGIN_THRESHOLD,
    "dataset_version": "v2",
    "model_version": "1.0.0"
}

model_path = (
    ARTIFACT_DIR / "memora_classifier.joblib"
)

joblib.dump(bundle, model_path)

print("Frozen model saved:", model_path)


# ==================================================
# 9. REUSABLE PREDICTION FUNCTION
# ==================================================

def predict_document(title, content, model_bundle):

    text = f"{title or ''} {content or ''}".strip()

    def abstain(
        reason,
        recognized_features=0,
        confidence=None,
        margin=None
    ):

        return {
            "category": "unknown",
            "confidence": confidence,
            "margin": margin,
            "status": "abstained",
            "recognized_features": recognized_features,
            "reason": reason
        }

    if not text:

        return abstain("Empty input")

    vector = model_bundle[
        "vectorizer"
    ].transform([text])

    recognized = int(vector.nnz)

    if recognized == 0:

        return abstain(
            "No recognized vocabulary"
        )

    model = model_bundle["model"]

    probabilities = model.predict_proba(
        [text]
    )[0]

    sorted_indices = np.argsort(
        probabilities
    )[::-1]

    best_index = sorted_indices[0]
    second_index = sorted_indices[1]

    confidence = float(
        probabilities[best_index]
    )

    margin = float(
        probabilities[best_index]
        - probabilities[second_index]
    )

    if confidence < model_bundle[
        "confidence_threshold"
    ]:

        return abstain(
            "Low classification confidence",
            recognized,
            confidence,
            margin
        )

    if margin < model_bundle[
        "margin_threshold"
    ]:

        return abstain(
            "Ambiguous category prediction",
            recognized,
            confidence,
            margin
        )

    return {
        "category": str(
            model.classes_[best_index]
        ),
        "confidence": confidence,
        "margin": margin,
        "status": "classified",
        "recognized_features": recognized,
        "reason": None
    }


# ==================================================
# 10. LOAD HELD-OUT BENCHMARK
# ==================================================

# No model or threshold changes are made after
# this point.

print("\n===== HELD-OUT BENCHMARK =====")

benchmark = pd.read_csv(
    DATASET_DIR / "independent_benchmark.csv"
)

assert not set(groups).intersection(
    benchmark["group_id"]
)

X_test = (
    benchmark["title"].fillna("")
    + " "
    + benchmark["content"].fillna("")
).to_numpy()

y_test = benchmark["category"].to_numpy()

test_probabilities = final_model.predict_proba(
    X_test
)

test_predictions = final_model.classes_[
    np.argmax(
        test_probabilities,
        axis=1
    )
]

y_binary = label_binarize(
    y_test,
    classes=classes
)

test_confidence = np.max(
    test_probabilities,
    axis=1
)


# ==================================================
# 11. CALIBRATION METRICS
# ==================================================

def expected_calibration_error(
    y_true,
    predictions,
    confidence,
    n_bins=10
):

    correctness = (
        y_true == predictions
    ).astype(float)

    boundaries = np.linspace(
        0, 1, n_bins + 1
    )

    ece = 0.0
    bin_results = []

    for i in range(n_bins):

        lower = boundaries[i]
        upper = boundaries[i + 1]

        if i == n_bins - 1:

            mask = (
                (confidence >= lower)
                & (confidence <= upper)
            )

        else:

            mask = (
                (confidence >= lower)
                & (confidence < upper)
            )

        count = int(mask.sum())

        if count == 0:
            continue

        bin_accuracy = correctness[mask].mean()

        bin_confidence = confidence[mask].mean()

        ece += (
            count / len(y_true)
        ) * abs(
            bin_accuracy - bin_confidence
        )

        bin_results.append({
            "count": count,
            "accuracy": bin_accuracy,
            "confidence": bin_confidence
        })

    return float(ece), pd.DataFrame(bin_results)


ece, calibration_df = (
    expected_calibration_error(
        y_test,
        test_predictions,
        test_confidence
    )
)

# Multiclass Brier score:
# Mean sum of squared errors across classes.

brier_score = np.mean(
    np.sum(
        (test_probabilities - y_binary) ** 2,
        axis=1
    )
)

metrics = {

    "accuracy": accuracy_score(
        y_test,
        test_predictions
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
        average="macro"
    ),

    "weighted_f1": f1_score(
        y_test,
        test_predictions,
        average="weighted"
    ),

    "roc_auc_ovr_macro": roc_auc_score(
        y_test,
        test_probabilities,
        labels=classes,
        multi_class="ovr",
        average="macro"
    ),

    "macro_average_precision": (
        average_precision_score(
            y_binary,
            test_probabilities,
            average="macro"
        )
    ),

    "log_loss": log_loss(
        y_test,
        test_probabilities,
        labels=classes
    ),

    "multiclass_brier_score": brier_score,

    "expected_calibration_error": ece
}

print("\n===== BENCHMARK METRICS =====")

for name, value in metrics.items():

    print(f"{name}: {value:.4f}")

pd.DataFrame([
    metrics
]).to_csv(
    REPORT_DIR / "final_benchmark_metrics.csv",
    index=False
)

report = classification_report(
    y_test,
    test_predictions,
    labels=classes,
    output_dict=True,
    zero_division=0
)

pd.DataFrame(report).transpose().to_csv(
    REPORT_DIR / "final_classification_report.csv"
)

print("\nClassification Report:")

print(
    classification_report(
        y_test,
        test_predictions,
        labels=classes,
        zero_division=0
    )
)


# ==================================================
# 12. CONFUSION MATRIX
# ==================================================

cm = confusion_matrix(
    y_test,
    test_predictions,
    labels=classes
)

plt.figure(figsize=(9, 7))

sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues",
    xticklabels=classes,
    yticklabels=classes
)

plt.xlabel("Predicted Category")
plt.ylabel("Actual Category")
plt.title("MEMORA - Held-Out Benchmark")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "final_confusion_matrix.png",
    dpi=150
)

plt.close()


# ==================================================
# 13. MULTICLASS ROC CURVES
# ==================================================

plt.figure(figsize=(9, 7))

for i, category in enumerate(classes):

    fpr, tpr, _ = roc_curve(
        y_binary[:, i],
        test_probabilities[:, i]
    )

    auc_value = roc_auc_score(
        y_binary[:, i],
        test_probabilities[:, i]
    )

    plt.plot(
        fpr,
        tpr,
        label=f"{category}: {auc_value:.3f}"
    )

plt.plot(
    [0, 1],
    [0, 1],
    linestyle="--"
)

plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate")
plt.title("Multiclass ROC - One vs Rest")
plt.legend()
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "final_roc_curves.png",
    dpi=150
)

plt.close()


# ==================================================
# 14. RELIABILITY DIAGRAM
# ==================================================

calibration_df.to_csv(
    REPORT_DIR / "calibration_bins.csv",
    index=False
)

plt.figure(figsize=(8, 7))

plt.plot(
    [0, 1],
    [0, 1],
    linestyle="--",
    label="Ideal calibration"
)

plt.plot(
    calibration_df["confidence"],
    calibration_df["accuracy"],
    marker="o",
    label=f"MEMORA (ECE={ece:.3f})"
)

plt.xlabel("Mean Predicted Confidence")
plt.ylabel("Observed Accuracy")
plt.title("Top-Label Reliability Diagram")
plt.xlim(0, 1)
plt.ylim(0, 1)
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "final_reliability_diagram.png",
    dpi=150
)

plt.close()


# ==================================================
# 15. BENCHMARK ABSTENTION EVALUATION
# ==================================================

print("\n===== ABSTENTION EVALUATION =====")

results = []

for _, row in benchmark.iterrows():

    result = predict_document(
        row["title"],
        row["content"],
        bundle
    )

    results.append(result)

results_df = pd.DataFrame(results)

evaluation_df = pd.concat(
    [
        benchmark.reset_index(drop=True),
        results_df.add_prefix("prediction_")
    ],
    axis=1
)

evaluation_df["forced_prediction"] = (
    test_predictions
)

evaluation_df["forced_correct"] = (
    test_predictions == y_test
)

accepted_mask = (
    results_df["status"] == "classified"
)

accepted_count = int(
    accepted_mask.sum()
)

coverage = accepted_count / len(benchmark)

if accepted_count:

    selective_accuracy = (
        results_df.loc[
            accepted_mask,
            "category"
        ].to_numpy()
        == y_test[accepted_mask.to_numpy()]
    ).mean()

else:

    selective_accuracy = None

print("Total benchmark documents:", len(benchmark))

print("Accepted documents:", accepted_count)

print(
    "Abstained documents:",
    len(benchmark) - accepted_count
)

print("Coverage:", round(coverage, 4))

print(
    "Selective accuracy:",
    round(float(selective_accuracy), 4)
    if selective_accuracy is not None
    else "N/A"
)

print(
    "Selective risk:",
    round(1 - float(selective_accuracy), 4)
    if selective_accuracy is not None
    else "N/A"
)

evaluation_df.to_csv(
    REPORT_DIR / "final_benchmark_predictions.csv",
    index=False
)

evaluation_df[
    ~evaluation_df["forced_correct"]
].to_csv(
    REPORT_DIR / "final_misclassified_samples.csv",
    index=False
)

evaluation_df[
    evaluation_df["prediction_status"] == "abstained"
].to_csv(
    REPORT_DIR / "abstained_samples.csv",
    index=False
)


# ==================================================
# 16. UNKNOWN INPUT DIAGNOSTICS
# ==================================================

print("\n===== UNKNOWN INPUT DIAGNOSTICS =====")

unknown = pd.read_csv(
    DATASET_DIR / "unknown_benchmark.csv"
)

unknown_results = []

for _, row in unknown.iterrows():

    result = predict_document(
        "",
        row["content"],
        bundle
    )

    unknown_results.append({
        "content": row["content"],
        "challenge_type": row["challenge_type"],
        **result
    })

unknown_df = pd.DataFrame(
    unknown_results
)

print(
    unknown_df[
        [
            "content",
            "challenge_type",
            "category",
            "confidence",
            "status"
        ]
    ].round(4).to_string(index=False)
)

unknown_df.to_csv(
    REPORT_DIR / "unknown_input_results.csv",
    index=False
)

unknown_abstention_rate = (
    unknown_df["status"] == "abstained"
).mean()

print(
    "\nChallenge abstention rate:",
    round(unknown_abstention_rate, 4)
)

# This is a diagnostic rate, not classification
# accuracy, because these inputs have no gold labels.


# ==================================================
# 17. SAVE MODEL METADATA
# ==================================================

metadata = {
    "model_name": best_name,
    "model_version": "1.0.0",
    "dataset_version": "v2",
    "dataset_type": "synthetic",
    "development_samples": len(X),
    "development_groups": len(np.unique(groups)),
    "benchmark_samples": len(X_test),
    "benchmark_groups": int(
        benchmark["group_id"].nunique()
    ),
    "categories": classes.tolist(),
    "calibration_method": "sigmoid",
    "confidence_threshold": CONFIDENCE_THRESHOLD,
    "margin_threshold": MARGIN_THRESHOLD,
    "development_target_met": target_met,
    "development_cv_macro_f1": float(
        comparison_df.iloc[0]["cv_macro_f1"]
    ),
    "benchmark_metrics": {
        key: float(value)
        for key, value in metrics.items()
    },
    "benchmark_coverage": float(coverage),
    "benchmark_selective_accuracy": (
        float(selective_accuracy)
        if selective_accuracy is not None
        else None
    ),
    "challenge_abstention_rate": float(
        unknown_abstention_rate
    ),
    "held_out_synthetic_evaluation_completed": True,
    "real_world_validation_completed": False,
    "status": "prototype"
}

with open(
    ARTIFACT_DIR / "memora_classifier_metadata.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        metadata,
        file,
        indent=4,
        allow_nan=False
    )


# ==================================================
# 18. SERIALIZATION AND INFERENCE SMOKE TESTS
# ==================================================

print("\n===== INFERENCE SMOKE TESTS =====")

loaded_bundle = joblib.load(model_path)

assert loaded_bundle["classes"] == classes.tolist()

empty_result = predict_document(
    "",
    "",
    loaded_bundle
)

assert empty_result["status"] == "abstained"

assert empty_result["reason"] == "Empty input"

oov_result = predict_document(
    "",
    "xyzqwertyblorp",
    loaded_bundle
)

assert oov_result["status"] == "abstained"

assert oov_result["recognized_features"] == 0

sample_documents = [
    (
        "Placement opportunity",
        "Submit your resume for the internship interview."
    ),
    (
        "University examination",
        "Revise the semester syllabus before the final exam."
    ),
    (
        "Monthly payment",
        "Pay the electricity bill before the due date."
    ),
    (
        "Team discussion",
        "Schedule a meeting with the project team."
    ),
    (
        "Shopping",
        "Buy vegetables and groceries on the way home."
    ),
    (
        "System notice",
        "The website will be unavailable during maintenance."
    ),
    (
        "",
        "xyzqwertyblorp"
    )
]

for title, content in sample_documents:

    original_result = predict_document(
        title,
        content,
        bundle
    )

    loaded_result = predict_document(
        title,
        content,
        loaded_bundle
    )

    assert (
        original_result["category"]
        == loaded_result["category"]
    )

    assert (
        original_result["status"]
        == loaded_result["status"]
    )

    if original_result["confidence"] is not None:

        assert np.isclose(
            original_result["confidence"],
            loaded_result["confidence"]
        )

    print("\nDocument:", title or content)

    print(
        json.dumps(
            loaded_result,
            indent=2
        )
    )

print("\nAll inference smoke tests passed.")

elapsed = time.perf_counter() - start_time

print("\n===== FINAL ML EXPERIMENT COMPLETED =====")

print("Selected model:", best_name)

print("Model saved:", model_path)

print("Reports saved:", REPORT_DIR)

print(
    "Total runtime:",
    round(elapsed, 2),
    "seconds"
)
