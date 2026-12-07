from unittest.mock import MagicMock

import numpy as np
import pytest

from backend.app.services.ml_service import MLService


@pytest.fixture
def service():
    instance = MLService()
    assert instance.load_model()
    return instance


def test_model_loading(service):
    assert service.is_ready is True


def test_model_status(service):
    status = service.get_status()

    assert status["ready"] is True
    assert status["model_version"] is not None
    assert status["model_name"] is not None


def test_repeated_model_loading(service):
    original_bundle = service.bundle

    assert service.load_model() is True
    assert service.bundle is original_bundle


@pytest.mark.parametrize(
    "title, content",
    [
        ("Placement", "Submit your resume for recruitment."),
        ("Exam", "Prepare for the semester examination."),
        ("Bill", "Pay the monthly electricity bill."),
        ("Meeting", "Attend the project discussion."),
        ("Shopping", "Buy groceries and vegetables."),
        ("Maintenance", "Website maintenance is scheduled."),
    ],
)
def test_valid_inference(service, title, content):
    result = service.classify(title, content)

    assert result["status"] in {
        "classified", "abstained"
    }

    assert result["category"] in {
        "academic",
        "career",
        "finance",
        "meeting",
        "personal",
        "general",
        "unknown",
    }

    assert result["latency_ms"] >= 0

    if result["confidence"] is not None:
        assert 0 <= result["confidence"] <= 1

    if result["margin"] is not None:
        assert 0 <= result["margin"] <= 1

    if result["status"] == "classified":
        assert result["category"] != "unknown"

    else:
        assert result["category"] == "unknown"


def test_empty_input(service):
    result = service.classify("", "")

    assert result["status"] == "abstained"
    assert result["category"] == "unknown"
    assert result["confidence"] is None


def test_whitespace_input(service):
    result = service.classify("   ", "   ")

    assert result["status"] == "abstained"


def test_unknown_vocabulary(service):
    result = service.classify(
        "zxqvbnm",
        "qzxvplkjhg",
    )

    assert result["status"] == "abstained"
    assert result["recognized_features"] == 0
    assert result["category"] == "unknown"


def test_unavailable_model():
    service = MLService()

    result = service.classify(
        "Meeting",
        "Attend the meeting tomorrow.",
    )

    assert result["status"] == "failed"
    assert result["category"] == "unknown"
    assert result["reason"] == "Model unavailable"


def test_missing_artifact(monkeypatch, tmp_path):

    monkeypatch.setattr(
        "backend.app.services.ml_service.MODEL_PATH",
        tmp_path / "missing.joblib",
    )

    service = MLService()

    assert service.load_model() is False
    assert service.is_ready is False


def test_invalid_model_bundle(monkeypatch):

    monkeypatch.setattr(
        "backend.app.services.ml_service.joblib.load",
        lambda path: {},
    )

    service = MLService()

    assert service.load_model() is False
    assert service.is_ready is False


@pytest.fixture
def controlled_service():

    service = MLService()

    model = MagicMock()

    model.classes_ = np.array([
        "academic",
        "career",
        "finance",
        "meeting",
        "personal",
        "general",
    ])

    vectorizer = MagicMock()
    vectorizer.transform.return_value.nnz = 5

    service.bundle = {
        "model": model,
        "vectorizer": vectorizer,
        "model_version": "test-version",
        "confidence_threshold": 0.60,
        "margin_threshold": 0.15,
    }

    return service


def test_high_confidence_prediction(controlled_service):

    controlled_service.bundle[
        "model"
    ].predict_proba.return_value = np.array([
        [0.05, 0.80, 0.05, 0.04, 0.03, 0.03]
    ])

    result = controlled_service.classify(
        "Placement", "Submit your resume"
    )

    assert result["status"] == "classified"
    assert result["category"] == "career"
    assert result["confidence"] == pytest.approx(0.80)


def test_low_confidence_abstention(controlled_service):

    controlled_service.bundle[
        "model"
    ].predict_proba.return_value = np.array([
        [0.30, 0.40, 0.10, 0.10, 0.05, 0.05]
    ])

    result = controlled_service.classify(
        "Important update", "Complete the work"
    )

    assert result["status"] == "abstained"
    assert result["reason"] == "Low confidence"


def test_low_margin_abstention(controlled_service):

    controlled_service.bundle[
        "confidence_threshold"
    ] = 0.40

    controlled_service.bundle[
        "model"
    ].predict_proba.return_value = np.array([
        [0.45, 0.50, 0.02, 0.01, 0.01, 0.01]
    ])

    result = controlled_service.classify(
        "Placement meeting", "Discuss recruitment"
    )

    assert result["status"] == "abstained"
    assert result["reason"] == "Ambiguous category"


def test_invalid_probabilities(controlled_service):

    controlled_service.bundle[
        "model"
    ].predict_proba.return_value = np.array([
        [np.nan, 0.80, 0.05, 0.05, 0.05, 0.05]
    ])

    result = controlled_service.classify(
        "Test", "Invalid probabilities"
    )

    assert result["status"] == "failed"
    assert result["confidence"] is None


def test_inference_exception(controlled_service):

    controlled_service.bundle[
        "model"
    ].predict_proba.side_effect = RuntimeError(
        "Simulated inference failure"
    )

    result = controlled_service.classify(
        "Test", "Failure recovery"
    )

    assert result["status"] == "failed"
    assert result["category"] == "unknown"
    assert result["reason"] == "Inference failed"