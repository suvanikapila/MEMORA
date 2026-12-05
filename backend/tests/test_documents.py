
import pytest

from io import BytesIO
from datetime import datetime, timezone
from pypdf import PdfWriter

from backend.app.utils.text_processing import clean_text

from backend.app.services.document_service import (
    process_document,
    MAX_FILE_SIZE,
    DocumentProcessingError,
    UnsupportedDocumentError,
    DocumentTooLargeError
)

from backend.app.exceptions import DuplicateNoteError


def test_text_cleaning():

    raw = "  Hello    World\r\n\r\n\r\nPython  "

    assert clean_text(raw) == "Hello World\n\nPython"


def test_unicode_normalization():

    assert clean_text("Cafe\u0301") == "Café"


def test_txt_extraction():

    result = process_document(
        "sample.txt",
        b"Machine Learning"
    )

    assert result["title"] == "sample"
    assert result["content"] == "Machine Learning"
    assert result["source"] == "document"


def test_unsupported_extension():

    with pytest.raises(UnsupportedDocumentError):

        process_document("image.png", b"sample")


def test_empty_file():

    with pytest.raises(DocumentProcessingError):

        process_document("sample.txt", b"")


def test_whitespace_only_file():

    with pytest.raises(DocumentProcessingError):

        process_document("sample.txt", b"   \n\n")


def test_oversized_file():

    with pytest.raises(DocumentTooLargeError):

        process_document(
            "sample.txt",
            b"a" * (MAX_FILE_SIZE + 1)
        )


def test_invalid_encoding():

    with pytest.raises(DocumentProcessingError):

        process_document("sample.txt", b"\xff\xfe")


def test_invalid_pdf():

    with pytest.raises(DocumentProcessingError):

        process_document("sample.pdf", b"not a pdf")


def test_blank_pdf():

    writer = PdfWriter()
    writer.add_blank_page(width=100, height=100)

    buffer = BytesIO()
    writer.write(buffer)

    with pytest.raises(DocumentProcessingError):

        process_document(
            "blank.pdf",
            buffer.getvalue()
        )


def test_excessive_content():

    with pytest.raises(DocumentTooLargeError):

        process_document(
            "sample.txt",
            b"a" * 20001
        )


def test_document_upload(client, monkeypatch):

    def fake_create(db, data, user_id):

        assert user_id == 1

        now = datetime.now(timezone.utc)

        return {
            "note_id": 1,
            "data": {
                **data,
                "created_at": now,
                "updated_at": now
            }
        }

    monkeypatch.setattr(
        "backend.app.api.documents.create_note",
        fake_create
    )

    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "sample.txt",
                b"Learn Machine Learning",
                "text/plain"
            )
        }
    )

    assert response.status_code == 201

    assert response.json()["data"]["source"] == "document"

    assert (
        response.json()["data"]["content"]
        == "Learn Machine Learning"
    )


def test_unauthenticated_upload(anonymous_client):

    response = anonymous_client.post(
        "/documents/upload",
        files={
            "file": (
                "sample.txt",
                b"Sample content",
                "text/plain"
            )
        }
    )

    assert response.status_code == 401


def test_unsupported_upload(client):

    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "sample.csv",
                b"a,b,c",
                "text/csv"
            )
        }
    )

    assert response.status_code == 415


def test_duplicate_document(client, monkeypatch):

    def fake_create(db, data, user_id):

        raise DuplicateNoteError(
            "Information already exists"
        )

    monkeypatch.setattr(
        "backend.app.api.documents.create_note",
        fake_create
    )

    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "sample.txt",
                b"Sample content",
                "text/plain"
            )
        }
    )

    assert response.status_code == 409
