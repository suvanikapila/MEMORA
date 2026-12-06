import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from sklearn.model_selection import train_test_split

from sklearn.linear_model import (
    LinearRegression,
    Ridge,
    Lasso,
    ElasticNet
)

from sklearn.preprocessing import (
    PolynomialFeatures,
    StandardScaler
)

from sklearn.pipeline import Pipeline

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# Report directory
REPORT_DIR = (
    Path(__file__).resolve().parents[1]
    / "reports"
)

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# 1. Generate synthetic nonlinear data
rng = np.random.default_rng(42)

X = rng.uniform(-3, 3, size=(100, 1))

noise = rng.normal(0, 2, size=100)

y = (
    3
    + 2 * X[:, 0]
    + 1.5 * X[:, 0] ** 2
    + noise
)

# 2. Split data
X_train, X_test, y_train, y_test = (
    train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42
    )
)

# 3. Create reusable polynomial pipeline
def polynomial_model(degree, estimator):

    return Pipeline([
        ("polynomial", PolynomialFeatures(
            degree=degree,
            include_bias=False
        )),
        ("scaler", StandardScaler()),
        ("model", estimator)
    ])


# 4. Define models
models = {

    "Linear Regression":
        LinearRegression(),

    "Polynomial Degree 2":
        polynomial_model(
            2, LinearRegression()
        ),

    "Polynomial Degree 5":
        polynomial_model(
            5, LinearRegression()
        ),

    "Polynomial Degree 15":
        polynomial_model(
            15, LinearRegression()
        ),

    "Ridge":
        polynomial_model(
            15, Ridge(alpha=1.0)
        ),

    "Lasso":
        polynomial_model(
            15, Lasso(
                alpha=0.1,
                max_iter=50000
            )
        ),

    "Elastic Net":
        polynomial_model(
            15, ElasticNet(
                alpha=0.1,
                l1_ratio=0.5,
                max_iter=50000
            )
        )
}

results = []

# 5. Train and evaluate
for name, model in models.items():

    model.fit(X_train, y_train)

    train_predictions = model.predict(X_train)

    test_predictions = model.predict(X_test)

    results.append({

        "model": name,

        "train_r2": r2_score(
            y_train,
            train_predictions
        ),

        "test_r2": r2_score(
            y_test,
            test_predictions
        ),

        "mae": mean_absolute_error(
            y_test,
            test_predictions
        ),

        "rmse": np.sqrt(
            mean_squared_error(
                y_test,
                test_predictions
            )
        )
    })

# 6. Display comparison
results_df = pd.DataFrame(results)

print("\n===== REGRESSION COMPARISON =====")

print(
    results_df.round(4).to_string(index=False)
)

results_df.to_csv(
    REPORT_DIR / "regression_comparison.csv",
    index=False
)

# 7. Plot model predictions
X_plot = np.linspace(
    -3, 3, 300
).reshape(-1, 1)

plt.figure(figsize=(12, 7))

plt.scatter(
    X_train[:, 0],
    y_train,
    label="Training data",
    alpha=0.6
)

plt.scatter(
    X_test[:, 0],
    y_test,
    label="Test data",
    marker="x"
)

selected_models = [
    "Linear Regression",
    "Polynomial Degree 2",
    "Polynomial Degree 15",
    "Ridge"
]

for name in selected_models:

    predictions = models[name].predict(X_plot)

    plt.plot(
        X_plot[:, 0],
        predictions,
        label=name
    )

plt.xlabel("Input feature")
plt.ylabel("Target value")
plt.title("Model Complexity and Regularization")
plt.legend()
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "regression_comparison.png",
    dpi=150
)

plt.close()

print("\nExperiment completed successfully!")

print("Reports saved in:", REPORT_DIR)