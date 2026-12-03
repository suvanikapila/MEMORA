
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.app.models.information import Information
from backend.app.utils.hashing import generate_content_hash
from backend.app.exceptions import DuplicateNoteError


# ---------------- TIME UTILITY ----------------

def get_current_time() -> datetime:
    return datetime.now(timezone.utc)


# ---------------- TEMPORARY STORAGE ----------------
# Will be removed after complete database migration

sample_notes = {
    1: {
        "title": "Technical Interview",
        "content": "Prepare ML concepts",
        "source": "note"
    },
    2: {
        "title": "Project Deadline",
        "content": "Submit project by Friday",
        "source": "email"
    },
    3: {
        "title": "Team Meeting",
        "content": "Meeting at 11 AM",
        "source": "calendar"
    }
}

for note in sample_notes.values():
    now = get_current_time()
    note["created_at"] = now
    note["updated_at"] = now


hash_index = {}

for note_id, note in sample_notes.items():
    content_hash = generate_content_hash(note)
    hash_index[content_hash] = note_id


# ---------------- DUPLICATE CHECK ----------------

def check_duplicate(
    content_hash: str,
    current_note_id: int
) -> None:

    existing_id = hash_index.get(content_hash)

    if existing_id is not None and existing_id != current_note_id:
        raise DuplicateNoteError(
            "Information already exists"
        )


# ---------------- SERIALIZATION ----------------

def serialize_note(note: Information) -> dict:

    return {
        "title": note.title,
        "content": note.content,
        "source": note.source,
        "created_at": note.created_at,
        "updated_at": note.updated_at
    }


# ---------------- CREATE (POST) ----------------
# PostgreSQL

def create_note(db: Session, data: dict) -> dict:

    content_hash = generate_content_hash(data)

    note = Information(
        title=data["title"],
        content=data["content"],
        source=data["source"],
        content_hash=content_hash
    )

    try:
        db.add(note)
        db.commit()

    except IntegrityError as error:
        db.rollback()

        if error.orig.diag.constraint_name == "information_content_hash_key":
            raise DuplicateNoteError(
                "Information already exists"
            ) from error

        raise

    db.refresh(note)

    return {
        "note_id": note.note_id,
        "data": serialize_note(note)
    }


# ---------------- RETRIEVE (GET) ----------------
# PostgreSQL

def retrieve_note(
    db: Session,
    note_id: int
) -> dict | None:

    note = db.get(Information, note_id)

    if note is None:
        return None

    return {
        "note_id": note.note_id,
        "data": serialize_note(note)
    }


# ---------------- LIST (GET) ----------------
# PostgreSQL

def list_notes(
    db: Session,
    source: str | None = None,
    limit: int = 10
) -> list:

    statement = select(Information)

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
    data: dict
) -> dict | None:

    note = db.get(Information, note_id)

    if note is None:
        return None

    new_hash = generate_content_hash(data)

    if note.content_hash != new_hash:

        note.title = data["title"]
        note.content = data["content"]
        note.source = data["source"]
        note.content_hash = new_hash

        try:
            db.commit()

        except IntegrityError as error:
            db.rollback()

            if error.orig.diag.constraint_name == "information_content_hash_key":
                raise DuplicateNoteError(
                    "Information already exists"
                ) from error

            raise

        db.refresh(note)

    return {
        "note_id": note.note_id,
        "data": serialize_note(note)
    }






def patch_note(
    db: Session,
    note_id: int,
    data: dict
) -> dict | None:

    note = db.get(Information, note_id)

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
        updated_data
    )



def delete_note(
    db: Session,
    note_id: int
) -> bool:

    note = db.get(Information, note_id)

    if note is None:
        return False

    try:
        db.delete(note)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return True

