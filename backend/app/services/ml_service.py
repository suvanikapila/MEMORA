import logging
import math
import time
from pathlib import Path

import joblib
import numpy as np


logger = logging.getLogger("memora.ml")

PROJECT_ROOT = Path(__file__).resolve().parents[3]

MODEL_PATH = (
    PROJECT_ROOT
    / "ml"
    / "artifacts"
    / "memora_classifier.joblib"
)

EXPECTED_CLASSES = {
    "academic",
    "career",
    "finance",
    "meeting",
    "personal",
    "general",
}


class MLService:

    def __init__(self):
        self.bundle = None
        self.load_error = None

    @property
    def is_ready(self):
        return self.bundle is not None

    def load_model(self):
        if self.is_ready:
            return True

        try:
            if not MODEL_PATH.is_file():
                raise FileNotFoundError("Model artifact not found")

            bundle = joblib.load(MODEL_PATH)

            required_keys = {
                "model",
                "vectorizer",
                "model_name",
                "classes",
                "confidence_threshold",
                "margin_threshold",
                "model_version",
                "dataset_version",
            }

            if not isinstance(bundle, dict):
                raise ValueError("Invalid model bundle")

            if not required_keys.issubset(bundle):
                raise ValueError("Missing model bundle fields")

            if set(bundle["classes"]) != EXPECTED_CLASSES:
                raise ValueError("Unexpected classification categories")

            if set(bundle["model"].classes_) != EXPECTED_CLASSES:
                raise ValueError("Model classes do not match")

            if not callable(
                getattr(bundle["model"], "predict_proba", None)
            ):
                raise ValueError("Model does not support probabilities")

            if not callable(
                getattr(bundle["vectorizer"], "transform", None)
            ):
                raise ValueError("Invalid vectorizer")

            confidence_threshold = float(
                bundle["confidence_threshold"]
            )
            margin_threshold = float(bundle["margin_threshold"])

            if not (
                math.isfinite(confidence_threshold)
                and 0 <= confidence_threshold <= 1.01
            ):
                raise ValueError("Invalid confidence threshold")

            if not (
                math.isfinite(margin_threshold)
                and 0 <= margin_threshold <= 1
            ):
                raise ValueError("Invalid margin threshold")

            self.bundle = bundle
            self.load_error = None

            logger.info(
                "ML model loaded: %s | version=%s",
                bundle["model_name"],
                bundle["model_version"],
            )

            return True

        except Exception as error:
            self.bundle = None
            self.load_error = type(error).__name__

            logger.error(
                "ML model loading failed: %s",
                self.load_error,
            )

            return False

    def get_status(self):
        return {
            "ready": self.is_ready,
            "model_name": (
                self.bundle["model_name"]
                if self.is_ready else None
            ),
            "model_version": (
                self.bundle["model_version"]
                if self.is_ready else None
            ),
            "dataset_version": (
                self.bundle["dataset_version"]
                if self.is_ready else None
            ),
            "error": self.load_error,
        }

    def classify(self, title, content):
        start = time.perf_counter()

        result = {
            "category": "unknown",
            "confidence": None,
            "margin": None,
            "status": "failed",
            "recognized_features": 0,
            "reason": None,
            "model_version": None,
            "latency_ms": None,
        }

        try:
            if not self.is_ready:
                result["reason"] = "Model unavailable"
                return result

            bundle = self.bundle

            result["model_version"] = bundle["model_version"]

            text = f"{title or ''} {content or ''}".strip()

            if not text:
                result["status"] = "abstained"
                result["reason"] = "Empty input"
                return result

            vector = bundle["vectorizer"].transform([text])

            recognized_features = int(vector.nnz)

            result["recognized_features"] = recognized_features

            if recognized_features == 0:
                result["status"] = "abstained"
                result["reason"] = "No recognized vocabulary"
                return result

            probabilities = np.asarray(
                bundle["model"].predict_proba([text])[0],
                dtype=float,
            )

            classes = bundle["model"].classes_

            if (
                probabilities.shape != (len(classes),)
                or not np.all(np.isfinite(probabilities))
                or np.any(probabilities < 0)
                or np.any(probabilities > 1)
                or not np.isclose(probabilities.sum(), 1.0)
            ):
                raise ValueError("Invalid model probabilities")

            ranked_indices = np.argsort(probabilities)[::-1]

            best_index = ranked_indices[0]
            second_index = ranked_indices[1]

            confidence = float(probabilities[best_index])

            margin = float(
                probabilities[best_index]
                - probabilities[second_index]
            )

            result["confidence"] = confidence
            result["margin"] = margin

            if confidence < float(bundle["confidence_threshold"]):
                result["status"] = "abstained"
                result["reason"] = "Low confidence"

            elif margin < float(bundle["margin_threshold"]):
                result["status"] = "abstained"
                result["reason"] = "Ambiguous category"

            else:
                result["category"] = str(classes[best_index])
                result["status"] = "classified"

            return result

        except Exception as error:
            result["category"] = "unknown"
            result["confidence"] = None
            result["margin"] = None
            result["status"] = "failed"
            result["reason"] = "Inference failed"

            logger.error(
                "ML inference failed: %s",
                type(error).__name__,
            )

            return result

        finally:
            result["latency_ms"] = round(
                (time.perf_counter() - start) * 1000,
                3,
            )


ml_service = MLService()