
import pytest

from pydantic import ValidationError

from backend.app.schemas.information import (
    InformationInput,
    InformationUpdate
)


def test_valid_information():
    info = InformationInput(
        title="Interview",
        content="Prepare ML",
        source="note"
    )

    assert info.title == "Interview"
    assert info.source == "note"


def test_text_normalization():
    info = InformationInput(
        title="  Interview  ",
        content="  Prepare ML  ",
        source=" EMAIL "
    )

    assert info.title == "Interview"
    assert info.content == "Prepare ML"
    assert info.source == "email"


def test_default_source():
    info = InformationInput(
        title="Interview",
        content="Prepare ML"
    )

    assert info.source == "note"


@pytest.mark.parametrize(
    "invalid_title",
    ["", "   ", "a" * 201]
)
def test_invalid_title(invalid_title):
    with pytest.raises(ValidationError):
        InformationInput(
            title=invalid_title,
            content="Prepare ML"
        )


def test_invalid_source():
    with pytest.raises(ValidationError):
        InformationInput(
            title="Interview",
            content="Prepare ML",
            source="invalid"
        )


def test_empty_content():
    with pytest.raises(ValidationError):
        InformationInput(
            title="Interview",
            content=""
        )


def test_partial_update():
    info = InformationUpdate(
        title="Updated Interview"
    )

    assert info.model_dump(exclude_unset=True) == {
        "title": "Updated Interview"
    }


def test_null_update_rejected():
    with pytest.raises(ValidationError):
        InformationUpdate(title=None)


def test_empty_update():
    info = InformationUpdate()

    assert info.model_dump(exclude_unset=True) == {}
