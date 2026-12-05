from pathlib import Path

import pandas as pd

from sklearn.model_selection import (
    train_test_split,
    StratifiedKFold,
    cross_validate
)

from sklearn.feature_extraction.text import (
    CountVectorizer,
    TfidfVectorizer
)

from sklearn.dummy import DummyClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

ML_DIR = Path(__file__).resolve().parents[1]

DATASET_PATH = (
    ML_DIR / "datasets" / "information_dataset.csv"
)

REPORT_DIR = ML_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

RANDOM_STATE = 42

# 1. Load dataset
df = pd.read_csv(DATASET_PATH)

X = (
    df["title"].fillna("")
    + " "
    + df["content"].fillna("")
)

y = df["category"]

# 2. Create train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=RANDOM_STATE,
    stratify=y
)

# 3. Define model pipelines
models = {

    "Dummy Baseline": Pipeline([
        ("vectorizer", CountVectorizer()),
        ("classifier", DummyClassifier(
            strategy="most_frequent"
        ))
    ]),

    "BoW + Naive Bayes": Pipeline([
        ("vectorizer", CountVectorizer(
            ngram_range=(1, 2)
        )),
        ("classifier", MultinomialNB(
            alpha=1.0
        ))
    ]),

    "TF-IDF + Naive Bayes": Pipeline([
        ("vectorizer", TfidfVectorizer(
            ngram_range=(1, 2)
        )),
        ("classifier", MultinomialNB(
            alpha=1.0
        ))
    ]),

    "BoW + Logistic Regression": Pipeline([
        ("vectorizer", CountVectorizer(
            ngram_range=(1, 2)
        )),
        ("classifier", LogisticRegression(
            C=1.0,
            solver="lbfgs",
            max_iter=1000
        ))
    ]),

    "TF-IDF + Logistic Regression": Pipeline([
        ("vectorizer", TfidfVectorizer(
            ngram_range=(1, 2)
        )),
        ("classifier", LogisticRegression(
            C=1.0,
            solver="lbfgs",
            max_iter=1000
        ))
    ])
}

# 4. Configure cross-validation
cv = StratifiedKFold(
    n_splits=4,
    shuffle=True,
    random_state=RANDOM_STATE
)

scoring = {
    "accuracy": "accuracy",
    "f1": "f1_macro"
}

results = []

# 5. Train and compare models
for name, pipeline in models.items():

    print("\nTraining:", name)

    scores = cross_validate(
        pipeline,
        X_train,
        y_train,
        cv=cv,
        scoring=scoring,
        n_jobs=1
    )

    results.append({
        "model": name,

        "mean_accuracy":
            scores["test_accuracy"].mean(),

        "std_accuracy":
            scores["test_accuracy"].std(),

        "mean_macro_f1":
            scores["test_f1"].mean(),

        "std_macro_f1":
            scores["test_f1"].std(),

        "mean_fit_time":
            scores["fit_time"].mean()
    })

# 6. Compare results
results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="mean_macro_f1",
    ascending=False
)

print("\n===== MODEL COMPARISON =====")

print(
    results_df.round(4).to_string(index=False)
)

results_df.to_csv(
    REPORT_DIR / "model_comparison.csv",
    index=False
)

# 7. Select best model using cross-validation
best_model_name = results_df.iloc[0]["model"]

best_model = models[best_model_name]

# Train selected model on full training set
best_model.fit(X_train, y_train)

print("\nBest model:", best_model_name)

# 8. Predict new information
sample_texts = [

    "Submit your resume for the upcoming hiring drive.",

    "Revise neural networks for the semester examination.",

    "Transfer the monthly rent before Friday.",

    "Discuss the project milestones with the team.",

    "Buy groceries and vegetables tomorrow.",

    "The website will be unavailable due to maintenance.",

    "Prepare for the company recruitment assessment.",

    "xyzunknownword"
]

predictions = best_model.predict(sample_texts)

probabilities = best_model.predict_proba(
    sample_texts
)

print("\n===== SAMPLE PREDICTIONS =====")

for text, prediction, probability in zip(
    sample_texts,
    predictions,
    probabilities
):

    print("\nText:", text)
    print("Category:", prediction)

    print(
        "Highest class probability:",
        round(float(max(probability)), 4)
    )

print("\nModel comparison completed.")

print(
    "Report saved:",
    REPORT_DIR / "model_comparison.csv"
)

print(
    "Held-out test samples reserved:",
    len(X_test)
)