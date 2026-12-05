
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.app.models.information import Information
from backend.app.utils.hashing import generate_content_hash
from backend.app.exceptions import DuplicateNoteError


def serialize_note(note: Information) -> dict:

    return {
        "title": note.title,
        "content": note.content,
        "source": note.source,
        "created_at": note.created_at,
        "updated_at": note.updated_at
    }


def find_owned_note(
    db: Session,
    note_id: int,
    user_id: int
) -> Information | None:

    statement = select(Information).where(
        Information.note_id == note_id,
        Information.user_id == user_id
    )

    return db.scalar(statement)


def commit_changes(db: Session):

    try:

        db.commit()

    except IntegrityError as error:

        db.rollback()

        if (
            getattr(error.orig.diag, "constraint_name", None)
            == "uq_user_content_hash"
        ):
            raise DuplicateNoteError(
                "Information already exists"
            ) from error

        raise

    except Exception:

        db.rollback()
        raise


def create_note(
    db: Session,
    data: dict,
    user_id: int
) -> dict:

    note = Information(
        user_id=user_id,
        title=data["title"],
        content=data["content"],
        source=data["source"],
        content_hash=generate_content_hash(data)
    )

    db.add(note)

    commit_changes(db)

    db.refresh(note)

    return {
        "note_id": note.note_id,
        "data": serialize_note(note)
    }


def retrieve_note(
    db: Session,
    note_id: int,
    user_id: int
) -> dict | None:

    note = find_owned_note(db, note_id, user_id)

    if note is None:
        return None

    return {
        "note_id": note.note_id,
        "data": serialize_note(note)
    }


def list_notes(
    db: Session,
    user_id: int,
    source: str | None = None,
    limit: int = 10
) -> list:

    statement = select(Information).where(
        Information.user_id == user_id
    )

    if source is not None:

        statement = statement.where(
            Information.source == source
        )

    statement = statement.order_by(
        Information.note_id
    ).limit(limit)

    notes = db.scalars(statement).all()

    return [
        {
            "note_id": note.note_id,
            **serialize_note(note)
        }
        for note in notes
    ]


def replace_note(
    db: Session,
    note_id: int,
    data: dict,
    user_id: int
) -> dict | None:

    note = find_owned_note(db, note_id, user_id)

    if note is None:
        return None

    new_hash = generate_content_hash(data)

    if note.content_hash != new_hash:

        note.title = data["title"]
        note.content = data["content"]
        note.source = data["source"]
        note.content_hash = new_hash

        commit_changes(db)

        db.refresh(note)

    return {
        "note_id": note.note_id,
        "data": serialize_note(note)
    }


def patch_note(
    db: Session,
    note_id: int,
    data: dict,
    user_id: int
) -> dict | None:

    note = find_owned_note(db, note_id, user_id)

    if note is None:
        return None

    existing_data = {
        "title": note.title,
        "content": note.content,
        "source": note.source
    }

    updated_data = {
        **existing_data,
        **data
    }

    return replace_note(
        db,
        note_id,
        updated_data,
        user_id
    )


def delete_note(
    db: Session,
    note_id: int,
    user_id: int
) -> bool:

    note = find_owned_note(db, note_id, user_id)

    if note is None:
        return False

    db.delete(note)

    commit_changes(db)

    return True
