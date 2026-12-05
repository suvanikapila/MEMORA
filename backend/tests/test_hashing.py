
from backend.app.utils.hashing import generate_content_hash


def test_hash_is_deterministic():
    data = {
        "title": "Interview",
        "content": "Prepare ML",
        "source": "note"
    }

    assert generate_content_hash(data) == generate_content_hash(data)


def test_hash_length():
    data = {
        "title": "Interview",
        "content": "Prepare ML",
        "source": "note"
    }

    result = generate_content_hash(data)

    assert len(result) == 64


def test_different_content_produces_different_hash():
    data1 = {
        "title": "Interview",
        "content": "Prepare ML",
        "source": "note"
    }

    data2 = {
        **data1,
        "content": "Prepare Python"
    }

    assert generate_content_hash(data1) != generate_content_hash(data2)


def test_dictionary_order_does_not_affect_hash():
    data1 = {
        "title": "Interview",
        "content": "Prepare ML",
        "source": "note"
    }

    data2 = {
        "source": "note",
        "content": "Prepare ML",
        "title": "Interview"
    }

    assert generate_content_hash(data1) == generate_content_hash(data2)


def test_timestamps_do_not_affect_hash():
    data1 = {
        "title": "Interview",
        "content": "Prepare ML",
        "source": "note",
        "created_at": "2026-12-03"
    }

    data2 = {
        **data1,
        "created_at": "2026-12-05"
    }

    assert generate_content_hash(data1) == generate_content_hash(data2)


def test_different_source_produces_different_hash():
    data1 = {
        "title": "Interview",
        "content": "Prepare ML",
        "source": "note"
    }

    data2 = {
        **data1,
        "source": "email"
    }

    assert generate_content_hash(data1) != generate_content_hash(data2)
