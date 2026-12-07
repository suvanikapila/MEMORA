from typing import Literal


Category = Literal[
    "academic",
    "career",
    "finance",
    "meeting",
    "personal",
    "general",
    "unknown",
]

UserCategory = Literal[
    "academic",
    "career",
    "finance",
    "meeting",
    "personal",
    "general",
]

ClassificationStatus = Literal[
    "pending",
    "classified",
    "abstained",
    "failed",
]