from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ML_DIR = Path(__file__).resolve().parents[1]

DATASET_PATH = (
    ML_DIR / "datasets" / "information_dataset.csv"
)

REPORT_DIR = ML_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATASET_PATH)

print("\n===== DATASET OVERVIEW =====")
print("Shape:", df.shape)
print("Columns:", df.columns.tolist())

print("\n===== DATA TYPES =====")
print(df.dtypes)

print("\n===== MISSING VALUES =====")
print(df.isnull().sum())

print("\n===== EMPTY TEXT =====")
for column in ["title", "content"]:
    empty = df[column].fillna("").str.strip().eq("")
    print(column, ":", empty.sum())

print("\n===== DUPLICATES =====")
print("Duplicate rows:", df.duplicated().sum())

print(
    "Duplicate text:",
    df.duplicated(
        subset=["title", "content"]
    ).sum()
)

print("\n===== CATEGORY DISTRIBUTION =====")
print(df["category"].value_counts())

print("\n===== SOURCE DISTRIBUTION =====")
print(df["source"].value_counts())

# Combine title and content
df["text"] = (
    df["title"].fillna("")
    + " "
    + df["content"].fillna("")
)

# Calculate text statistics
df["character_count"] = df["text"].str.len()

df["word_count"] = (
    df["text"].str.split().str.len()
)

print("\n===== TEXT STATISTICS =====")

print(
    df[["character_count", "word_count"]]
    .describe()
)

print("\n===== AVERAGE WORDS PER CATEGORY =====")

print(
    df.groupby("category")["word_count"].mean()
)

print("\n===== SOURCE VS CATEGORY =====")

print(
    pd.crosstab(
        df["category"],
        df["source"]
    )
)

# Category distribution chart
plt.figure(figsize=(9, 5))

df["category"].value_counts().plot(
    kind="bar"
)

plt.title("Category Distribution")
plt.xlabel("Category")
plt.ylabel("Number of Samples")
plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "category_distribution.png",
    dpi=150
)

plt.close()

# Word count distribution chart
plt.figure(figsize=(9, 5))

plt.hist(
    df["word_count"],
    bins=10,
    edgecolor="black"
)

plt.title("Text Length Distribution")
plt.xlabel("Number of Words")
plt.ylabel("Frequency")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "word_count_distribution.png",
    dpi=150
)

plt.close()

print("\nEDA completed successfully.")
print("Reports saved in:", REPORT_DIR)