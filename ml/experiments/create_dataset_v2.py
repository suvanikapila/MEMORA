
import random
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split


RANDOM_STATE = 42
random.seed(RANDOM_STATE)

ML_DIR = Path(__file__).resolve().parents[1]
DATASET_DIR = ML_DIR / "datasets"

DATASET_DIR.mkdir(parents=True, exist_ok=True)

ORIGINAL_PATH = DATASET_DIR / "information_dataset.csv"
V2_PATH = DATASET_DIR / "information_dataset_v2.csv"
BENCHMARK_PATH = DATASET_DIR / "independent_benchmark.csv"
UNKNOWN_PATH = DATASET_DIR / "unknown_benchmark.csv"

# --------------------------------------------------
# 1. Preserve the original development partition
# --------------------------------------------------

original = pd.read_csv(ORIGINAL_PATH)

development, excluded = train_test_split(
    original,
    test_size=0.2,
    random_state=RANDOM_STATE,
    stratify=original["category"]
)

development = development.copy()

development["group_id"] = [
    f"original_{i}" for i in range(len(development))
]

development["origin"] = "original"

records = development.to_dict("records")

# --------------------------------------------------
# 2. New development scenarios
# --------------------------------------------------

scenarios = {
    "academic": [
        "complete the database management assignment",
        "revise operating system scheduling algorithms",
        "submit the computer vision laboratory record",
        "prepare for the natural language processing viva",
        "download the revised semester syllabus",
        "register for the supplementary examination",
        "review the lecture on neural networks",
        "complete the research methodology coursework",
        "prepare the final year project presentation",
        "collect the examination admit card",
        "finish the machine learning practical",
        "review the professor's feedback on the report",
        "submit the dissertation literature review",
        "attend the remedial mathematics lecture"
    ],

    "career": [
        "submit an updated CV for the graduate trainee role",
        "prepare for the technical recruitment assessment",
        "complete the internship application form",
        "respond to the recruiter about the job opportunity",
        "upload the portfolio for the software engineer opening",
        "review the employment offer letter",
        "practice aptitude questions for campus placements",
        "complete the company's coding challenge",
        "prepare for the human resources interview",
        "update the professional networking profile",
        "apply for the data scientist vacancy",
        "collect documents for employee onboarding",
        "follow up on the internship selection process",
        "research the organization before the interview"
    ],

    "finance": [
        "pay the outstanding electricity charges",
        "review the monthly bank account statement",
        "verify the credit card transaction",
        "transfer the monthly accommodation rent",
        "submit the travel reimbursement claim",
        "renew the annual insurance premium",
        "check the status of the payment refund",
        "record the household expenditure",
        "download the income tax receipt",
        "verify the salary deposit",
        "clear the outstanding invoice amount",
        "review the savings account balance",
        "confirm the scholarship payment",
        "update the monthly expense budget"
    ],

    "meeting": [
        "coordinate a discussion with the project team",
        "arrange a call with the department coordinator",
        "confirm availability for the weekly review",
        "reschedule the client discussion",
        "organize the team planning session",
        "share the agenda for the committee meeting",
        "confirm attendance at the project briefing",
        "book a conference room for the discussion",
        "arrange a video call with collaborators",
        "schedule a consultation with the supervisor",
        "coordinate the stakeholder review session",
        "send invitations for the planning workshop",
        "confirm the timing of the group discussion",
        "organize a progress update with team members"
    ],

    "personal": [
        "purchase vegetables and household groceries",
        "collect clothes from the laundry",
        "buy a birthday present for a friend",
        "organize the bedroom wardrobe",
        "prepare meals for the upcoming week",
        "visit the family during the weekend",
        "replace the damaged phone charger",
        "book transport for a personal trip",
        "water the plants on the balcony",
        "pick up the repaired shoes",
        "renew the gym membership",
        "prepare the shopping list",
        "arrange decorations for the family celebration",
        "return the borrowed novel"
    ],

    "general": [
        "read the notice about scheduled website maintenance",
        "check the updated public transport timetable",
        "review the announcement about library opening hours",
        "read the community newsletter",
        "check the notification about network downtime",
        "review the revised building access guidelines",
        "read the announcement about road closures",
        "check the weather advisory",
        "review the updated application privacy policy",
        "read the information about public holidays",
        "check the notice about software updates",
        "review the community service announcement",
        "read the latest institutional circular",
        "check the notification about water supply interruption"
    ]
}

# Each scenario generates six related documents.
# 14 scenarios x 6 variations = 84 new samples per class.

styles = [
    (
        "Action reminder",
        "Please remember to {task} before Friday.",
        "note"
    ),
    (
        "Important update",
        "Hello, this is a reminder to {task}. "
        "Kindly complete the necessary arrangements.",
        "email"
    ),
    (
        "Scheduled activity",
        "Upcoming activity: {task}. "
        "Set aside sufficient time for completion.",
        "calendar"
    ),
    (
        "Pending item",
        "Pending: {task}. Need to take care of this soon.",
        "note"
    ),
    (
        "Information record",
        "The following activity has been recorded: {task}. "
        "Additional details may be provided later.",
        "document"
    ),
    (
        "Follow-up notification",
        "Following the earlier update, please {task} "
        "at the earliest convenient opportunity.",
        "email"
    )
]

for category, tasks in scenarios.items():

    for scenario_index, task in enumerate(tasks):

        group_id = f"v2_{category}_{scenario_index}"

        for title, template, source in styles:

            records.append({
                "title": title,
                "content": template.format(task=task),
                "source": source,
                "category": category,
                "group_id": group_id,
                "origin": "synthetic_v2"
            })

v2 = pd.DataFrame(records)

v2 = v2.sample(
    frac=1,
    random_state=RANDOM_STATE
).reset_index(drop=True)

# --------------------------------------------------
# 3. Separately constructed benchmark scenarios
# --------------------------------------------------

benchmark_examples = {
    "academic": [
        "The lecturer uploaded the marking rubric for the term paper.",
        "Our compiler design quiz has been moved to next Wednesday.",
        "The laboratory instructor requested a corrected observation table.",
        "Read chapters four and five before the tutorial.",
        "The university published the internal assessment marks.",
        "The seminar abstract must include three scholarly references.",
        "Students should verify their examination registration details.",
        "The faculty has assigned a case study on distributed computing.",
        "Bring the completed engineering drawing sheets to class.",
        "The thesis evaluation panel requested methodological revisions."
    ],

    "career": [
        "Shortlisted applicants will receive an online screening link.",
        "The hiring manager requested examples of previous technical work.",
        "Graduate applicants must complete the pre-employment questionnaire.",
        "The talent acquisition team has confirmed the selection round.",
        "The organization is accepting applications for its analyst program.",
        "Candidates should provide references before joining.",
        "The employer has shared the compensation and joining details.",
        "A referral opportunity is available for entry-level developers.",
        "The assessment centre will evaluate communication and reasoning.",
        "Successful applicants will proceed to the final hiring stage."
    ],

    "finance": [
        "An amount of Rs 2400 was debited from your account.",
        "The merchant has reversed the duplicate transaction.",
        "Your subscription renewal will be charged automatically.",
        "The remaining tuition fee balance is payable this month.",
        "The invoice for interview-related transportation has been settled.",
        "Your recurring deposit has reached its maturity date.",
        "The reimbursement for conference registration is approved.",
        "Please verify the beneficiary details before sending funds.",
        "The account statement contains an unexpected service charge.",
        "Your instalment payment is overdue."
    ],

    "meeting": [
        "Can everyone join a short discussion at half past three?",
        "The placement committee needs to agree on a common time.",
        "Please reserve the boardroom for tomorrow's coordination session.",
        "The participants have requested a different discussion slot.",
        "Let us connect over video to resolve the pending decisions.",
        "Share your availability so we can finalize the consultation.",
        "The agenda includes progress updates and open questions.",
        "Today's catch-up has been postponed until Thursday.",
        "Please circulate the invitation among all stakeholders.",
        "We need a fifteen-minute conversation before the demonstration."
    ],

    "personal": [
        "Remember to take the umbrella when leaving home.",
        "Pick up some fruit on the way back from college.",
        "The tailor has finished altering the jacket.",
        "Pack the suitcase for the weekend visit.",
        "Send anniversary wishes to your relatives.",
        "The kitchen cupboard needs reorganizing.",
        "Collect the parcel from the neighbour.",
        "Choose an outfit for the family gathering.",
        "The bicycle needs servicing before the trip.",
        "Remember to bring the reusable shopping bag."
    ],

    "general": [
        "The pedestrian entrance will remain closed for renovation.",
        "A new version of the application is available.",
        "The municipal authority has issued a traffic diversion notice.",
        "The public reading room will operate on revised hours.",
        "Internet connectivity may be intermittent this afternoon.",
        "The organization has published its annual activity bulletin.",
        "The help centre has updated its frequently asked questions.",
        "The service interruption has now been resolved.",
        "The local authority has released a seasonal advisory.",
        "The digital portal will undergo routine infrastructure upgrades."
    ]
}

benchmark_records = []

for category, examples in benchmark_examples.items():

    for i, content in enumerate(examples):

        group_id = f"benchmark_{category}_{i}"

        benchmark_records.append({
            "title": "Message",
            "content": content,
            "source": "email",
            "category": category,
            "group_id": group_id,
            "origin": "benchmark"
        })

        benchmark_records.append({
            "title": "Saved information",
            "content": (
                "Saved for reference: " + content
            ),
            "source": "note",
            "category": category,
            "group_id": group_id,
            "origin": "benchmark"
        })

benchmark = pd.DataFrame(benchmark_records)

benchmark = benchmark.sample(
    frac=1,
    random_state=RANDOM_STATE
).reset_index(drop=True)

# --------------------------------------------------
# 4. Unknown and ambiguous challenge inputs
# --------------------------------------------------

unknown_examples = [
    ("xyzqwertyblorp", "nonsense"),
    ("zzzzqqqqxxxx", "nonsense"),
    ("123456789", "numeric"),
    ("!!! ??? ...", "symbols"),
    ("def foo(x): return x ** 2", "source_code"),
    ("SELECT * FROM products WHERE id = 10", "source_code"),
    ("Bonjour tout le monde", "unfamiliar_language"),
    ("Guten Morgen, wie geht es Ihnen?", "unfamiliar_language"),
    ("Please complete it soon.", "insufficient_context"),
    ("The thing we discussed is ready.", "insufficient_context"),
    ("Yes, that works for me.", "insufficient_context"),
    ("Do not forget about tomorrow.", "insufficient_context"),
    (
        "Pay the examination fee and prepare for the interview.",
        "ambiguous"
    ),
    (
        "Attend the recruitment assessment and finish the assignment.",
        "ambiguous"
    ),
    (
        "Discuss the household budget with the project team.",
        "ambiguous"
    ),
    (
        "Prepare the seminar report and purchase groceries.",
        "ambiguous"
    )
]

unknown = pd.DataFrame(
    unknown_examples,
    columns=["content", "challenge_type"]
)

# --------------------------------------------------
# 5. Dataset quality checks
# --------------------------------------------------

def normalize_text(series):
    return (
        series.astype(str)
        .str.lower()
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )


def validate_dataset(df, name):

    required = [
        "title",
        "content",
        "source",
        "category",
        "group_id",
        "origin"
    ]

    assert all(
        column in df.columns for column in required
    ), f"{name}: Missing columns"

    assert not df[required].isna().any().any(), (
        f"{name}: Missing values"
    )

    assert normalize_text(df["title"]).ne("").all(), (
        f"{name}: Empty titles"
    )

    assert normalize_text(df["content"]).ne("").all(), (
        f"{name}: Empty content"
    )

    assert not df.duplicated(
        subset=["title", "content"]
    ).any(), f"{name}: Duplicate documents"

    assert df.groupby("group_id")["category"].nunique().max() == 1, (
        f"{name}: Conflicting labels within a group"
    )

    print(f"\n===== {name.upper()} =====")
    print("Shape:", df.shape)
    print("Missing values:", df.isna().sum().sum())
    print("Unique groups:", df["group_id"].nunique())
    print("\nCategory distribution:")
    print(df["category"].value_counts().sort_index())

    print("\nSource distribution:")
    print(df["source"].value_counts())

    print("\nOrigin distribution:")
    print(df["origin"].value_counts())


validate_dataset(v2, "Development Dataset V2")
validate_dataset(benchmark, "Independent Benchmark")

assert len(v2) == 600
assert len(benchmark) == 120

assert not set(v2["group_id"]).intersection(
    benchmark["group_id"]
)

# Check normalized exact content overlap.

development_text = set(normalize_text(v2["content"]))
benchmark_text = set(normalize_text(benchmark["content"]))
excluded_text = set(normalize_text(excluded["content"]))

assert not development_text.intersection(benchmark_text), (
    "Development and benchmark overlap"
)

assert not development_text.intersection(excluded_text), (
    "Development and previous test overlap"
)

# --------------------------------------------------
# 6. Save datasets
# --------------------------------------------------

v2.to_csv(V2_PATH, index=False)
benchmark.to_csv(BENCHMARK_PATH, index=False)
unknown.to_csv(UNKNOWN_PATH, index=False)

print("\n===== DATASET ENGINEERING COMPLETED =====")

print("Development samples:", len(v2))
print("Benchmark samples:", len(benchmark))
print("Benchmark scenario groups:", benchmark["group_id"].nunique())
print("Unknown challenge samples:", len(unknown))
print("Excluded previous test samples:", len(excluded))

print("\nFiles saved:")
print(V2_PATH)
print(BENCHMARK_PATH)
print(UNKNOWN_PATH)

print("\nAll dataset quality checks passed.")
