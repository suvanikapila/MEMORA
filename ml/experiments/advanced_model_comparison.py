import json
import time
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

from sklearn.model_selection import (
    train_test_split,
    StratifiedKFold,
    cross_validate,
    GridSearchCV
)

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer

from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC, SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier

from sklearn.ensemble import (
    RandomForestClassifier,
    AdaBoostClassifier,
    GradientBoostingClassifier
)


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

RANDOM_STATE = 42

ML_DIR = Path(__file__).resolve().parents[1]

DATASET_PATH = (
    ML_DIR / "datasets" / "information_dataset.csv"
)

REPORT_DIR = ML_DIR / "reports"
ARTIFACT_DIR = ML_DIR / "artifacts"

REPORT_DIR.mkdir(parents=True, exist_ok=True)
ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

start_time = time.perf_counter()


# ==========================================
# 2. LOAD DATASET
# ==========================================

df = pd.read_csv(DATASET_PATH)

X = (
    df["title"].fillna("")
    + " "
    + df["content"].fillna("")
)

y = df["category"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=RANDOM_STATE,
    stratify=y
)

print("\n===== DATASET INFORMATION =====")

print("Total samples:", len(df))
print("Development samples:", len(X_train))
print("Excluded test samples:", len(X_test))
print("Categories:", y.nunique())


# ==========================================
# 3. CROSS-VALIDATION CONFIGURATION
# ==========================================

cv = StratifiedKFold(
    n_splits=4,
    shuffle=True,
    random_state=RANDOM_STATE
)

scoring = {
    "accuracy": "accuracy",
    "macro_f1": "f1_macro"
}


# ==========================================
# 4. DEFINE CLASSIFICATION MODELS
# ==========================================

models = {

    "Naive Bayes": MultinomialNB(
        alpha=1.0
    ),

    "Logistic Regression": LogisticRegression(
        C=1.0,
        max_iter=2000,
        random_state=RANDOM_STATE
    ),

    "Linear SVM": LinearSVC(
        C=1.0,
        max_iter=5000,
        random_state=RANDOM_STATE
    ),

    "RBF SVM": SVC(
        kernel="rbf",
        C=1.0,
        gamma="scale"
    ),

    "Decision Tree": DecisionTreeClassifier(
        max_depth=10,
        random_state=RANDOM_STATE
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=100,
        random_state=RANDOM_STATE,
        n_jobs=1
    ),

    "KNN": KNeighborsClassifier(
        n_neighbors=5,
        weights="distance",
        metric="cosine",
        algorithm="brute"
    ),

    "AdaBoost": AdaBoostClassifier(
        n_estimators=50,
        random_state=RANDOM_STATE
    ),

    "Gradient Boosting": GradientBoostingClassifier(
        n_estimators=100,
        learning_rate=0.1,
        random_state=RANDOM_STATE
    )
}


# ==========================================
# 5. CREATE REUSABLE PIPELINE
# ==========================================

def create_pipeline(classifier):

    return Pipeline([

        ("vectorizer", TfidfVectorizer(
            ngram_range=(1, 2),
            min_df=1,
            sublinear_tf=False
        )),

        ("classifier", classifier)

    ])


# ==========================================
# 6. BASELINE MODEL COMPARISON
# ==========================================

baseline_results = []

print("\n===== BASELINE MODEL TRAINING =====")

for name, classifier in models.items():

    print("Evaluating:", name, flush=True)

    pipeline = create_pipeline(classifier)

    scores = cross_validate(
        pipeline,
        X_train,
        y_train,
        cv=cv,
        scoring=scoring,
        return_train_score=True,
        n_jobs=1,
        error_score="raise"
    )

    train_f1 = scores["train_macro_f1"].mean()
    validation_f1 = scores["test_macro_f1"].mean()

    baseline_results.append({

        "model": name,

        "train_macro_f1": train_f1,

        "cv_accuracy": scores[
            "test_accuracy"
        ].mean(),

        "cv_macro_f1": validation_f1,

        "std_macro_f1": scores[
            "test_macro_f1"
        ].std(),

        "generalization_gap": (
            train_f1 - validation_f1
        ),

        "mean_fit_time": scores[
            "fit_time"
        ].mean(),

        "mean_score_time": scores[
            "score_time"
        ].mean()
    })


baseline_df = pd.DataFrame(
    baseline_results
).sort_values(
    "cv_macro_f1",
    ascending=False
).reset_index(drop=True)

print("\n===== BASELINE COMPARISON =====")

print(
    baseline_df.round(4).to_string(index=False)
)

baseline_df.to_csv(
    REPORT_DIR / "advanced_baseline_comparison.csv",
    index=False
)


# ==========================================
# 7. HYPERPARAMETER SEARCH SPACES
# ==========================================

common_grid = {

    "vectorizer__ngram_range": [
        (1, 1),
        (1, 2)
    ],

    "vectorizer__sublinear_tf": [
        True,
        False
    ]
}


model_grids = {

    "Naive Bayes": {

        "classifier__alpha": [
            0.01, 0.1, 0.5, 1.0
        ]
    },

    "Logistic Regression": {

        "classifier__C": [
            0.1, 1, 10, 100
        ]
    },

    "Linear SVM": {

        "classifier__C": [
            0.01, 0.1, 1, 10
        ]
    },

    "RBF SVM": {

        "classifier__C": [
            0.1, 1, 10
        ],

        "classifier__gamma": [
            "scale", 0.1, 1
        ]
    },

    "Decision Tree": {

        "classifier__max_depth": [
            5, 10, None
        ],

        "classifier__min_samples_leaf": [
            1, 2, 4
        ],

        "classifier__criterion": [
            "gini", "entropy"
        ]
    },

    "Random Forest": {

        "classifier__n_estimators": [
            50, 100
        ],

        "classifier__max_depth": [
            10, None
        ],

        "classifier__min_samples_leaf": [
            1, 2
        ]
    },

    "KNN": {

        "classifier__n_neighbors": [
            3, 5, 7, 9
        ],

        "classifier__weights": [
            "uniform", "distance"
        ]
    },

    "AdaBoost": {

        "classifier__n_estimators": [
            25, 50, 100
        ],

        "classifier__learning_rate": [
            0.1, 0.5, 1.0
        ]
    },

    "Gradient Boosting": {

        "classifier__n_estimators": [
            50, 100
        ],

        "classifier__learning_rate": [
            0.05, 0.1
        ],

        "classifier__max_depth": [
            1, 3
        ]
    }
}


# ==========================================
# 8. SELECT TOP THREE MODELS
# ==========================================

top_models = baseline_df.head(3)[
    "model"
].tolist()

print("\n===== SELECTED FOR OPTIMIZATION =====")

for name in top_models:
    print(name)


# ==========================================
# 9. HYPERPARAMETER OPTIMIZATION
# ==========================================

tuned_results = []
best_estimators = {}

for name in top_models:

    print("\nOptimizing:", name, flush=True)

    pipeline = create_pipeline(
        models[name]
    )

    param_grid = {
        **common_grid,
        **model_grids[name]
    }

    search = GridSearchCV(

        estimator=pipeline,

        param_grid=param_grid,

        cv=cv,

        scoring=scoring,

        refit="macro_f1",

        return_train_score=True,

        n_jobs=1,

        error_score="raise"
    )

    search.fit(X_train, y_train)

    best_index = search.best_index_
    results = search.cv_results_

    baseline_f1 = baseline_df.loc[
        baseline_df["model"] == name,
        "cv_macro_f1"
    ].iloc[0]

    tuned_f1 = search.best_score_

    train_f1 = results[
        "mean_train_macro_f1"
    ][best_index]

    tuned_results.append({

        "model": name,

        "baseline_macro_f1": baseline_f1,

        "tuned_macro_f1": tuned_f1,

        "improvement": (
            tuned_f1 - baseline_f1
        ),

        "tuned_accuracy": results[
            "mean_test_accuracy"
        ][best_index],

        "train_macro_f1": train_f1,

        "std_macro_f1": results[
            "std_test_macro_f1"
        ][best_index],

        "generalization_gap": (
            train_f1 - tuned_f1
        ),

        "configurations_tested": len(
            results["params"]
        ),

        "best_parameters": json.dumps(
            search.best_params_,
            default=str
        )
    })

    best_estimators[name] = (
        search.best_estimator_
    )

    print("Best CV Macro-F1:", round(
        tuned_f1, 4
    ))

    print("Best parameters:", search.best_params_)

    safe_name = (
        name.lower().replace(" ", "_")
    )

    pd.DataFrame(results).to_csv(

        REPORT_DIR
        / f"{safe_name}_grid_search.csv",

        index=False
    )


# ==========================================
# 10. TUNED MODEL COMPARISON
# ==========================================

tuned_df = pd.DataFrame(
    tuned_results
).sort_values(
    "tuned_macro_f1",
    ascending=False
).reset_index(drop=True)

print("\n===== TUNED MODEL COMPARISON =====")

display_columns = [

    "model",
    "baseline_macro_f1",
    "tuned_macro_f1",
    "improvement",
    "tuned_accuracy",
    "generalization_gap",
    "configurations_tested"
]

print(
    tuned_df[display_columns]
    .round(4)
    .to_string(index=False)
)

tuned_df.to_csv(
    REPORT_DIR / "tuned_model_comparison.csv",
    index=False
)


# ==========================================
# 11. SELECT AND SAVE CANDIDATE MODEL
# ==========================================

best_name = tuned_df.iloc[0]["model"]

best_model = best_estimators[best_name]

best_score = float(
    tuned_df.iloc[0]["tuned_macro_f1"]
)

model_path = (
    ARTIFACT_DIR / "candidate_classifier.joblib"
)

joblib.dump(best_model, model_path)

metadata = {

    "model_name": best_name,

    "cv_macro_f1": best_score,

    "cv_folds": 4,

    "training_samples": len(X_train),

    "categories": sorted(y_train.unique().tolist()),

    "best_parameters": json.loads(
        tuned_df.iloc[0]["best_parameters"]
    ),

    "status": "development_candidate",

    "dataset_type": "synthetic",

    "independent_evaluation_completed": False
}

with open(
    ARTIFACT_DIR / "candidate_metadata.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        metadata,
        file,
        indent=4
    )

print("\n===== SELECTED CANDIDATE =====")

print("Model:", best_name)

print("Development CV Macro-F1:", round(
    best_score, 4
))

print("Saved to:", model_path)


# ==========================================
# 12. GENERATE VISUALIZATION REPORTS
# ==========================================

# Baseline comparison

plt.figure(figsize=(12, 7))

plt.barh(
    baseline_df["model"],
    baseline_df["cv_macro_f1"],
    xerr=baseline_df["std_macro_f1"],
    capsize=4
)

plt.gca().invert_yaxis()

plt.xlabel("Mean CV Macro-F1")
plt.ylabel("Classification Algorithm")
plt.title("MEMORA - Advanced Model Comparison")
plt.xlim(0, 1)

plt.tight_layout()

plt.savefig(
    REPORT_DIR / "advanced_model_comparison.png",
    dpi=150
)

plt.close()


# Generalization gap

plt.figure(figsize=(12, 7))

positions = np.arange(len(baseline_df))

width = 0.35

plt.bar(
    positions - width / 2,
    baseline_df["train_macro_f1"],
    width,
    label="Training Macro-F1"
)

plt.bar(
    positions + width / 2,
    baseline_df["cv_macro_f1"],
    width,
    label="Validation Macro-F1"
)

plt.xticks(
    positions,
    baseline_df["model"],
    rotation=35,
    ha="right"
)

plt.ylabel("Macro-F1")
plt.title("MEMORA - Generalization Analysis")
plt.legend()
plt.ylim(0, 1.05)

plt.tight_layout()

plt.savefig(
    REPORT_DIR / "generalization_analysis.png",
    dpi=150
)

plt.close()


# Hyperparameter optimization improvement

plt.figure(figsize=(10, 6))

positions = np.arange(len(tuned_df))

plt.bar(
    positions - width / 2,
    tuned_df["baseline_macro_f1"],
    width,
    label="Before tuning"
)

plt.bar(
    positions + width / 2,
    tuned_df["tuned_macro_f1"],
    width,
    label="After tuning"
)

plt.xticks(
    positions,
    tuned_df["model"]
)

plt.ylabel("CV Macro-F1")
plt.title("Hyperparameter Optimization Results")
plt.legend()
plt.ylim(0, 1.05)

plt.tight_layout()

plt.savefig(
    REPORT_DIR / "tuning_improvement.png",
    dpi=150
)

plt.close()


# ==========================================
# 13. SAMPLE PREDICTIONS
# ==========================================

sample_documents = [

    "Prepare your resume for the upcoming recruitment drive.",

    "Revise machine learning algorithms for the semester exam.",

    "Pay the electricity bill before Monday.",

    "Discuss project progress with the team tomorrow.",

    "Buy vegetables and groceries this evening.",

    "The website will be unavailable during maintenance.",

    "xyzunknownword"
]

print("\n===== SAMPLE PREDICTIONS =====")

for text in sample_documents:

    prediction = best_model.predict([text])[0]

    vectorizer = best_model.named_steps[
        "vectorizer"
    ]

    vector = vectorizer.transform([text])

    print("\nText:", text)
    print("Category:", prediction)

    print(
        "Recognized features:",
        vector.nnz
    )

    if vector.nnz == 0:

        print(
            "Warning: No recognized vocabulary."
        )


# ==========================================
# 14. EXPERIMENT SUMMARY
# ==========================================

elapsed_time = (
    time.perf_counter() - start_time
)

print("\n===== EXPERIMENT COMPLETED =====")

print(
    "Total runtime:",
    round(elapsed_time, 2),
    "seconds"
)

print("Reports saved in:", REPORT_DIR)

print("Candidate artifacts saved in:", ARTIFACT_DIR)

print(
    "Previous test set was not used "
    "for optimization or evaluation."
)