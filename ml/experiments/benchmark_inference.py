import json
from pathlib import Path
from time import perf_counter

import numpy as np

from backend.app.services.ml_service import MLService


service = MLService()

start = perf_counter()

assert service.load_model()

loading_time = (perf_counter() - start) * 1000


samples = [
    ("Placement", "Submit your resume for recruitment."),
    ("Exam", "Prepare for the semester examination."),
    ("Finance", "Pay the monthly electricity bill."),
    ("Meeting", "Attend the project discussion."),
    ("Shopping", "Buy groceries and vegetables."),
    ("Maintenance", "Website maintenance is scheduled."),
]


# Warm-up requests
for title, content in samples:
    service.classify(title, content)


latencies = []
statuses = []

for _ in range(100):

    for title, content in samples:

        result = service.classify(title, content)

        latencies.append(result["latency_ms"])
        statuses.append(result["status"])


metrics = {
    "total_predictions": len(latencies),
    "model_loading_ms": round(loading_time, 3),
    "mean_latency_ms": round(float(np.mean(latencies)), 3),
    "median_latency_ms": round(float(np.median(latencies)), 3),
    "p95_latency_ms": round(
        float(np.percentile(latencies, 95)), 3
    ),
    "p99_latency_ms": round(
        float(np.percentile(latencies, 99)), 3
    ),
    "maximum_latency_ms": round(float(np.max(latencies)), 3),
    "classified": statuses.count("classified"),
    "abstained": statuses.count("abstained"),
    "failed": statuses.count("failed"),
}

print(json.dumps(metrics, indent=4))


report_path = Path("ml/reports/inference_benchmark.json")

report_path.parent.mkdir(
    parents=True,
    exist_ok=True,
)

report_path.write_text(
    json.dumps(metrics, indent=4),
    encoding="utf-8",
)

print("\nBenchmark saved:", report_path)