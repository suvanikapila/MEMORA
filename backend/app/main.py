
from typing import Literal
from fastapi import FastAPI, Path, Query, HTTPException
from backend.app.schemas.information import InformationInput


app = FastAPI(
    title="MEMORA API",
    description="Personal AI Memory and Action System",
    version="0.1.0"
)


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


@app.get("/")
def home():
    return {
        "message": "Welcome to MEMORA",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "MEMORA Backend"
    }


@app.post("/ingest", status_code=201)
def ingest_information(info: InformationInput):

    note_id = max(sample_notes.keys(), default=0) + 1

    sample_notes[note_id] = info.model_dump()

    return {
        "message": "Information stored successfully",
        "note_id": note_id,
        "data": sample_notes[note_id]
    }


@app.get("/notes/{note_id}")
def get_note(
    note_id: int = Path(
        gt=0,
        description="Unique positive ID of the note"
    )
):
    if note_id not in sample_notes:
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    return {
        "note_id": note_id,
        "data": sample_notes[note_id]
    }


@app.get("/notes")
def get_notes(
    source: Literal[
        "note", "email", "document", "calendar"
    ] | None = None,

    limit: int = Query(default=10, ge=1, le=100)
):
    results = []

    for note_id, note in sample_notes.items():

        if source is None or note["source"] == source:

            results.append({
                "note_id": note_id,
                **note
            })

    results = results[:limit]

    return {
        "count": len(results),
        "data": results
    }
