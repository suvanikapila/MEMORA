
import copy
import json
import random
import time
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    ConfusionMatrixDisplay,
)


# =====================================================
# 1. CONFIGURATION
# =====================================================

SEED = 42
BATCH_SIZE = 32
LEARNING_RATE = 0.001
MAX_EPOCHS = 100
PATIENCE = 10
MIN_DELTA = 0.0001

ROOT = Path(__file__).resolve().parents[2]

DATASET_PATH = (
    ROOT / "ml/datasets/information_dataset_v2.csv"
)

BENCHMARK_PATH = (
    ROOT / "ml/datasets/independent_benchmark.csv"
)

REPORT_DIR = ROOT / "ml/reports"
ARTIFACT_DIR = ROOT / "ml/artifacts"

REPORT_DIR.mkdir(parents=True, exist_ok=True)
ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

random.seed(SEED)
np.random.seed(SEED)
torch.manual_seed(SEED)

torch.set_num_threads(2)

DEVICE = torch.device("cpu")

print("Device:", DEVICE)


# =====================================================
# 2. LOAD DEVELOPMENT DATASET
# =====================================================

df = pd.read_csv(DATASET_PATH)

required_columns = {
    "title", "content", "category", "group_id"
}

assert required_columns.issubset(df.columns)
assert not df[list(required_columns)].isna().any().any()


def combine_text(data):
    return (
        data["title"].astype(str)
        + " "
        + data["content"].astype(str)
    )


texts = combine_text(df)
labels = df["category"]
groups = df["group_id"]

label_encoder = LabelEncoder()
y = label_encoder.fit_transform(labels)

classes = label_encoder.classes_

print("\nDataset size:", len(df))
print("Categories:", classes.tolist())
print("Unique groups:", groups.nunique())


# =====================================================
# 3. GROUP-AWARE TRAINING / VALIDATION SPLIT
# =====================================================

splitter = StratifiedGroupKFold(
    n_splits=4,
    shuffle=True,
    random_state=SEED,
)

train_idx, val_idx = next(
    splitter.split(texts, y, groups)
)

train_groups = set(groups.iloc[train_idx])
val_groups = set(groups.iloc[val_idx])

assert train_groups.isdisjoint(val_groups)

assert set(y[train_idx]) == set(range(len(classes)))
assert set(y[val_idx]) == set(range(len(classes)))

print("\nTraining samples:", len(train_idx))
print("Validation samples:", len(val_idx))
print("Group overlap:", len(train_groups & val_groups))


# =====================================================
# 4. TEXT VECTORIZATION
# =====================================================

vectorizer = TfidfVectorizer(
    ngram_range=(1, 1),
    min_df=1,
    sublinear_tf=True,
    max_features=5000,
    dtype=np.float32,
)

# Fit only on training data
X_train = vectorizer.fit_transform(
    texts.iloc[train_idx]
).toarray()

X_val = vectorizer.transform(
    texts.iloc[val_idx]
).toarray()

y_train = y[train_idx]
y_val = y[val_idx]

INPUT_DIM = X_train.shape[1]
NUM_CLASSES = len(classes)

print("\nVocabulary size:", INPUT_DIM)
print("Training matrix:", X_train.shape)
print("Validation matrix:", X_val.shape)


# =====================================================
# 5. CREATE PYTORCH DATASETS
# =====================================================

def create_loader(X, y, shuffle=False):

    X_tensor = torch.tensor(
        X, dtype=torch.float32
    )

    y_tensor = torch.tensor(
        y, dtype=torch.long
    )

    dataset = TensorDataset(
        X_tensor, y_tensor
    )

    return DataLoader(
        dataset,
        batch_size=BATCH_SIZE,
        shuffle=shuffle,
        num_workers=0,
        generator=torch.Generator().manual_seed(SEED),
    )


train_loader = create_loader(
    X_train, y_train, shuffle=True
)

val_loader = create_loader(
    X_val, y_val
)


# =====================================================
# 6. DEFINE NEURAL NETWORK
# =====================================================

class MemoraNeuralNetwork(nn.Module):

    def __init__(self, input_dim, num_classes):

        super().__init__()

        self.network = nn.Sequential(
            nn.Linear(input_dim, 128),
            nn.ReLU(),
            nn.Dropout(0.3),

            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Dropout(0.2),

            nn.Linear(64, num_classes),
        )

    def forward(self, x):

        return self.network(x)


model = MemoraNeuralNetwork(
    INPUT_DIM,
    NUM_CLASSES,
).to(DEVICE)

total_parameters = sum(
    p.numel()
    for p in model.parameters()
    if p.requires_grad
)

print("\nModel architecture:")
print(model)

print(
    "Trainable parameters:",
    f"{total_parameters:,}"
)


# =====================================================
# 7. LOSS FUNCTION AND OPTIMIZER
# =====================================================

criterion = nn.CrossEntropyLoss()

optimizer = torch.optim.AdamW(
    model.parameters(),
    lr=LEARNING_RATE,
    weight_decay=0.01,
)


# =====================================================
# 8. TRAINING AND EVALUATION FUNCTIONS
# =====================================================

def train_one_epoch():

    model.train()

    total_loss = 0.0
    all_predictions = []
    all_targets = []

    for X_batch, y_batch in train_loader:

        X_batch = X_batch.to(DEVICE)
        y_batch = y_batch.to(DEVICE)

        # Clear previous gradients
        optimizer.zero_grad()

        # Forward propagation
        logits = model(X_batch)

        # Calculate loss
        loss = criterion(logits, y_batch)

        # Backpropagation
        loss.backward()

        # Update parameters
        optimizer.step()

        total_loss += (
            loss.item() * len(y_batch)
        )

        predictions = logits.argmax(dim=1)

        all_predictions.extend(
            predictions.detach().cpu().tolist()
        )

        all_targets.extend(
            y_batch.cpu().tolist()
        )

    return {
        "loss": total_loss / len(train_loader.dataset),
        "accuracy": accuracy_score(
            all_targets, all_predictions
        ),
        "macro_f1": f1_score(
            all_targets,
            all_predictions,
            average="macro",
            labels=list(range(NUM_CLASSES)),
            zero_division=0,
        ),
    }


def evaluate(loader):

    model.eval()

    total_loss = 0.0
    all_predictions = []
    all_targets = []
    all_probabilities = []

    with torch.no_grad():

        for X_batch, y_batch in loader:

            X_batch = X_batch.to(DEVICE)
            y_batch = y_batch.to(DEVICE)

            logits = model(X_batch)

            loss = criterion(logits, y_batch)

            probabilities = torch.softmax(
                logits, dim=1
            )

            predictions = logits.argmax(dim=1)

            total_loss += (
                loss.item() * len(y_batch)
            )

            all_predictions.extend(
                predictions.cpu().tolist()
            )

            all_targets.extend(
                y_batch.cpu().tolist()
            )

            all_probabilities.extend(
                probabilities.cpu().tolist()
            )

    return {
        "loss": total_loss / len(loader.dataset),
        "accuracy": accuracy_score(
            all_targets, all_predictions
        ),
        "macro_f1": f1_score(
            all_targets,
            all_predictions,
            average="macro",
            labels=list(range(NUM_CLASSES)),
            zero_division=0,
        ),
        "predictions": np.array(all_predictions),
        "targets": np.array(all_targets),
        "probabilities": np.array(all_probabilities),
    }


# =====================================================
# 9. COMPLETE TRAINING LOOP
# =====================================================

history = []

best_val_loss = float("inf")
best_model_state = None
best_epoch = 0
epochs_without_improvement = 0

start_time = time.perf_counter()

print("\nStarting neural network training...\n")

for epoch in range(1, MAX_EPOCHS + 1):

    train_metrics = train_one_epoch()
    val_metrics = evaluate(val_loader)

    history.append({
        "epoch": epoch,
        "train_loss": train_metrics["loss"],
        "val_loss": val_metrics["loss"],
        "train_accuracy": train_metrics["accuracy"],
        "val_accuracy": val_metrics["accuracy"],
        "train_macro_f1": train_metrics["macro_f1"],
        "val_macro_f1": val_metrics["macro_f1"],
    })

    print(
        f"Epoch {epoch:03d} | "
        f"Train Loss: {train_metrics['loss']:.4f} | "
        f"Val Loss: {val_metrics['loss']:.4f} | "
        f"Train F1: {train_metrics['macro_f1']:.4f} | "
        f"Val F1: {val_metrics['macro_f1']:.4f}"
    )

    # Save the best model
    if val_metrics["loss"] < best_val_loss - MIN_DELTA:

        best_val_loss = val_metrics["loss"]

        best_model_state = copy.deepcopy(
            model.state_dict()
        )

        best_epoch = epoch

        epochs_without_improvement = 0

    else:

        epochs_without_improvement += 1

    # Early stopping
    if epochs_without_improvement >= PATIENCE:

        print("\nEarly stopping triggered.")
        break


training_seconds = time.perf_counter() - start_time

assert best_model_state is not None

# Restore best validation checkpoint
model.load_state_dict(best_model_state)

model.eval()

print("\nBest epoch:", best_epoch)
print("Best validation loss:", round(best_val_loss, 4))
print("Training seconds:", round(training_seconds, 2))


# =====================================================
# 10. SAVE TRAINING HISTORY AND LEARNING CURVES
# =====================================================

history_df = pd.DataFrame(history)

history_df.to_csv(
    REPORT_DIR / "dl_training_history.csv",
    index=False,
)

for metric in ["loss", "accuracy", "macro_f1"]:

    plt.figure(figsize=(9, 5))

    plt.plot(
        history_df["epoch"],
        history_df[f"train_{metric}"],
        label="Training",
    )

    plt.plot(
        history_df["epoch"],
        history_df[f"val_{metric}"],
        label="Validation",
    )

    plt.axvline(
        best_epoch,
        linestyle="--",
        label="Best checkpoint",
    )

    plt.xlabel("Epoch")
    plt.ylabel(metric.replace("_", " ").title())

    plt.title(
        f"MEMORA Neural Network - {metric}"
    )

    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        REPORT_DIR / f"dl_{metric}_curve.png",
        dpi=150,
    )

    plt.close()


# =====================================================
# 11. INDEPENDENT BENCHMARK EVALUATION
# =====================================================

# Benchmark is loaded only after model selection.

benchmark = pd.read_csv(BENCHMARK_PATH)

assert required_columns.issubset(benchmark.columns)
assert not benchmark[list(required_columns)].isna().any().any()

assert set(benchmark["group_id"]).isdisjoint(
    set(df["group_id"])
)

benchmark_texts = combine_text(benchmark)

X_test = vectorizer.transform(
    benchmark_texts
).toarray()

y_test = label_encoder.transform(
    benchmark["category"]
)

test_loader = create_loader(
    X_test, y_test
)

test_results = evaluate(test_loader)

predictions = test_results["predictions"]

metrics = {
    "model": "PyTorch MLP",
    "accuracy": float(
        accuracy_score(y_test, predictions)
    ),
    "macro_precision": float(
        precision_score(
            y_test,
            predictions,
            average="macro",
            zero_division=0,
        )
    ),
    "macro_recall": float(
        recall_score(
            y_test,
            predictions,
            average="macro",
            zero_division=0,
        )
    ),
    "macro_f1": float(
        f1_score(
            y_test,
            predictions,
            average="macro",
            zero_division=0,
        )
    ),
    "test_loss": float(test_results["loss"]),
    "training_seconds": training_seconds,
    "best_epoch": best_epoch,
    "epochs_completed": len(history),
    "trainable_parameters": total_parameters,
    "training_samples": len(train_idx),
    "validation_samples": len(val_idx),
    "benchmark_samples": len(benchmark),
    "dataset_type": "synthetic",
}

print("\n" + "=" * 55)
print("INDEPENDENT BENCHMARK RESULTS")
print("=" * 55)

print(json.dumps(metrics, indent=2))

print("\nClassification report:\n")

print(
    classification_report(
        y_test,
        predictions,
        labels=list(range(NUM_CLASSES)),
        target_names=classes,
        zero_division=0,
    )
)

report = classification_report(
    y_test,
    predictions,
    labels=list(range(NUM_CLASSES)),
    target_names=classes,
    output_dict=True,
    zero_division=0,
)

pd.DataFrame(report).transpose().to_csv(
    REPORT_DIR / "dl_classification_report.csv"
)

ConfusionMatrixDisplay.from_predictions(
    y_test,
    predictions,
    labels=list(range(NUM_CLASSES)),
    display_labels=classes,
    xticks_rotation=45,
    cmap="Blues",
)

plt.title("MEMORA Neural Network Confusion Matrix")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "dl_confusion_matrix.png",
    dpi=150,
)

plt.close()

benchmark_results = benchmark.copy()

benchmark_results["predicted_category"] = (
    label_encoder.inverse_transform(predictions)
)

benchmark_results["confidence"] = (
    test_results["probabilities"].max(axis=1)
)

benchmark_results["correct"] = (
    predictions == y_test
)

benchmark_results.to_csv(
    REPORT_DIR / "dl_benchmark_predictions.csv",
    index=False,
)


# =====================================================
# 12. COMPARE WITH EXISTING CLASSICAL ML MODEL
# =====================================================

comparison = [{
    "model": "PyTorch MLP",
    "accuracy": metrics["accuracy"],
    "macro_f1": metrics["macro_f1"],
}]

classical_path = (
    ARTIFACT_DIR / "memora_classifier.joblib"
)

if classical_path.exists():

    # Load only our trusted local artifact.
    classical_bundle = joblib.load(classical_path)

    classical_model = classical_bundle["model"]

    classical_predictions = classical_model.predict(
        benchmark_texts
    )

    comparison.append({
        "model": classical_bundle.get(
            "model_name", "Classical ML"
        ),
        "accuracy": accuracy_score(
            benchmark["category"],
            classical_predictions,
        ),
        "macro_f1": f1_score(
            benchmark["category"],
            classical_predictions,
            average="macro",
            zero_division=0,
        ),
    })

comparison_df = pd.DataFrame(comparison)

comparison_df.to_csv(
    REPORT_DIR / "dl_vs_classical_ml.csv",
    index=False,
)

print("\nCLASSICAL ML VS DEEP LEARNING\n")

print(comparison_df.to_string(index=False))

comparison_df.set_index("model")[
    ["accuracy", "macro_f1"]
].plot(
    kind="bar",
    figsize=(9, 5),
    ylim=(0, 1.05),
    rot=0,
)

plt.ylabel("Score")
plt.title("MEMORA: Classical ML vs Deep Learning")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "dl_vs_classical_ml.png",
    dpi=150,
)

plt.close()


# =====================================================
# 13. SAVE MODEL AND PREPROCESSING ARTIFACTS
# =====================================================

torch.save(
    model.state_dict(),
    ARTIFACT_DIR / "memora_neural_network.pt",
)

joblib.dump(
    {
        "vectorizer": vectorizer,
        "label_encoder": label_encoder,
        "input_dim": INPUT_DIM,
        "num_classes": NUM_CLASSES,
    },
    ARTIFACT_DIR / "memora_dl_preprocessing.joblib",
)

with open(
    REPORT_DIR / "dl_benchmark_metrics.json",
    "w",
    encoding="utf-8",
) as file:

    json.dump(metrics, file, indent=2)


# =====================================================
# 14. RELOAD AND VERIFY SAVED MODEL
# =====================================================

reloaded_model = MemoraNeuralNetwork(
    INPUT_DIM,
    NUM_CLASSES,
)

reloaded_model.load_state_dict(
    torch.load(
        ARTIFACT_DIR / "memora_neural_network.pt",
        map_location="cpu",
        weights_only=True,
    )
)

reloaded_model.eval()

sample_tensor = torch.tensor(
    X_test[:5],
    dtype=torch.float32,
)

with torch.no_grad():

    original_output = model(sample_tensor)
    reloaded_output = reloaded_model(sample_tensor)

assert torch.allclose(
    original_output,
    reloaded_output,
)

print("\nModel reload verification: PASSED")


# =====================================================
# 15. DEMONSTRATE INFERENCE
# =====================================================

samples = [
    "Submit your resume before the recruitment deadline.",
    "Prepare notes for the upcoming university examination.",
    "Pay the electricity bill before the due date.",
    "Attend the project discussion tomorrow at 10 AM.",
    "Buy groceries and vegetables this evening.",
    "The building maintenance work has been completed.",
    "xyz abc qwerty random gibberish",
]

print("\nSAMPLE PREDICTIONS\n")

for text in samples:

    features = vectorizer.transform([text])

    recognized_features = features.nnz

    tensor = torch.tensor(
        features.toarray(),
        dtype=torch.float32,
    )

    with torch.no_grad():

        logits = model(tensor)

        probabilities = torch.softmax(
            logits, dim=1
        )[0]

    confidence, predicted_index = (
        probabilities.max(dim=0)
    )

    category = classes[predicted_index.item()]

    print("Text:", text)
    print("Raw prediction:", category)
    print("Raw confidence:", round(confidence.item(), 4))
    print("Recognized features:", recognized_features)

    if recognized_features == 0:

        print("Warning: No recognized vocabulary.")

    print("-" * 50)


print("\nDEEP LEARNING EXPERIMENT COMPLETED")
