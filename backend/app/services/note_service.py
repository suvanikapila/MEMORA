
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


def create_note(data: dict) -> dict:

    note_id = max(sample_notes.keys(), default=0) + 1

    sample_notes[note_id] = data

    return {
        "note_id": note_id,
        "data": sample_notes[note_id]
    }


def retrieve_note(note_id: int) -> dict | None:

    if note_id not in sample_notes:
        return None

    return {
        "note_id": note_id,
        "data": sample_notes[note_id]
    }


def list_notes(
    source: str | None = None,
    limit: int = 10
) -> list:

    results = []

    for note_id, note in sample_notes.items():

        if source is None or note["source"] == source:

            results.append({
                "note_id": note_id,
                **note
            })

    return results[:limit]
