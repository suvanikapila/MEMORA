import csv
import json
import hashlib

from collections import Counter

from pathlib import Path
from time import perf_counter

import numpy as np

from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    f1_score,
)

from backend.app.services.ml_service import (
    MLService,
    MODEL_PATH,
)


ROOT = Path(__file__).resolve().parents[2]

DATASET = (
    ROOT
    / "ml"
    / "datasets"
    / "independent_benchmark.csv"
)

METADATA = (
    ROOT
    / "ml"
    / "artifacts"
    / "memora_classifier_metadata.json"
)

REPORTS = ROOT / "ml" / "reports"

REPORTS.mkdir(
    parents=True,
    exist_ok=True,
)

CATEGORIES = [
    "academic",
    "career",
    "finance",
    "general",
    "meeting",
    "personal",
]


# ==========================================
# LOAD DATASET
# ==========================================

def load_dataset():

    with DATASET.open(
        encoding="utf-8-sig",
        newline="",
    ) as file:

        rows = list(
            csv.DictReader(file)
        )

    if not rows:

        raise RuntimeError(
            "Benchmark dataset is empty"
        )

    for row in rows:

        if row["category"] not in CATEGORIES:

            raise ValueError(
                f"Unexpected category: {row['category']}"
            )

    return rows


# ==========================================
# MODEL FINGERPRINT
# ==========================================

def model_fingerprint():

    digest = hashlib.sha256()

    with Path(MODEL_PATH).open("rb") as file:

        for chunk in iter(
            lambda: file.read(65536),
            b"",
        ):

            digest.update(chunk)

    return digest.hexdigest()


# ==========================================
# RUNTIME PREDICTION ADAPTER
# ==========================================

def extract_prediction(result):

    status = result.get("status")

    if status == "abstained":

        return "__abstained__"

    if status == "failed":

        return "__failed__"

    if status != "classified":

        raise RuntimeError(
            f"Unexpected classification status: {status}"
        )

    possible_fields = [
        "category",
        "predicted_category",
        "ai_category",
        "prediction",
        "suggested_category",
    ]

    candidates = {
        result[field]
        for field in possible_fields
        if isinstance(result.get(field), str)
        and result[field] in CATEGORIES
    }

    if len(candidates) != 1:

        raise RuntimeError(
            "Could not identify an unambiguous "
            "runtime category. "
            f"Available fields: {list(result.keys())}"
        )

    return candidates.pop()


# ==========================================
# RUNTIME EVALUATION
# ==========================================

def evaluate():

    rows = load_dataset()

    metadata = json.loads(
        METADATA.read_text(
            encoding="utf-8"
        )
    )

    service = MLService()

    started = perf_counter()

    if not service.load_model():

        raise RuntimeError(
            "Unable to load production classifier"
        )

    loading_ms = (
        perf_counter() - started
    ) * 1000

    fingerprints = model_fingerprint()

    print("\nMEMORA RUNTIME CLASSIFIER EVALUATION")
    print("=" * 55)

    print("Model:", metadata["model_name"])

    print("Version:", metadata["model_version"])

    print("Benchmark samples:", len(rows))

    print("Model SHA-256:", fingerprints)

    print(f"Loading time: {loading_ms:.3f} ms")

    # Warm up the classifier.

    service.classify(
        rows[0]["title"],
        rows[0]["content"],
    )

    predictions = []

    latencies = []

    for index, row in enumerate(rows, start=1):

        started = perf_counter()

        result = service.classify(
            row["title"],
            row["content"],
        )

        latency = (
            perf_counter() - started
        ) * 1000

        predicted = extract_prediction(result)

        actual = row["category"]

        predictions.append({

            "sample_id": index,

            "group_id": row.get("group_id"),

            "source": row.get("source"),

            "actual": actual,

            "predicted": predicted,

            "status": result.get("status"),

            "confidence": result.get("confidence"),

            "correct": predicted == actual,

            "latency_ms": round(latency, 3),
        })

        latencies.append(latency)

    return (
        predictions,
        latencies,
        metadata,
        loading_ms,
        fingerprints,
    )


# ==========================================
# EVALUATION METRICS
# ==========================================

def calculate_metrics(
    predictions,
    latencies,
    loading_ms,
    fingerprint,
    metadata,
):

    total = len(predictions)

    accepted = [

        row for row in predictions

        if row["status"] == "classified"
    ]

    correct = sum(

        row["correct"]

        for row in accepted
    )

    status_counts = Counter(

        row["status"]

        for row in predictions
    )

    y_true = [

        row["actual"]

        for row in predictions
    ]

    y_pred = [

        row["predicted"]

        for row in predictions
    ]

    metrics = {

        "model_name": metadata["model_name"],

        "model_version": metadata["model_version"],

        "model_sha256": fingerprint,

        "total_samples": total,

        "classified": len(accepted),

        "abstained": status_counts["abstained"],

        "failed": status_counts["failed"],

        "correct_classifications": correct,

        "incorrect_classifications": (
            len(accepted) - correct
        ),

        "coverage": len(accepted) / total,

        "abstention_rate": (
            status_counts["abstained"] / total
        ),

        "selective_accuracy": (

            correct / len(accepted)

            if accepted

            else None
        ),

        "overall_correct_rate": correct / total,

        "runtime_macro_f1": float(

            f1_score(

                y_true,

                y_pred,

                labels=CATEGORIES,

                average="macro",

                zero_division=0,
            )
        ),

        "offline_benchmark_accuracy": (
            metadata["benchmark_metrics"]["accuracy"]
        ),

        "offline_benchmark_coverage": (
            metadata["benchmark_coverage"]
        ),

        "offline_benchmark_selective_accuracy": (
            metadata["benchmark_selective_accuracy"]
        ),

        "loading_time_ms": round(
            loading_ms,
            3,
        ),

        "mean_latency_ms": round(
            float(np.mean(latencies)),
            3,
        ),

        "median_latency_ms": round(
            float(np.median(latencies)),
            3,
        ),

        "p95_latency_ms": round(
            float(np.percentile(latencies, 95)),
            3,
        ),

        "p99_latency_ms": round(
            float(np.percentile(latencies, 99)),
            3,
        ),

        "max_latency_ms": round(
            float(np.max(latencies)),
            3,
        ),
    }

    return metrics


# ==========================================
# SAVE CSV
# ==========================================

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
# CLASS-WISE COVERAGE
# ==========================================

def category_metrics(predictions):

    results = []

    for category in CATEGORIES:

        samples = [

            row for row in predictions

            if row["actual"] == category
        ]

        if not samples:
            continue

        classified = [

            row for row in samples

            if row["status"] == "classified"
        ]

        correct = sum(

            row["correct"]

            for row in classified
        )

        results.append({

            "category": category,

            "total": len(samples),

            "classified": len(classified),

            "correct": correct,

            "coverage": (
                len(classified) / len(samples)
            ),

            "overall_correct_rate": (
                correct / len(samples)
            ),

            "selective_accuracy": (

                correct / len(classified)

                if classified

                else None
            ),
        })

    return results


# ==========================================
# SAVE CONFUSION MATRIX
# ==========================================

def save_confusion_matrix(predictions):

    labels = [

        *CATEGORIES,

        "__abstained__",

        "__failed__",
    ]

    matrix = confusion_matrix(

        [row["actual"] for row in predictions],

        [row["predicted"] for row in predictions],

        labels=labels,
    )

    with (
        REPORTS / "runtime_confusion_matrix.csv"
    ).open(

        "w",

        newline="",

        encoding="utf-8",

    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "actual/predicted",
            *labels,
        ])

        for label, values in zip(labels, matrix):

            writer.writerow([
                label,
                *values,
            ])


# ==========================================
# MAIN
# ==========================================

def main():

    (
        predictions,
        latencies,
        metadata,
        loading_ms,
        fingerprint,
    ) = evaluate()

    metrics = calculate_metrics(

        predictions,

        latencies,

        loading_ms,

        fingerprint,

        metadata,
    )

    save_csv(

        REPORTS / "runtime_predictions.csv",

        predictions,
    )

    save_csv(

        REPORTS / "runtime_category_metrics.csv",

        category_metrics(predictions),
    )

    save_confusion_matrix(predictions)

    report = classification_report(

        [
            row["actual"]
            for row in predictions
        ],

        [
            row["predicted"]
            for row in predictions
        ],

        labels=CATEGORIES,

        output_dict=True,

        zero_division=0,
    )

    (
        REPORTS / "runtime_classification_report.json"
    ).write_text(

        json.dumps(report, indent=4),

        encoding="utf-8",
    )

    (
        REPORTS / "runtime_classifier_metrics.json"
    ).write_text(

        json.dumps(metrics, indent=4),

        encoding="utf-8",
    )

    print("\nRUNTIME RESULTS")
    print("=" * 55)

    print(json.dumps(metrics, indent=4))

    print("\nCLASSIFICATION REPORT")

    print(

        classification_report(

            [
                row["actual"]
                for row in predictions
            ],

            [
                row["predicted"]
                for row in predictions
            ],

            labels=CATEGORIES,

            zero_division=0,
        )
    )

    print("\nReports saved to:", REPORTS)


if __name__ == "__main__":

    main()