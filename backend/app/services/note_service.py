
import logging

from datetime import datetime, timezone

from sqlalchemy import select, func, update
from sqlalchemy.exc import IntegrityError

from backend.app.models.information import Information
from backend.app.utils.hashing import generate_content_hash
from backend.app.exceptions import DuplicateNoteError
from backend.app.services.ml_service import ml_service


logger = logging.getLogger("memora.notes")


def serialize_note(note):

    return {
        "title": note.title,
        "content": note.content,
        "source": note.source,
        "created_at": note.created_at,
        "updated_at": note.updated_at,

        # External integration metadata

        "external_provider": note.external_provider,
        "external_account": note.external_account,
        "external_id": note.external_id,
        "external_metadata": note.external_metadata,
        "synced_at": note.synced_at,

        # ML classification metadata

        "classification": {
            "predicted_category": note.predicted_category,
            "confidence": note.confidence,
            "confidence_margin": note.confidence_margin,
            "classification_status": note.classification_status,
            "classification_reason": note.classification_reason,
            "recognized_features": note.recognized_features,
            "model_version": note.model_version,
            "classified_at": note.classified_at,
            "inference_latency_ms": note.inference_latency_ms,
            "user_category": note.user_category,
            "effective_category": note.effective_category,
        },
    }


def build_response(note):

    return {
        "note_id": note.note_id,
        "data": serialize_note(note),
    }


def find_owned_note(db, note_id, user_id):

    statement = select(Information).where(
        Information.note_id == note_id,
        Information.user_id == user_id,
    )

    return db.scalar(statement)


def commit_changes(db):

    try:

        db.commit()

    except IntegrityError as error:

        db.rollback()

        constraint = getattr(
            getattr(error.orig, "diag", None),
            "constraint_name",
            None,
        )

        if constraint == "uq_user_content_hash":

            raise DuplicateNoteError(
                "Information already exists"
            ) from error

        raise

    except Exception:

        db.rollback()
        raise


def reset_classification(note):

    note.predicted_category = None
    note.confidence = None
    note.confidence_margin = None
    note.classification_status = "pending"
    note.classification_reason = None
    note.recognized_features = None
    note.model_version = None
    note.classified_at = None
    note.inference_latency_ms = None


def classify_and_persist(db, note):

    note_id = note.note_id
    user_id = note.user_id
    original_hash = note.content_hash

    result = ml_service.classify(
        note.title,
        note.content,
    )

    try:

        statement = (
            update(Information)
            .where(
                Information.note_id == note_id,
                Information.user_id == user_id,
                Information.content_hash == original_hash,
            )
            .values(
                predicted_category=result["category"],
                confidence=result["confidence"],
                confidence_margin=result["margin"],
                classification_status=result["status"],
                classification_reason=result["reason"],
                recognized_features=result["recognized_features"],
                model_version=result["model_version"],
                classified_at=datetime.now(timezone.utc),
                inference_latency_ms=result["latency_ms"],
            )
        )

        db.execute(statement)
        db.commit()

    except Exception as error:

        db.rollback()

        logger.error(
            "Classification persistence failed | "
            "note_id=%s | error=%s",
            note_id,
            type(error).__name__,
        )

    db.expire_all()

    return find_owned_note(
        db, note_id, user_id
    )


def create_note(db, data, user_id):

    note = Information(
        user_id=user_id,
        title=data["title"],
        content=data["content"],
        source=data["source"],
        content_hash=generate_content_hash(data),
        classification_status="pending",
    )

    db.add(note)

    # Persist original information first.

    commit_changes(db)
    db.refresh(note)

    # Perform inference separately.

    note = classify_and_persist(db, note)

    if note is None:

        raise RuntimeError(
            "Information no longer exists"
        )

    return build_response(note)


def retrieve_note(db, note_id, user_id):

    note = find_owned_note(
        db, note_id, user_id
    )

    if note is None:
        return None

    return build_response(note)


def list_notes(
    db,
    user_id,
    source=None,
    limit=10,
    category=None,
    classification_status=None,
):

    statement = select(Information).where(
        Information.user_id == user_id
    )

    if source is not None:

        statement = statement.where(
            Information.source == source
        )

    if category is not None:

        effective_category = func.coalesce(
            Information.user_category,
            Information.predicted_category,
            "unknown",
        )

        statement = statement.where(
            effective_category == category
        )

    if classification_status is not None:

        statement = statement.where(
            Information.classification_status
            == classification_status
        )

    statement = statement.order_by(
        Information.note_id
    ).limit(limit)

    notes = db.scalars(statement).all()

    return [
        {
            "note_id": note.note_id,
            **serialize_note(note),
        }
        for note in notes
    ]


def replace_note(db, note_id, data, user_id):

    note = find_owned_note(
        db, note_id, user_id
    )

    if note is None:
        return None

    # Imported records are controlled by their provider.
    # Prevent local edits from breaking external identity.

    if note.external_provider is not None:

        from fastapi import HTTPException

        raise HTTPException(
            status_code=409,
            detail=(
                "Imported information is managed by its "
                "external provider. Edit it at the source "
                "and synchronize again."
            ),
        )

    new_hash = generate_content_hash(data)

    if new_hash == note.content_hash:
        return build_response(note)

    content_changed = (
        note.title != data["title"]
        or note.content != data["content"]
    )

    note.title = data["title"]
    note.content = data["content"]
    note.source = data["source"]
    note.content_hash = new_hash

    if content_changed:

        reset_classification(note)

        # A correction may no longer apply.

        note.user_category = None

    commit_changes(db)
    db.refresh(note)

    if content_changed:

        note = classify_and_persist(db, note)

    if note is None:
        return None

    return build_response(note)


def patch_note(db, note_id, data, user_id):

    note = find_owned_note(
        db, note_id, user_id
    )

    if note is None:
        return None

    merged_data = {
        "title": note.title,
        "content": note.content,
        "source": note.source,
    }

    merged_data.update(data)

    return replace_note(
        db,
        note_id,
        merged_data,
        user_id,
    )


def delete_note(db, note_id, user_id):

    note = find_owned_note(
        db, note_id, user_id
    )

    if note is None:
        return False

    db.delete(note)
    commit_changes(db)

    return True


def reclassify_note(db, note_id, user_id):

    note = find_owned_note(
        db, note_id, user_id
    )

    if note is None:
        return None

    note = classify_and_persist(db, note)

    if note is None:
        return None

    return build_response(note)


def correct_category(
    db, note_id, user_id, category
):

    note = find_owned_note(
        db, note_id, user_id
    )

    if note is None:
        return None

    note.user_category = category

    commit_changes(db)
    db.refresh(note)

    return build_response(note)
