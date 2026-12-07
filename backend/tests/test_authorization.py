
from unittest.mock import MagicMock
from unittest.mock import patch
from backend.app.services.note_service import find_owned_note
from backend.app.models.information import Information


def test_owned_note_query(mock_db):

    mock_db.scalar.return_value = None

    find_owned_note(
        mock_db,
        note_id=10,
        user_id=2
    )

    statement = mock_db.scalar.call_args.args[0]

    expected = (
        (Information.note_id == 10)
        & (Information.user_id == 2)
    )

    assert statement.whereclause.compare(expected)


def test_retrieve_passes_user_id(
    client, monkeypatch, mock_db
):

    service = MagicMock(return_value=None)

    monkeypatch.setattr(
        "backend.app.api.notes.retrieve_note",
        service
    )

    response = client.get("/notes/10")

    assert response.status_code == 404

    service.assert_called_once_with(
        mock_db, 10, 1
    )


def test_delete_passes_user_id(
    client, monkeypatch, mock_db
):

    service = MagicMock(return_value=False)

    monkeypatch.setattr(
        "backend.app.api.notes.delete_note",
        service
    )

    response = client.delete("/notes/10")

    assert response.status_code == 404

    service.assert_called_once_with(
        mock_db, 10, 1
    )


def test_list_passes_user_id(client, mock_db):

    with patch(
        "backend.app.api.notes.list_notes"
    ) as mock_list:

        mock_list.return_value = []

        response = client.get("/notes")

        assert response.status_code == 200

        mock_list.assert_called_once_with(
            mock_db,
            1,
            source=None,
            limit=10,
            category=None,
            classification_status=None,
        )

        assert response.json() == {
            "count": 0,
            "data": [],
        }