from datetime import datetime, timezone
from unittest.mock import patch, MagicMock

import pytest

from backend.app.models.information import Information
from backend.app.services.note_service import (
    create_note,
    correct_category,
    classify_and_persist,
)


@pytest.fixture
def sample_note():

    now = datetime.now(timezone.utc)

    return Information(
        note_id=101,
        user_id=1,
        title="Placement opportunity",
        content="Submit your resume for recruitment.",
        source="email",
        content_hash="a" * 64,
        created_at=now,
        updated_at=now,
        predicted_category="career",
        confidence=0.85,
        confidence_margin=0.60,
        classification_status="classified",
        recognized_features=8,
        model_version="1.0.0",
        classified_at=now,
        inference_latency_ms=2.5,
        user_category=None,
    )


@pytest.fixture
def sample_response(sample_note):

    from backend.app.services.note_service import build_response

    return build_response(sample_note)


def test_ml_health(client):

    with patch(
        "backend.app.main.ml_service.get_status",
        return_value={
            "ready": True,
            "model_version": "1.0.0",
        },
    ):

        response = client.get("/ml/health")

        assert response.status_code == 200
        assert response.json()["ready"] is True


def test_ml_health_requires_authentication(anonymous_client):

    response = anonymous_client.get("/ml/health")

    assert response.status_code == 401


def test_ingestion_returns_classification(
    client, sample_response
):

    with patch(
        "backend.app.api.notes.create_note",
        return_value=sample_response,
    ):

        response = client.post(
            "/ingest",
            json={
                "title": "Placement opportunity",
                "content": "Submit your resume.",
                "source": "email",
            },
        )

        assert response.status_code == 201

        classification = response.json()[
            "data"
        ]["classification"]

        assert classification["predicted_category"] == "career"
        assert classification["classification_status"] == "classified"


def test_category_filter(client, mock_db):

    with patch(
        "backend.app.api.notes.list_notes",
        return_value=[],
    ) as mock_list:

        response = client.get(
            "/notes?category=career"
        )

        assert response.status_code == 200

        mock_list.assert_called_once_with(
            mock_db,
            1,
            source=None,
            limit=10,
            category="career",
            classification_status=None,
        )


def test_status_filter(client, mock_db):

    with patch(
        "backend.app.api.notes.list_notes",
        return_value=[],
    ) as mock_list:

        response = client.get(
            "/notes?classification_status=abstained"
        )

        assert response.status_code == 200

        mock_list.assert_called_once_with(
            mock_db,
            1,
            source=None,
            limit=10,
            category=None,
            classification_status="abstained",
        )


def test_invalid_category_filter(client):

    response = client.get(
        "/notes?category=invalid"
    )

    assert response.status_code == 422


def test_invalid_status_filter(client):

    response = client.get(
        "/notes?classification_status=invalid"
    )

    assert response.status_code == 422


def test_effective_category(sample_note):

    assert sample_note.effective_category == "career"

    sample_note.user_category = "academic"

    assert sample_note.effective_category == "academic"
    assert sample_note.predicted_category == "career"


def test_unknown_effective_category(sample_note):

    sample_note.predicted_category = None
    sample_note.user_category = None

    assert sample_note.effective_category == "unknown"


def test_category_correction(
    client, sample_response, mock_db
):

    sample_response["data"]["classification"][
        "user_category"
    ] = "academic"

    sample_response["data"]["classification"][
        "effective_category"
    ] = "academic"

    with patch(
        "backend.app.api.notes.correct_category",
        return_value=sample_response,
    ) as mock_correct:

        response = client.patch(
            "/notes/101/category",
            json={"category": "academic"},
        )

        assert response.status_code == 200

        classification = response.json()[
            "data"
        ]["classification"]

        assert classification["user_category"] == "academic"
        assert classification["predicted_category"] == "career"
        assert classification["effective_category"] == "academic"

        mock_correct.assert_called_once_with(
            mock_db, 101, 1, "academic"
        )


def test_remove_category_correction(
    client, sample_response, mock_db
):

    with patch(
        "backend.app.api.notes.correct_category",
        return_value=sample_response,
    ) as mock_correct:

        response = client.patch(
            "/notes/101/category",
            json={"category": None},
        )

        assert response.status_code == 200

        mock_correct.assert_called_once_with(
            mock_db, 101, 1, None
        )


def test_invalid_category_correction(client):

    response = client.patch(
        "/notes/101/category",
        json={"category": "invalid"},
    )

    assert response.status_code == 422


def test_reclassification(
    client, sample_response, mock_db
):

    with patch(
        "backend.app.api.notes.reclassify_note",
        return_value=sample_response,
    ) as mock_classify:

        response = client.post(
            "/notes/101/classify"
        )

        assert response.status_code == 200

        mock_classify.assert_called_once_with(
            mock_db, 101, 1
        )


def test_reclassification_not_owned(client, mock_db):

    with patch(
        "backend.app.api.notes.reclassify_note",
        return_value=None,
    ) as mock_classify:

        response = client.post(
            "/notes/999/classify"
        )

        assert response.status_code == 404

        mock_classify.assert_called_once_with(
            mock_db, 999, 1
        )


def test_correction_not_owned(client, mock_db):

    with patch(
        "backend.app.api.notes.correct_category",
        return_value=None,
    ) as mock_correct:

        response = client.patch(
            "/notes/999/category",
            json={"category": "career"},
        )

        assert response.status_code == 404

        mock_correct.assert_called_once_with(
            mock_db, 999, 1, "career"
        )


def test_unauthenticated_reclassification(
    anonymous_client
):

    response = anonymous_client.post(
        "/notes/101/classify"
    )

    assert response.status_code == 401


def test_unauthenticated_correction(
    anonymous_client
):

    response = anonymous_client.patch(
        "/notes/101/category",
        json={"category": "career"},
    )

    assert response.status_code == 401


def test_correction_preserves_prediction(sample_note):

    db = MagicMock()

    db.scalar.return_value = sample_note

    result = correct_category(
        db, 101, 1, "finance"
    )

    classification = result["data"]["classification"]

    assert classification["predicted_category"] == "career"
    assert classification["user_category"] == "finance"
    assert classification["effective_category"] == "finance"

    db.commit.assert_called_once()


def test_classification_persistence_failure(sample_note):

    db = MagicMock()

    db.execute.side_effect = RuntimeError(
        "Simulated database failure"
    )

    db.scalar.return_value = sample_note

    with patch(
        "backend.app.services.note_service.ml_service.classify",
        return_value={
            "category": "career",
            "confidence": 0.85,
            "margin": 0.60,
            "status": "classified",
            "reason": None,
            "recognized_features": 8,
            "model_version": "1.0.0",
            "latency_ms": 2.5,
        },
    ):

        result = classify_and_persist(
            db, sample_note
        )

        db.rollback.assert_called_once()

        assert result is sample_note
        assert result.content == sample_note.content


def test_original_information_committed_first(sample_note):

    db = MagicMock()

    data = {
        "title": sample_note.title,
        "content": sample_note.content,
        "source": sample_note.source,
    }

    def simulated_classification(session, note):

        session.commit.assert_called_once()

        assert note.title == data["title"]
        assert note.content == data["content"]

        return sample_note

    with patch(
        "backend.app.services.note_service.classify_and_persist",
        side_effect=simulated_classification,
    ):

        result = create_note(db, data, 1)

        assert result["note_id"] == 101
        db.add.assert_called_once()