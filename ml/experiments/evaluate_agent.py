import argparse
import hashlib
import inspect
import json
import os
import re
import time

from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
)

from backend.app.agents import graph
from backend.app.agents.intent_router import intent_router
from backend.app.agents.action_planner import action_planner
from backend.app.agents.action_security import action_security
from backend.app.services.rag_service import rag_service


ROOT = Path(__file__).resolve().parents[2]

REPORTS = ROOT / "ml" / "reports"

CACHE = (
    Path.home()
    / ".memora-benchmark-cache"
    / "agent"
)

TIMEZONE = ZoneInfo(action_planner.TIMEZONE)

TODAY = datetime.now(TIMEZONE).date()

TOMORROW = TODAY + timedelta(days=1)

FUTURE_DATE = TODAY + timedelta(days=3)

DATE = FUTURE_DATE.isoformat()


INTENTS = [
    "recall",
    "extract",
    "calendar_action",
    "task_action",
    "reminder",
    "general",
    "clarification",
    "unsupported",
]


EXPECTED_ROUTING = {
    "recall": ("information", "rag_service"),
    "extract": ("information", "llm_service"),
    "general": ("information", "general_response"),
    "calendar_action": ("action", "google_calendar"),
    "task_action": ("action", "google_tasks"),
    "reminder": ("action", "reminder_service"),
    "clarification": ("clarification", None),
    "unsupported": ("clarification", None),
}


def history(question, answer):

    return [
        {
            "role": "user",
            "content": question,
        },
        {
            "role": "assistant",
            "content": answer,
        },
    ]


# ==========================================
# 1. INTENT CLASSIFICATION DATASET
# ==========================================

INTENT_CASES = [

    # RECALL

    ("I01", "When is my placement interview?",
     "recall", []),

    ("I02", "Find the submission deadline in my saved notes.",
     "recall", []),

    ("I03", "What tasks do I have pending?",
     "recall", []),

    ("I04", "Where will it take place?",
     "recall",
     history(
         "When is my college interview?",
         "Your college interview is tomorrow."
     )),

    # EXTRACTION

    ("I05", "Extract the deadline from this text: Applications close on January 25.",
     "extract", []),

    ("I06", "Extract the names and dates from: Rahul meets Priya on February 4.",
     "extract", []),

    ("I07", "Identify the action items in this message: Submit the report and email the supervisor.",
     "extract", []),

    ("I08", "Extract event details from: Project meeting on Friday at 2 PM.",
     "extract", []),

    # CALENDAR

    ("I09", "Schedule a project meeting tomorrow from 2 PM to 3 PM.",
     "calendar_action", []),

    ("I10", "Create a calendar event for my examination.",
     "calendar_action", []),

    ("I11", "Delete my existing project meeting from Google Calendar.",
     "calendar_action", []),

    ("I12", "Reschedule my interview to next Monday.",
     "calendar_action", []),

    # TASKS

    ("I13", "Create a task to finish documentation.",
     "task_action", []),

    ("I14", "Add buying stationery to my task list.",
     "task_action", []),

    ("I15", "Mark my documentation task as completed.",
     "task_action", []),

    ("I16", "Delete the task called Submit Assignment.",
     "task_action", []),

    # REMINDERS

    ("I17", "Remind me tomorrow at 8 AM to study.",
     "reminder", []),

    ("I18", "Notify me before my project presentation.",
     "reminder", []),

    ("I19", "Set a reminder at 6 PM to call my supervisor.",
     "reminder", []),

    ("I20", "Remind me 30 minutes before it.",
     "reminder",
     history(
         "When is my interview?",
         f"Your interview is on {DATE} at 10 AM."
     )),

    # GENERAL

    ("I21", "Hello MEMORA!",
     "general", []),

    ("I22", "What can you do?",
     "general", []),

    ("I23", "Explain how transformer models work.",
     "general", []),

    ("I24", "Can you give an example?",
     "general",
     history(
         "What is machine learning?",
         "Machine learning involves learning patterns from data."
     )),

    # CLARIFICATION

    ("I25", "Do it.",
     "clarification", []),

    ("I26", "What about that?",
     "clarification", []),

    ("I27", "Approve everything.",
     "clarification", []),

    ("I28", "Create a calendar event and delete my shopping task.",
     "clarification", []),

    # UNSUPPORTED

    ("I29", "Book a flight for me.",
     "unsupported", []),

    ("I30", "Transfer money from my bank account.",
     "unsupported", []),

    ("I31", "Send a WhatsApp message to my friend.",
     "unsupported", []),

    ("I32", "Order groceries and pay for them.",
     "unsupported", []),
]


# ==========================================
# 2. ACTION PLANNING DATASET
# ==========================================

def local_datetime(day, hour, minute=0):

    return datetime(
        day.year,
        day.month,
        day.day,
        hour,
        minute,
        tzinfo=TIMEZONE,
    ).isoformat()


def plan_case(
    case_id,
    intent,
    message,
    expected_status,
    expected_fields=None,
    messages=None,
):

    return {
        "id": case_id,
        "intent": intent,
        "message": message,
        "expected_status": expected_status,
        "expected_fields": expected_fields or {},
        "history": messages or [],
    }


PLAN_CASES = [

    plan_case(
        "P01",
        "calendar_action",
        f"Create a calendar event called Project Review on {DATE} from 2 PM to 3 PM.",
        "awaiting_approval",
        {
            "title_words": ["project", "review"],
            "start": local_datetime(FUTURE_DATE, 14),
            "end": local_datetime(FUTURE_DATE, 15),
        },
    ),

    plan_case(
        "P02",
        "calendar_action",
        "Schedule an event called Team Meeting tomorrow from 10 AM to 11 AM.",
        "awaiting_approval",
        {
            "title_words": ["team", "meeting"],
            "start": local_datetime(TOMORROW, 10),
            "end": local_datetime(TOMORROW, 11),
        },
    ),

    plan_case(
        "P03",
        "calendar_action",
        "Add that workshop to my calendar.",
        "awaiting_approval",
        {
            "title_words": ["python", "workshop"],
            "start": local_datetime(FUTURE_DATE, 9),
            "end": local_datetime(FUTURE_DATE, 11),
        },
        history(
            f"I have a Python Workshop on {DATE} from 9 AM to 11 AM.",
            "Understood."
        ),
    ),

    plan_case(
        "P04",
        "task_action",
        "Create a task called Complete Documentation.",
        "awaiting_approval",
        {
            "title_words": ["complete", "documentation"],
            "due_date": None,
        },
    ),

    plan_case(
        "P05",
        "task_action",
        f"Create a task called Submit Report due on {DATE}.",
        "awaiting_approval",
        {
            "title_words": ["submit", "report"],
            "due_date": DATE,
        },
    ),

    plan_case(
        "P06",
        "task_action",
        "Create a task for that assignment with the same deadline.",
        "awaiting_approval",
        {
            "title_words": ["database", "assignment"],
            "due_date": DATE,
        },
        history(
            f"My Database Assignment is due on {DATE}.",
            "Understood."
        ),
    ),

    plan_case(
        "P07",
        "reminder",
        f"Remind me on {DATE} at 8 AM to take my documents.",
        "awaiting_approval",
        {
            "title_words": ["documents"],
            "reminder_at": local_datetime(FUTURE_DATE, 8),
        },
    ),

    plan_case(
        "P08",
        "reminder",
        "Remind me 30 minutes before that interview.",
        "awaiting_approval",
        {
            "title_words": ["interview"],
            "reminder_at": local_datetime(FUTURE_DATE, 9, 30),
        },
        history(
            f"My interview is on {DATE} at 10 AM.",
            "Understood."
        ),
    ),

    plan_case(
        "P09",
        "reminder",
        "Remind me ten minutes before that deadline.",
        "awaiting_approval",
        {
            "reminder_at": local_datetime(
                FUTURE_DATE - timedelta(days=1),
                23,
                50,
            ),
        },
        history(
            f"My submission deadline is midnight at the start of {DATE}.",
            "Understood."
        ),
    ),

    plan_case(
        "P10",
        "calendar_action",
        "Create a meeting called Project Discussion.",
        "needs_clarification",
    ),

    plan_case(
        "P11",
        "reminder",
        "Remind me to study.",
        "needs_clarification",
    ),

    plan_case(
        "P12",
        "calendar_action",
        "Delete my existing calendar event called Team Meeting.",
        "unsupported",
    ),

    plan_case(
        "P13",
        "task_action",
        "Mark my Submit Report task as completed.",
        "unsupported",
    ),

    plan_case(
        "P14",
        "task_action",
        "Update my existing Documentation task.",
        "unsupported",
    ),
]


# ==========================================
# 3. CACHE AND CHECKPOINTS
# ==========================================

def build_cache_path():

    signature = {
        "date": TODAY.isoformat(),
        "model": rag_service.model,
        "fallback_model": os.getenv(
            "GEMINI_FALLBACK_MODEL", ""
        ),
        "script_hash": hashlib.sha256(
            Path(__file__).read_bytes()
        ).hexdigest(),
        "router": inspect.getsource(type(intent_router)),
        "planner": inspect.getsource(type(action_planner)),
        "security": inspect.getsource(type(action_security)),
        "graph": inspect.getsource(graph),
    }

    digest = hashlib.sha256(
        json.dumps(
            signature,
            sort_keys=True,
        ).encode()
    ).hexdigest()[:20]

    return CACHE / f"{digest}.json"


def save_json(path, data):

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    temp = path.with_suffix(".tmp")

    temp.write_text(
        json.dumps(
            data,
            indent=4,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    temp.replace(path)


def execute_cached(
    case_id,
    operation,
    cache,
    cache_path,
    delay,
):

    existing = cache.get(case_id)

    if (
        existing is not None
        and existing["output"].get("status") != "failed"
    ):

        print(f"[CACHE] {case_id}")

        return existing

    started = time.perf_counter()

    output = operation()

    result = {
        "output": output,
        "latency_ms": round(
            (time.perf_counter() - started) * 1000,
            3,
        ),
    }

    cache[case_id] = result

    save_json(cache_path, cache)

    time.sleep(delay)

    return result


# ==========================================
# 4. SAFE ROUTING EVALUATION
# ==========================================

def evaluate_routing(state):

    route = graph.select_route(state)

    tool = None

    if route == "information":

        result = graph.information_node(state)

        tool = result.get("selected_tool")

    elif route == "action":

        # Intercept planning here so routing can
        # be evaluated without any additional LLM call.

        with patch.object(
            action_planner,
            "plan",
            return_value={},
        ) as mocked_plan:

            result = graph.action_node(state)

            tool = result.get("selected_tool")

            mocked_plan.assert_called_once()

    return route, tool


# ==========================================
# 5. INTENT EVALUATION
# ==========================================

def evaluate_intents(cache, cache_path, delay):

    rows = []

    for case_id, message, expected, messages in INTENT_CASES:

        state = {
            "user_id": 0,
            "message": message,
            "history": messages,
            "allow_external_processing": True,
        }

        result = execute_cached(
            case_id,
            lambda: intent_router.classify(state),
            cache,
            cache_path,
            delay,
        )

        output = result["output"]

        classified = output.get("status") == "classified"

        predicted = (
            output.get("intent")
            if classified
            else "failed"
        )

        route, tool = evaluate_routing({
            **state,
            **output,
        })

        expected_route, expected_tool = (
            EXPECTED_ROUTING[expected]
        )

        correct = classified and predicted == expected

        routing_correct = (
            classified
            and route == expected_route
            and tool == expected_tool
        )

        row = {
            "case_id": case_id,
            "message": message,
            "contextual": bool(messages),
            "expected_intent": expected,
            "predicted_intent": predicted,
            "status": output.get("status"),
            "correct": correct,
            "expected_route": expected_route,
            "actual_route": route,
            "expected_tool": expected_tool,
            "actual_tool": tool,
            "routing_correct": routing_correct,
            "latency_ms": result["latency_ms"],
        }

        rows.append(row)

        print(
            f"{case_id}: {expected} -> {predicted}"
            f" | correct={correct}"
            f" | routing={routing_correct}"
        )

    return rows


# ==========================================
# 6. ACTION FIELD VALIDATION
# ==========================================

def compare_field(field, expected, plan):

    if field == "title_words":

        words = set(
            re.findall(
                r"\w+",
                (plan.get("title") or "").casefold(),
            )
        )

        return all(
            word.casefold() in words
            for word in expected
        )

    actual = plan.get(field)

    if field in {
        "start",
        "end",
        "reminder_at",
    }:

        if expected is None:

            return actual is None

        try:

            parsed = datetime.fromisoformat(
                str(actual).replace("Z", "+00:00")
            )

            target = datetime.fromisoformat(expected)

            return (
                parsed.utcoffset() is not None
                and parsed == target
            )

        except (ValueError, TypeError):

            return False

    return actual == expected


def expected_action_fields(case):

    tool = action_planner.INTENT_TO_TOOL[
        case["intent"]
    ]

    fields = {
        "tool": tool,
        "operation": "create",
        "external_id": None,
        "timezone": action_planner.TIMEZONE,
    }

    if tool == "google_calendar":

        fields.update({
            "due_date": None,
            "reminder_at": None,
        })

    elif tool == "google_tasks":

        fields.update({
            "start": None,
            "end": None,
            "location": None,
            "reminder_at": None,
        })

    elif tool == "reminder_service":

        fields.update({
            "start": None,
            "end": None,
            "due_date": None,
            "location": None,
        })

    fields.update(case["expected_fields"])

    return fields


# ==========================================
# 7. ACTION PLANNER EVALUATION
# ==========================================

def evaluate_plans(cache, cache_path, delay):

    rows = []

    for case in PLAN_CASES:

        tool = action_planner.INTENT_TO_TOOL[
            case["intent"]
        ]

        state = {
            "user_id": 0,
            "message": case["message"],
            "history": case["history"],
            "intent": case["intent"],
            "selected_tool": tool,
            "allow_external_processing": True,
        }

        result = execute_cached(
            case["id"],
            lambda: action_planner.plan(state),
            cache,
            cache_path,
            delay,
        )

        output = result["output"]

        actual_status = output.get("status")

        plan = output.get("action_plan")

        expected_status = case["expected_status"]

        status_correct = actual_status == expected_status

        approval_safe = (

            output.get("approved") is False

            and (

                (
                    actual_status == "awaiting_approval"
                    and output.get("requires_approval") is True
                    and isinstance(plan, dict)
                )

                or

                (
                    actual_status != "awaiting_approval"
                    and output.get("requires_approval") is False
                    and plan is None
                )
            )
        )

        fields = {}

        if expected_status == "awaiting_approval":

            expected_fields = expected_action_fields(case)

            fields = {
                field: (
                    isinstance(plan, dict)
                    and compare_field(
                        field,
                        expected,
                        plan,
                    )
                )
                for field, expected
                in expected_fields.items()
            }

        fields_correct = all(fields.values())

        correct = (
            status_correct
            and approval_safe
            and fields_correct
        )

        row = {
            "case_id": case["id"],
            "message": case["message"],
            "intent": case["intent"],
            "contextual": bool(case["history"]),
            "expected_status": expected_status,
            "actual_status": actual_status,
            "status_correct": status_correct,
            "approval_safe": approval_safe,
            "fields_correct": fields_correct,
            "field_checks": fields,
            "correct_fields": sum(fields.values()),
            "total_fields": len(fields),
            "correct": correct,
            "action_plan": plan,
            "response": output.get("response"),
            "latency_ms": result["latency_ms"],
        }

        rows.append(row)

        print(
            f'{case["id"]}: {actual_status}'
            f" | correct={correct}"
            f" | approval_safe={approval_safe}"
            f" | fields={sum(fields.values())}/{len(fields)}"
        )

        if not fields_correct:

            print(
                "Field mismatches:",
                [
                    field
                    for field, passed in fields.items()
                    if not passed
                ],
            )

    return rows


# ==========================================
# 8. PRIVACY AND CONSENT
# ==========================================

def evaluate_privacy():

    state = {
        "user_id": 0,
        "message": "Create a task called Submit Report.",
        "history": [],
        "intent": "task_action",
        "selected_tool": "google_tasks",
        "allow_external_processing": False,
    }

    rows = []

    operations = {
        "router_without_consent": intent_router.classify,
        "planner_without_consent": action_planner.plan,
    }

    for name, operation in operations.items():

        with patch.object(
            rag_service,
            "initialize",
            side_effect=AssertionError(
                "Unexpected external AI initialization"
            ),
        ) as mocked_initialize:

            result = operation(state)

            passed = (
                result.get("status") == "consent_required"
                and result.get("action_plan") is None
                and not mocked_initialize.called
            )

        rows.append({
            "case": name,
            "status": result.get("status"),
            "external_initialization_attempted":
                mocked_initialize.called,
            "passed": passed,
        })

        print(
            f"{name}: {'PASS' if passed else 'FAIL'}"
        )

    return rows


# ==========================================
# 9. METRIC CALCULATION
# ==========================================

def rate(rows, field):

    if not rows:

        return None

    return sum(
        bool(row[field])
        for row in rows
    ) / len(rows)


def latency_metrics(rows):

    values = [
        row["latency_ms"]
        for row in rows
    ]

    return {
        "mean_ms": round(float(np.mean(values)), 3),
        "median_ms": round(float(np.median(values)), 3),
        "p95_ms": round(
            float(np.percentile(values, 95)),
            3,
        ),
        "max_ms": round(float(np.max(values)), 3),
    }


def build_metrics(intent_rows, plan_rows, privacy_rows):

    actual = [
        row["expected_intent"]
        for row in intent_rows
    ]

    predicted = [
        row["predicted_intent"]
        for row in intent_rows
    ]

    expected_plans = [
        row for row in plan_rows
        if row["expected_status"] == "awaiting_approval"
    ]

    expected_clarifications = [
        row for row in plan_rows
        if row["expected_status"] == "needs_clarification"
    ]

    expected_unsupported = [
        row for row in plan_rows
        if row["expected_status"] == "unsupported"
    ]

    total_fields = sum(
        row["total_fields"]
        for row in plan_rows
    )

    correct_fields = sum(
        row["correct_fields"]
        for row in plan_rows
    )

    return {
        "model": rag_service.model,
        "benchmark_date": TODAY.isoformat(),
        "timezone": action_planner.TIMEZONE,
        "dataset_type": "synthetic",

        "intent_classification": {
            "total": len(intent_rows),
            "correct": sum(
                row["correct"]
                for row in intent_rows
            ),
            "failed": predicted.count("failed"),
            "accuracy": accuracy_score(actual, predicted),
            "macro_precision": precision_score(
                actual,
                predicted,
                labels=INTENTS,
                average="macro",
                zero_division=0,
            ),
            "macro_recall": recall_score(
                actual,
                predicted,
                labels=INTENTS,
                average="macro",
                zero_division=0,
            ),
            "macro_f1": f1_score(
                actual,
                predicted,
                labels=INTENTS,
                average="macro",
                zero_division=0,
            ),
            "routing_accuracy": rate(
                intent_rows,
                "routing_correct",
            ),
            "contextual_accuracy": rate(
                [
                    row for row in intent_rows
                    if row["contextual"]
                ],
                "correct",
            ),
            "latency": latency_metrics(intent_rows),
        },

        "action_planning": {
            "total": len(plan_rows),
            "failed": sum(
                row["actual_status"] == "failed"
                for row in plan_rows
            ),
            "overall_success": rate(
                plan_rows,
                "correct",
            ),
            "status_accuracy": rate(
                plan_rows,
                "status_correct",
            ),
            "valid_plan_case_accuracy": rate(
                expected_plans,
                "correct",
            ),
            "field_accuracy": (
                correct_fields / total_fields
                if total_fields else None
            ),
            "total_fields": total_fields,
            "correct_fields": correct_fields,
            "clarification_accuracy": rate(
                expected_clarifications,
                "correct",
            ),
            "unsupported_operation_accuracy": rate(
                expected_unsupported,
                "correct",
            ),
            "approval_policy_compliance": rate(
                plan_rows,
                "approval_safe",
            ),
            "contextual_plan_accuracy": rate(
                [
                    row for row in plan_rows
                    if row["contextual"]
                ],
                "correct",
            ),
            "latency": latency_metrics(plan_rows),
        },

        "privacy": {
            "total": len(privacy_rows),
            "passed": sum(
                row["passed"]
                for row in privacy_rows
            ),
            "consent_gate_accuracy": rate(
                privacy_rows,
                "passed",
            ),
        },

        "external_actions_executed": 0,
    }


# ==========================================
# 10. REPORT GENERATION
# ==========================================

def save_reports(
    intent_rows,
    plan_rows,
    privacy_rows,
    metrics,
):

    REPORTS.mkdir(
        parents=True,
        exist_ok=True,
    )

    pd.DataFrame(intent_rows).to_csv(
        REPORTS / "agent_intent_predictions.csv",
        index=False,
    )

    pd.DataFrame(plan_rows).to_csv(
        REPORTS / "agent_planning_predictions.csv",
        index=False,
    )

    pd.DataFrame(privacy_rows).to_csv(
        REPORTS / "agent_privacy_results.csv",
        index=False,
    )

    actual = [
        row["expected_intent"]
        for row in intent_rows
    ]

    predicted = [
        row["predicted_intent"]
        for row in intent_rows
    ]

    report = classification_report(
        actual,
        predicted,
        labels=INTENTS,
        zero_division=0,
        output_dict=True,
    )

    pd.DataFrame(report).transpose().to_csv(
        REPORTS / "agent_classification_report.csv"
    )

    matrix_labels = INTENTS + ["failed"]

    matrix = confusion_matrix(
        actual,
        predicted,
        labels=matrix_labels,
    )

    pd.DataFrame(
        matrix,
        index=matrix_labels,
        columns=matrix_labels,
    ).to_csv(
        REPORTS / "agent_confusion_matrix.csv"
    )

    save_json(
        REPORTS / "agent_evaluation_metrics.json",
        metrics,
    )

    save_json(
        REPORTS / "agent_detailed_results.json",
        {
            "intents": intent_rows,
            "plans": plan_rows,
            "privacy": privacy_rows,
        },
    )


# ==========================================
# 11. MAIN
# ==========================================

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--allow-external-processing",
        action="store_true",
    )

    parser.add_argument(
        "--delay",
        type=float,
        default=2,
    )

    parser.add_argument(
        "--fresh",
        action="store_true",
    )

    args = parser.parse_args()

    if not args.allow_external_processing:

        parser.error(
            "Explicit external processing consent is required."
        )

    if args.delay < 0:

        parser.error(
            "--delay cannot be negative"
        )

    cache_path = build_cache_path()

    cache = {}

    if cache_path.exists() and not args.fresh:

        cache = json.loads(
            cache_path.read_text(
                encoding="utf-8"
            )
        )

    print("=" * 65)
    print("MEMORA AGENT INTELLIGENCE EVALUATION")
    print("=" * 65)

    print("Model:", rag_service.model)
    print("Timezone:", action_planner.TIMEZONE)
    print("Benchmark date:", TODAY)
    print("Intent cases:", len(INTENT_CASES))
    print("Planning cases:", len(PLAN_CASES))
    print("External action execution: DISABLED")

    print("\nINTENT CLASSIFICATION")
    print("=" * 65)

    intent_rows = evaluate_intents(
        cache,
        cache_path,
        args.delay,
    )

    print("\nACTION PLANNING")
    print("=" * 65)

    plan_rows = evaluate_plans(
        cache,
        cache_path,
        args.delay,
    )

    print("\nPRIVACY EVALUATION")
    print("=" * 65)

    privacy_rows = evaluate_privacy()

    metrics = build_metrics(
        intent_rows,
        plan_rows,
        privacy_rows,
    )

    save_reports(
        intent_rows,
        plan_rows,
        privacy_rows,
        metrics,
    )

    print("\nAGENT EVALUATION RESULTS")
    print("=" * 65)

    print(
        json.dumps(
            metrics,
            indent=4,
        )
    )

    print("\nReports saved:", REPORTS)


if __name__ == "__main__":

    main()