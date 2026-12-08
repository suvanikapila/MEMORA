import json
import re
import hashlib
from pathlib import Path
from collections import Counter
from email import policy
from email.parser import BytesParser

import pandas as pd
import matplotlib.pyplot as plt


# ==========================================
# 1. CONFIGURATION
# ==========================================

ROOT = Path(__file__).resolve().parents[2]

DATASET = (
    ROOT / "data" / "private" / "raw"
    / "enron" / "enron_with_categories"
)

REPORTS = (
    ROOT / "data" / "private"
    / "processed" / "enron_analysis"
)

REPORTS.mkdir(parents=True, exist_ok=True)

if not DATASET.exists():
    raise FileNotFoundError(DATASET)


# ==========================================
# 2. LOAD CATEGORY DICTIONARY
# ==========================================

category_file = DATASET / "categories.txt"

category_text = category_file.read_text(
    encoding="utf-8",
    errors="replace"
)

categories = {}

for line in category_text.splitlines():

    match = re.match(
        r"^\s*(\d+)\.(\d+)\s+(.+)$",
        line
    )

    if match:
        main, sub, description = match.groups()
        key = f"{main}.{sub}"
        categories[key] = description.strip()

print("\n=== ORIGINAL CATEGORY DICTIONARY ===")

for key, description in categories.items():
    print(f"{key}: {description}")


# ==========================================
# 3. DISCOVER EMAIL-ANNOTATION PAIRS
# ==========================================

email_files = sorted(
    p for p in DATASET.rglob("*.txt")
    if p != category_file
)

annotation_files = sorted(
    DATASET.rglob("*.cats")
)

paired_files = [
    p for p in email_files
    if p.with_suffix(".cats").exists()
]

missing_annotations = [
    p for p in email_files
    if not p.with_suffix(".cats").exists()
]

orphan_annotations = [
    p for p in annotation_files
    if not p.with_suffix(".txt").exists()
]

print("\n=== FILE STATISTICS ===")
print("Email files:", len(email_files))
print("Annotation files:", len(annotation_files))
print("Paired files:", len(paired_files))
print("Missing annotations:", len(missing_annotations))
print("Orphan annotations:", len(orphan_annotations))


# ==========================================
# 4. EMAIL PARSING
# ==========================================

def parse_email(path):

    message = BytesParser(
        policy=policy.default
    ).parsebytes(path.read_bytes())

    subject = str(message.get("Subject", ""))
    date = str(message.get("Date", ""))
    message_id = str(message.get("Message-ID", ""))

    body_part = message.get_body(
        preferencelist=("plain", "html")
    )

    body = ""

    if body_part is not None:
        body = body_part.get_content()

    elif not message.is_multipart():
        body = message.get_content()

    if not isinstance(body, str):
        body = ""

    return subject, body, date, message_id


# ==========================================
# 5. ANNOTATION PARSING
# ==========================================

def parse_annotations(path):

    annotations = []
    invalid_rows = 0

    text = path.read_text(
        encoding="utf-8",
        errors="replace"
    )

    for line in text.splitlines():

        if not line.strip():
            continue

        parts = line.strip().split(",")

        if len(parts) != 3:
            invalid_rows += 1
            continue

        try:
            main, sub, count = map(int, parts)

        except ValueError:
            invalid_rows += 1
            continue

        code = f"{main}.{sub}"

        annotations.append({
            "main_category": main,
            "subcategory": sub,
            "code": code,
            "description": categories.get(
                code, "Unknown"
            ),
            "annotation_value": count
        })

    return annotations, invalid_rows


# ==========================================
# 6. ANALYSE EVERY EMAIL
# ==========================================

records = []
annotation_records = []

category_counts = Counter()
main_category_counts = Counter()
annotation_value_counts = Counter()

invalid_annotation_rows = 0
parse_errors = 0

for path in paired_files:

    sample_id = path.relative_to(
        DATASET
    ).with_suffix("").as_posix()

    try:
        subject, body, date, message_id = (
            parse_email(path)
        )

        annotations, invalid = parse_annotations(
            path.with_suffix(".cats")
        )

    except Exception:
        parse_errors += 1
        continue

    invalid_annotation_rows += invalid

    normalized = re.sub(
        r"\s+",
        " ",
        f"{subject} {body}".lower()
    ).strip()

    content_hash = hashlib.sha256(
        normalized.encode("utf-8")
    ).hexdigest()

    words = re.findall(
        r"\b\w+\b",
        body
    )

    unique_codes = {
        a["code"] for a in annotations
    }

    unique_main_categories = {
        a["main_category"] for a in annotations
    }

    category_counts.update(unique_codes)

    main_category_counts.update(
        unique_main_categories
    )

    for annotation in annotations:

        annotation_value_counts[
            annotation["annotation_value"]
        ] += 1

        annotation_records.append({
            "sample_id": sample_id,
            **annotation
        })

    records.append({
        "sample_id": sample_id,
        "directory_group": path.parent.name,
        "date": date,
        "message_id_present": bool(message_id),
        "subject_missing": not bool(subject.strip()),
        "body_missing": not bool(body.strip()),
        "word_count": len(words),
        "character_count": len(body),
        "unique_word_count": len(
            set(w.lower() for w in words)
        ),
        "annotation_count": len(annotations),
        "unique_category_count": len(unique_codes),
        "content_hash": content_hash
    })


df = pd.DataFrame(records)

if df.empty:
    raise RuntimeError("No emails successfully parsed.")

annotation_df = pd.DataFrame(
    annotation_records
)


# ==========================================
# 7. DUPLICATE ANALYSIS
# ==========================================

duplicate_mask = df.duplicated(
    subset=["content_hash"],
    keep=False
)

duplicate_groups = (
    df.loc[duplicate_mask, "content_hash"]
    .nunique()
)

redundant_records = df.duplicated(
    subset=["content_hash"],
    keep="first"
).sum()


# ==========================================
# 8. TEMPORAL ANALYSIS
# ==========================================

df["parsed_date"] = pd.to_datetime(
    df["date"],
    errors="coerce",
    utc=True
)

df["year"] = df["parsed_date"].dt.year


# ==========================================
# 9. SUMMARY STATISTICS
# ==========================================

summary = {
    "email_files": len(email_files),
    "annotation_files": len(annotation_files),
    "paired_files": len(paired_files),
    "successfully_parsed": len(df),
    "parse_errors": parse_errors,
    "missing_annotations": len(missing_annotations),
    "orphan_annotations": len(orphan_annotations),
    "category_definitions_parsed": len(categories),
    "observed_category_codes": len(category_counts),
    "total_annotation_rows": len(annotation_df),
    "invalid_annotation_rows": invalid_annotation_rows,
    "missing_subjects": int(df["subject_missing"].sum()),
    "missing_bodies": int(df["body_missing"].sum()),
    "unparseable_dates": int(df["parsed_date"].isna().sum()),
    "average_word_count": round(
        float(df["word_count"].mean()), 2
    ),
    "median_word_count": float(
        df["word_count"].median()
    ),
    "minimum_word_count": int(
        df["word_count"].min()
    ),
    "maximum_word_count": int(
        df["word_count"].max()
    ),
    "average_annotations_per_email": round(
        float(df["annotation_count"].mean()), 2
    ),
    "duplicate_groups": int(duplicate_groups),
    "emails_in_duplicate_groups": int(
        duplicate_mask.sum()
    ),
    "redundant_records": int(redundant_records),
    "unique_content_hashes": int(
        df["content_hash"].nunique()
    ),
    "annotation_value_distribution": dict(
        annotation_value_counts
    )
}

print("\n=== DATASET SUMMARY ===")

print(json.dumps(summary, indent=4))


# ==========================================
# 10. CATEGORY DISTRIBUTION
# ==========================================

category_df = pd.DataFrame([
    {
        "code": code,
        "description": categories.get(
            code, "Unknown"
        ),
        "email_count": count
    }
    for code, count in category_counts.items()
])

if not category_df.empty:

    category_df = category_df.sort_values(
        "email_count",
        ascending=False
    )

    print("\n=== TOP ORIGINAL CATEGORIES ===")

    print(
        category_df.head(15).to_string(index=False)
    )


# ==========================================
# 11. VISUALIZATIONS
# ==========================================

def save_plot(filename):

    plt.tight_layout()

    plt.savefig(
        REPORTS / filename,
        dpi=150,
        bbox_inches="tight"
    )

    plt.close()


# Word count distribution

plt.figure(figsize=(10, 5))

plt.hist(
    df["word_count"],
    bins=50,
    edgecolor="black"
)

plt.title("Email Word Count Distribution")
plt.xlabel("Number of words")
plt.ylabel("Number of emails")

save_plot("word_count_distribution.png")


# Original category distribution

if not category_df.empty:

    top = category_df.head(20).sort_values(
        "email_count"
    )

    plt.figure(figsize=(11, 8))

    plt.barh(
        top["code"] + " " + top["description"],
        top["email_count"]
    )

    plt.title("Top 20 Original Enron Categories")
    plt.xlabel("Number of emails")

    save_plot("category_distribution.png")


# Annotations per email

counts = (
    df["annotation_count"]
    .value_counts()
    .sort_index()
)

plt.figure(figsize=(10, 5))

plt.bar(
    counts.index,
    counts.values
)

plt.title("Annotations per Email")
plt.xlabel("Number of annotation rows")
plt.ylabel("Number of emails")

save_plot("annotations_per_email.png")


# Temporal distribution

year_counts = (
    df["year"]
    .dropna()
    .astype(int)
    .value_counts()
    .sort_index()
)

if not year_counts.empty:

    plt.figure(figsize=(10, 5))

    plt.bar(
        year_counts.index.astype(str),
        year_counts.values
    )

    plt.title("Email Distribution by Year")
    plt.xlabel("Year")
    plt.ylabel("Number of emails")

    save_plot("temporal_distribution.png")


# ==========================================
# 12. EXPORT REPORTS
# ==========================================

df.to_csv(
    REPORTS / "email_statistics.csv",
    index=False
)

annotation_df.to_csv(
    REPORTS / "original_annotations.csv",
    index=False
)

category_df.to_csv(
    REPORTS / "category_distribution.csv",
    index=False
)

df.loc[duplicate_mask].to_csv(
    REPORTS / "duplicate_email_statistics.csv",
    index=False
)

with open(
    REPORTS / "dataset_summary.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(summary, file, indent=4)

print("\nReports saved to:", REPORTS)

print("\nENRON DATASET ANALYSIS COMPLETED")