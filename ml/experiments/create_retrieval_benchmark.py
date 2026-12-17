import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]

OUTPUT = (
    ROOT
    / "ml"
    / "datasets"
    / "retrieval_benchmark.json"
)


PROJECTS = [

    ("Atlas scholarship", "academic"),
    ("Nova internship", "career"),
    ("Orion conference", "meeting"),
    ("Vega research paper", "academic"),
    ("Cedar insurance", "finance"),
    ("Maple recruitment", "career"),
    ("Titan workshop", "academic"),
    ("Lotus grant", "finance"),
    ("Amber training", "career"),
    ("Coral committee", "meeting"),
    ("Nimbus certification", "academic"),
    ("Quartz onboarding", "career"),
    ("Delta reimbursement", "finance"),
    ("Helios project", "academic"),
    ("Sapphire volunteer programme", "personal"),
    ("Emerald membership", "personal"),
    ("Phoenix presentation", "meeting"),
    ("Aster fellowship", "academic"),
    ("Birch registration", "general"),
    ("Silver exhibition", "personal"),
]


UNRELATED_QUERIES = [

    "What is the capital of Antarctica?",

    "How do penguins stay warm?",

    "Explain quantum entanglement.",

    "How do volcanoes erupt?",

    "What causes ocean tides?",

    "What is the distance between Earth and Mars?",

    "Explain photosynthesis in plants.",

    "How are snowflakes formed?",

    "What is the history of ancient Egypt?",

    "How do dolphins communicate?",
]


def build_dataset():

    documents = []

    queries = []

    for index, (project, category) in enumerate(
        PROJECTS,
        start=1,
    ):

        prefix = f"D{index:02d}"

        reference = f"REF-{202700 + index}"

        deadline = f"January {index + 3}, 2027"

        email = f"office{index}@example.test"

        documents.extend([

            {
                "document_id": f"{prefix}-A",

                "title": f"{project} submission deadline",

                "content": (
                    f"The final submission deadline for "
                    f"{project} is {deadline}. "
                    f"Application reference: {reference}."
                ),

                "source": "email",

                "category": category,
            },

            {
                "document_id": f"{prefix}-B",

                "title": f"{project} delivery instructions",

                "content": (
                    f"Send the completed documents for "
                    f"{project} to {email}. "
                    "Submit the completed PDF and "
                    "supporting documentation."
                ),

                "source": "document",

                "category": category,
            },

            {
                "document_id": f"{prefix}-C",

                "title": f"{project} review meeting",

                "content": (
                    f"The preliminary review meeting for "
                    f"{project} will take place on "
                    "January 2, 2027, at 11 AM. "
                    "This is an internal progress review."
                ),

                "source": "calendar",

                "category": category,
            },

            {
                "document_id": f"{prefix}-D",

                "title": f"{project} archive information",

                "content": (
                    f"Historical material concerning "
                    f"{project} is stored in the archive. "
                    "Earlier documentation is retained "
                    "for reference purposes."
                ),

                "source": "note",

                "category": category,
            },

            {
                "document_id": f"{prefix}-E",

                "title": f"{project} registration guidance",

                "content": (
                    f"Participants interested in "
                    f"{project} should complete their "
                    "personal details and verify their "
                    "registration information."
                ),

                "source": "email",

                "category": category,
            },

        ])

        # Exact reference query

        queries.append({

            "query_id": f"Q{index:02d}-A",

            "query": (
                f"What is the final deadline for "
                f"reference {reference}?"
            ),

            "query_type": "exact_reference",

            "relevant_document_ids": [
                f"{prefix}-A"
            ],
        })

        # Multi-document semantic query

        queries.append({

            "query_id": f"Q{index:02d}-B",

            "query": (
                f"For {project}, when must I submit "
                "everything and where should I send "
                "the finished paperwork?"
            ),

            "query_type": "multi_document",

            "relevant_document_ids": [

                f"{prefix}-A",

                f"{prefix}-B",
            ],
        })

    # Unanswerable queries

    for index, query in enumerate(
        UNRELATED_QUERIES,
        start=1,
    ):

        queries.append({

            "query_id": f"N{index:02d}",

            "query": query,

            "query_type": "unanswerable",

            "relevant_document_ids": [],
        })

    return {

        "name": "MEMORA Retrieval Benchmark",

        "version": "1.0",

        "dataset_type": "synthetic_controlled",

        "documents": documents,

        "queries": queries,
    }


def main():

    dataset = build_dataset()

    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    OUTPUT.write_text(

        json.dumps(
            dataset,
            indent=4,
            ensure_ascii=False,
        ),

        encoding="utf-8",
    )

    print("MEMORA RETRIEVAL BENCHMARK")
    print("=" * 50)

    print(
        "Documents:",
        len(dataset["documents"])
    )

    print(
        "Queries:",
        len(dataset["queries"])
    )

    print("Answerable queries: 40")

    print("Unanswerable queries: 10")

    print("Dataset saved:", OUTPUT)


if __name__ == "__main__":

    main()