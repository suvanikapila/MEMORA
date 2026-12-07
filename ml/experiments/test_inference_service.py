import json

from backend.app.services.ml_service import ml_service


print("\nMODEL LOADING")

loaded = ml_service.load_model()

print("Loaded:", loaded)

print(json.dumps(
    ml_service.get_status(),
    indent=4
))

assert loaded, "Model loading failed"


samples = [
    (
        "Placement opportunity",
        "Submit your resume for the upcoming recruitment drive."
    ),
    (
        "Semester examination",
        "Revise machine learning and complete the assignment."
    ),
    (
        "Electricity bill",
        "Pay the outstanding electricity bill before the due date."
    ),
    (
        "Team discussion",
        "Attend the project meeting tomorrow."
    ),
    (
        "Shopping list",
        "Buy groceries and household essentials."
    ),
    (
        "Website maintenance",
        "The website will be unavailable during maintenance."
    ),
    (
        "",
        ""
    ),
    (
        "zxqvbnm",
        "qzxvplkjhg"
    ),
    (
        "Important update",
        "Please complete the required work soon."
    ),
]


print("\nINFERENCE RESULTS")

latencies = []

for title, content in samples:

    result = ml_service.classify(title, content)

    latencies.append(result["latency_ms"])

    print("\nTitle:", title or "[Empty input]")

    print(json.dumps(result, indent=4))


print("\nAVERAGE INFERENCE LATENCY")

print(
    round(sum(latencies) / len(latencies), 3),
    "ms"
)


print("\nFAILURE HANDLING TEST")

saved_bundle = ml_service.bundle

try:
    ml_service.bundle = None

    result = ml_service.classify(
        "Test note",
        "Testing unavailable model"
    )

    print(json.dumps(result, indent=4))

    assert result["status"] == "failed"

finally:
    ml_service.bundle = saved_bundle


print("\nABSTENTION TESTS")

assert ml_service.classify(
    "", ""
)["status"] == "abstained"

assert ml_service.classify(
    "zxqvbnm", "qzxvplkjhg"
)["status"] == "abstained"


print("\nALL INFERENCE SMOKE TESTS PASSED")