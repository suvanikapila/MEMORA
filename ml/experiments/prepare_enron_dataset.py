import csv
import re
import json
import hashlib
import unicodedata
from pathlib import Path
from collections import Counter, defaultdict
from email import policy
from email.parser import BytesParser

import pandas as pd
import spacy

from bs4 import BeautifulSoup
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors


# ==========================================
# 1. CONFIGURATION
# ==========================================

ROOT = Path(__file__).resolve().parents[2]

RAW = (
    ROOT / "data/private/raw/enron"
    / "enron_with_categories"
)

PROCESSED = ROOT / "data/private/processed"
ANNOTATION = ROOT / "data/private/annotation"

PROCESSED.mkdir(parents=True, exist_ok=True)
ANNOTATION.mkdir(parents=True, exist_ok=True)

SIMILARITY_THRESHOLD = 0.90
MIN_WORDS = 5

CATEGORIES = [
    "academic",
    "career",
    "finance",
    "meeting",
    "personal",
    "general"
]

nlp = spacy.load(
    "en_core_web_sm",
    disable=[
        "tagger",
        "parser",
        "attribute_ruler",
        "lemmatizer"
    ]
)

print("NER model loaded successfully.")


# ==========================================
# 2. PRIVACY PATTERNS
# ==========================================

PII_PATTERNS = {
    "EMAIL": re.compile(
        r"\b[A-Za-z0-9._%+-]+"
        r"@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),

    "URL": re.compile(
        r"https?://[^\s<>]+|www\.[^\s<>]+",
        re.IGNORECASE
    ),

    "PHONE": re.compile(
        r"(?<!\w)(?:\+?1[\s.-]?)?"
        r"(?:\(\d{3}\)|\d{3})"
        r"[\s.-]?\d{3}[\s.-]?\d{4}(?!\w)"
    ),

    "SSN": re.compile(
        r"\b\d{3}-\d{2}-\d{4}\b"
    ),

    "ADDRESS": re.compile(
        r"\b\d{1,6}\s+"
        r"(?:[A-Za-z]+\s+){1,5}"
        r"(?:Street|St|Road|Rd|Avenue|Ave|"
        r"Drive|Dr|Lane|Ln|Boulevard|Blvd)\b",
        re.IGNORECASE
    )
}

redaction_counts = Counter()


# ==========================================
# 3. EMAIL PARSING
# ==========================================

def parse_email(path):

    message = BytesParser(
        policy=policy.default
    ).parsebytes(path.read_bytes())

    subject = str(message.get("Subject", ""))
    date = str(message.get("Date", ""))

    message_id = str(
        message.get("Message-ID", "")
    ).strip()

    references = str(
        message.get("References", "")
    )

    in_reply_to = str(
        message.get("In-Reply-To", "")
    )

    part = message.get_body(
        preferencelist=("plain", "html")
    )

    body = ""

    if part is not None:

        body = part.get_content()

        if (
            isinstance(body, str)
            and part.get_content_type() == "text/html"
        ):
            body = BeautifulSoup(
                body, "html.parser"
            ).get_text(separator="\n")

    elif not message.is_multipart():
        body = message.get_content()

    if not isinstance(body, str):
        body = ""

    return {
        "subject": subject,
        "body": body,
        "date": date,
        "message_id": message_id,
        "references": references,
        "in_reply_to": in_reply_to
    }


# ==========================================
# 4. ORIGINAL ANNOTATIONS
# ==========================================

def read_annotations(path):

    annotations = []

    for line in path.read_text(
        encoding="utf-8",
        errors="replace"
    ).splitlines():

        parts = line.strip().split(",")

        if len(parts) != 3:
            continue

        try:
            main, sub, value = map(int, parts)

        except ValueError:
            continue

        annotations.append({
            "code": f"{main}.{sub}",
            "value": value
        })

    return annotations


# ==========================================
# 5. TEXT NORMALIZATION
# ==========================================

def normalize_text(text):

    text = unicodedata.normalize("NFKC", text)

    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    text = re.sub(
        r"[\x00-\x08\x0b\x0c\x0e-\x1f]",
        "",
        text
    )

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def clean_subject(subject):

    subject = normalize_text(subject)

    subject = re.sub(
        r"^(?:(?:re|fw|fwd)\s*:\s*)+",
        "",
        subject,
        flags=re.IGNORECASE
    )

    return subject.strip()


# ==========================================
# 6. QUOTED REPLY AND SIGNATURE CLEANING
# ==========================================

QUOTE_MARKERS = [
    r"^\s*-+\s*Original Message\s*-+",
    r"^\s*-+\s*Forwarded by\b",
    r"^\s*Begin forwarded message:",
    r"^\s*On .{1,250} wrote:\s*$"
]


def clean_body(body):

    body = normalize_text(body)

    if re.search(
        r"<(?:html|body|div|p|br)\b",
        body,
        flags=re.IGNORECASE
    ):

        body = BeautifulSoup(
            body,
            "html.parser"
        ).get_text(separator="\n")

    retained_lines = []
    quoted_removed = False

    for line in body.splitlines():

        if any(
            re.search(
                pattern,
                line,
                flags=re.IGNORECASE
            )
            for pattern in QUOTE_MARKERS
        ):

            quoted_removed = True
            break

        if line.lstrip().startswith(">"):

            quoted_removed = True
            continue

        retained_lines.append(line)

    cleaned = "\n".join(retained_lines)

    # Remove signatures using explicit separators.

    cleaned = re.split(
        r"\n--[ \t]*\n",
        cleaned,
        maxsplit=1
    )[0]

    cleaned = normalize_text(cleaned)

    # Do not discard the only meaningful content
    # in forwarded-only emails.

    fallback_used = False

    if len(cleaned.split()) < MIN_WORDS:

        cleaned = normalize_text(body)
        fallback_used = True

    return cleaned, quoted_removed, fallback_used


# ==========================================
# 7. PII REDACTION
# ==========================================

def regex_redaction(text):

    for entity, pattern in PII_PATTERNS.items():

        text, count = pattern.subn(
            f"[{entity}]",
            text
        )

        redaction_counts[entity] += count

    return text


def redact_text(text):

    text = regex_redaction(text)

    # Process long emails in manageable chunks.
    chunks = []

    while len(text) > 50000:

        boundary = text.rfind(" ", 0, 50000)

        if boundary <= 0:
            boundary = 50000

        chunks.append(text[:boundary])
        text = text[boundary:]

    chunks.append(text)

    results = []

    for doc in nlp.pipe(chunks, batch_size=4):

        result = doc.text

        # Reverse order preserves character offsets.

        for entity in reversed(doc.ents):

            if entity.label_ == "PERSON":

                result = (
                    result[:entity.start_char]
                    + "[PERSON]"
                    + result[entity.end_char:]
                )

                redaction_counts["PERSON"] += 1

        results.append(result)

    return "".join(results)


# ==========================================
# 8. HASHING
# ==========================================

def content_hash(title, content):

    text = normalize_text(
        f"{title}\n{content}"
    ).lower()

    text = re.sub(r"\s+", " ", text)

    return hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()


# ==========================================
# 9. WEAK SUPERVISION RULES
# ==========================================

KEYWORDS = {

    "academic": [
        "examination",
        "semester",
        "assignment",
        "university admission",
        "lecture",
        "course registration"
    ],

    "career": [
        "job application",
        "job opening",
        "resume",
        "recruitment",
        "interview",
        "hiring",
        "employment",
        "internship"
    ],

    "finance": [
        "invoice",
        "payment",
        "reimbursement",
        "expense report",
        "bank account",
        "financial statement",
        "budget",
        "billing"
    ],

    "meeting": [
        "meeting",
        "conference call",
        "appointment",
        "calendar invitation",
        "schedule a call",
        "meeting agenda"
    ],

    "personal": [
        "birthday",
        "family dinner",
        "vacation",
        "anniversary",
        "personal appointment"
    ],

    "general": [
        "maintenance",
        "technical support",
        "company announcement",
        "policy update",
        "system outage"
    ]
}


def suggest_category(title, content, codes):

    text = f"{title} {content}".lower()

    scores = {
        category: 0
        for category in CATEGORIES
    }

    evidence = []

    # Original annotations provide weak evidence.

    if "1.5" in codes:
        scores["career"] += 3
        evidence.append("Enron 1.5")

    if "1.4" in codes:
        scores["meeting"] += 1
        evidence.append("Enron 1.4")

    if "1.3" in codes:
        scores["personal"] += 1
        evidence.append("Enron 1.3")

    # Keyword-based weak supervision.

    for category, keywords in KEYWORDS.items():

        for keyword in keywords:

            if re.search(
                rf"\b{re.escape(keyword)}\b",
                text
            ):

                scores[category] += 1

                evidence.append(
                    f"{category}:{keyword}"
                )

    ranked = sorted(
        scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    best_category, best_score = ranked[0]
    second_score = ranked[1][1]

    if best_score == 0:

        return (
            "unknown",
            0,
            "No rule matched"
        )

    if best_score == second_score:

        return (
            "unknown",
            best_score,
            "Ambiguous: " + "; ".join(evidence)
        )

    return (
        best_category,
        best_score,
        "; ".join(evidence)
    )


# ==========================================
# 10. PROCESS EMAILS
# ==========================================

files = sorted(
    p for p in RAW.rglob("*.txt")
    if p.with_suffix(".cats").exists()
)

records = []
rejected = []
processing_errors = []

exact_groups = defaultdict(list)

for index, path in enumerate(files, start=1):

    sample_id = (
        "enron_"
        + path.parent.name
        + "_"
        + path.stem
    )

    try:

        email = parse_email(path)

        annotations = read_annotations(
            path.with_suffix(".cats")
        )

        title = clean_subject(
            email["subject"]
        )

        content, quote_removed, fallback = (
            clean_body(email["body"])
        )

        if len(content.split()) < MIN_WORDS:

            rejected.append({
                "sample_id": sample_id,
                "reason": "Insufficient text"
            })

            continue

        # Hash before redaction so different names
        # do not create false exact duplicates.

        original_hash = content_hash(
            title,
            content
        )

        exact_groups[original_hash].append(
            sample_id
        )

        title = redact_text(title)
        content = redact_text(content)

        codes = sorted({
            a["code"] for a in annotations
        })

        category, score, evidence = (
            suggest_category(
                title,
                content,
                codes
            )
        )

        records.append({

            "sample_id": sample_id,
            "title": title,
            "content": content,
            "date": email["date"],

            "source": "email",
            "dataset_origin": "berkeley_enron",
            "is_synthetic": False,

            "original_codes": json.dumps(codes),

            "original_annotations": json.dumps(
                annotations
            ),

            "suggested_category": category,
            "rule_score": score,
            "label_evidence": evidence,

            "category": "",
            "annotation_method": "weak_supervision",
            "review_status": "pending",

            "usage_permission": "pending_review",
            "privacy_review": "pending",

            "quoted_text_removed": quote_removed,
            "forwarded_content_fallback": fallback,

            "original_content_hash": original_hash,

            "content_hash": content_hash(
                title,
                content
            ),

            "word_count": len(content.split()),

            "message_id": email["message_id"],
            "references": email["references"],
            "in_reply_to": email["in_reply_to"]
        })

    except Exception as error:

        processing_errors.append({
            "sample_id": sample_id,
            "error_type": type(error).__name__
        })

    if index % 100 == 0:

        print(
            f"Processed {index}/{len(files)} files"
        )


df = pd.DataFrame(records)

if df.empty:
    raise RuntimeError("No usable documents found.")


# ==========================================
# 11. EXACT DEDUPLICATION
# ==========================================

before_deduplication = len(df)

duplicate_audit = []

for hash_value, group in df.groupby(
    "original_content_hash",
    sort=False
):

    if len(group) > 1:

        duplicate_audit.append({

            "content_hash": hash_value,

            "sample_ids": json.dumps(
                group["sample_id"].tolist()
            ),

            "annotation_variants": json.dumps(
                group["original_annotations"]
                .tolist()
            ),

            "suggested_categories": json.dumps(
                group["suggested_category"]
                .tolist()
            )
        })


# Merge annotation evidence before retaining
# one representative per exact content hash.

representatives = []

for _, group in df.groupby(
    "original_content_hash",
    sort=False
):

    row = group.iloc[0].to_dict()

    merged_codes = set()
    merged_annotations = []

    for _, member in group.iterrows():

        merged_codes.update(
            json.loads(member["original_codes"])
        )

        merged_annotations.append({
            "sample_id": member["sample_id"],
            "annotations": json.loads(
                member["original_annotations"]
            )
        })

    row["original_codes"] = json.dumps(
        sorted(merged_codes)
    )

    row["original_annotations"] = json.dumps(
        merged_annotations
    )

    row["duplicate_source_ids"] = json.dumps(
        group["sample_id"].tolist()
    )

    row["duplicate_count"] = len(group)

    category, score, evidence = suggest_category(
        row["title"],
        row["content"],
        merged_codes
    )

    row["suggested_category"] = category
    row["rule_score"] = score
    row["label_evidence"] = evidence

    representatives.append(row)


df = pd.DataFrame(
    representatives
).reset_index(drop=True)

exact_duplicates_removed = (
    before_deduplication - len(df)
)


# ==========================================
# 12. UNION-FIND FOR DOCUMENT GROUPING
# ==========================================

parent = list(range(len(df)))


def find(x):

    while parent[x] != x:

        parent[x] = parent[parent[x]]
        x = parent[x]

    return x


def union(a, b):

    root_a = find(a)
    root_b = find(b)

    if root_a != root_b:
        parent[root_b] = root_a


# ==========================================
# 13. NEAR-DUPLICATE DETECTION
# ==========================================

texts = (
    df["title"] + " " + df["content"]
).tolist()

vectorizer = TfidfVectorizer(
    ngram_range=(1, 2),
    min_df=1,
    max_features=30000,
    sublinear_tf=True
)

vectors = vectorizer.fit_transform(texts)

neighbors = NearestNeighbors(
    metric="cosine",
    algorithm="brute",
    n_jobs=1
)

neighbors.fit(vectors)

distances, indices = neighbors.radius_neighbors(
    vectors,
    radius=1 - SIMILARITY_THRESHOLD,
    return_distance=True
)

near_duplicate_pairs = []

for i, (row_distances, row_indices) in enumerate(
    zip(distances, indices)
):

    for distance, j in zip(
        row_distances,
        row_indices
    ):

        j = int(j)

        if j <= i:
            continue

        similarity = 1 - float(distance)

        union(i, j)

        near_duplicate_pairs.append({

            "sample_a": df.iloc[i]["sample_id"],
            "sample_b": df.iloc[j]["sample_id"],

            "cosine_similarity": round(
                similarity, 4
            )
        })


# ==========================================
# 14. CONVERSATION GROUPING
# ==========================================

message_lookup = {}

for i, row in df.iterrows():

    message_id = row["message_id"]

    if message_id:

        if message_id in message_lookup:

            union(
                i,
                message_lookup[message_id]
            )

        else:
            message_lookup[message_id] = i


for i, row in df.iterrows():

    references = (
        row["references"]
        + " "
        + row["in_reply_to"]
    )

    reference_ids = re.findall(
        r"<[^>]+>",
        references
    )

    for reference in reference_ids:

        if reference in message_lookup:

            union(
                i,
                message_lookup[reference]
            )


# Group identical redacted text as well.

for _, group in df.groupby("content_hash"):

    group_indices = group.index.tolist()

    for index in group_indices[1:]:

        union(
            group_indices[0],
            index
        )


df["group_id"] = [
    f"enron_group_{find(i):05d}"
    for i in range(len(df))
]


# ==========================================
# 15. PRIVACY-SAFE EXPORT PREPARATION
# ==========================================

# Raw identifiers are not needed in the
# annotation dataset.

df = df.drop(
    columns=[
        "message_id",
        "references",
        "in_reply_to"
    ]
)

# Protect spreadsheet exports against
# accidental formula execution.

def spreadsheet_safe(value):

    if not isinstance(value, str):
        return value

    if value.lstrip().startswith(
        ("=", "+", "-", "@")
    ):
        return "'" + value

    return value


# ==========================================
# 16. GENERATE ANNOTATION QUEUE
# ==========================================

review_columns = [

    "sample_id",
    "title",
    "content",

    "suggested_category",
    "rule_score",
    "label_evidence",

    "original_codes",

    "category",
    "review_status",
    "privacy_review",
    "usage_permission",

    "group_id"
]

review_df = df[review_columns].copy()

review_df["review_notes"] = ""

# Prioritize uncertain documents.

review_df = review_df.sort_values(
    ["rule_score", "sample_id"]
)

for column in review_df.columns:

    review_df[column] = review_df[column].map(
        spreadsheet_safe
    )


# ==========================================
# 17. EXPORT DATA AND AUDIT REPORTS
# ==========================================

df.to_csv(
    PROCESSED / "enron_processed.csv",
    index=False,
    quoting=csv.QUOTE_ALL
)

review_df.to_csv(
    ANNOTATION / "enron_review_queue.csv",
    index=False,
    quoting=csv.QUOTE_ALL
)

pd.DataFrame(duplicate_audit).to_csv(
    PROCESSED / "enron_exact_duplicates.csv",
    index=False
)

pd.DataFrame(near_duplicate_pairs).to_csv(
    PROCESSED / "enron_near_duplicates.csv",
    index=False
)

pd.DataFrame(rejected).to_csv(
    PROCESSED / "enron_rejected.csv",
    index=False
)

pd.DataFrame(processing_errors).to_csv(
    PROCESSED / "enron_processing_errors.csv",
    index=False
)


# ==========================================
# 18. QUALITY REPORT
# ==========================================

group_sizes = df["group_id"].value_counts()

summary = {

    "raw_email_files": len(files),

    "rejected_short_documents": len(rejected),

    "processing_errors": len(processing_errors),

    "exact_duplicates_removed":
        exact_duplicates_removed,

    "processed_documents": len(df),

    "near_duplicate_pairs":
        len(near_duplicate_pairs),

    "conversation_and_similarity_groups":
        int(df["group_id"].nunique()),

    "largest_group_size":
        int(group_sizes.max()),

    "quoted_text_removed": int(
        df["quoted_text_removed"].sum()
    ),

    "forwarded_content_fallback": int(
        df["forwarded_content_fallback"].sum()
    ),

    "average_processed_word_count": round(
        float(df["word_count"].mean()), 2
    ),

    "median_processed_word_count": float(
        df["word_count"].median()
    ),

    "suggested_category_distribution":
        df["suggested_category"]
        .value_counts()
        .to_dict(),

    "redaction_counts": dict(redaction_counts),

    "verified_labels": 0,

    "privacy_review_completed": False,

    "ready_for_training": False
}

with open(
    PROCESSED / "enron_preprocessing_summary.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(summary, file, indent=4)

print("\n=== PREPROCESSING SUMMARY ===")

print(json.dumps(summary, indent=4))

print("\nENRON PREPROCESSING COMPLETED")

print(
    "Review queue:",
    ANNOTATION / "enron_review_queue.csv"
)