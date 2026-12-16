from unittest.mock import MagicMock, patch

from backend.app.services.title_service import (
    title_service,
)


# ==========================================
# LOCAL FALLBACK TESTS
# ==========================================

def test_title_fallback_supervised_learning():

    title = title_service.fallback(
        "Explain supervised learning in simple terms."
    )

    assert title == "Supervised learning"


def test_title_fallback_greeting():

    title = title_service.fallback(
        "Hello MEMORA!"
    )

    assert title == "Introduction to MEMORA"


def test_title_fallback_capabilities():

    title = title_service.fallback(
        "Hello MEMORA! What can you help me with?"
    )

    assert title == "MEMORA Capabilities"


def test_title_fallback_followup():

    title = title_service.fallback(
        "Give me a practical example of that."
    )

    assert title == "Follow-up Discussion"


def test_empty_title():

    title = title_service.fallback("")

    assert title == "New conversation"


def test_title_maximum_length():

    title = title_service.fallback(
        "Explain " + "machine learning " * 30
    )

    assert len(title) <= 48


def test_title_removes_markdown():

    title = title_service.clean_title(
        '**"Supervised Learning"**'
    )

    assert title == "Supervised Learning"


def test_title_rejects_invalid_characters():

    assert not title_service.is_valid(
        "<script>alert(1)</script>"
    )


# ==========================================
# PRIVACY TESTS
# ==========================================

def test_no_external_processing_without_consent():

    with patch(
        "backend.app.services.title_service.rag_service"
    ) as mock_rag:

        title = title_service.generate(

            message="Explain supervised learning.",

            mode="agent",

            allow_external_processing=False,
        )

        assert title == "Supervised learning"

        mock_rag.initialize.assert_not_called()

        mock_rag.client.models.generate_content.assert_not_called()


# ==========================================
# AI GENERATION TESTS
# ==========================================

def test_ai_generated_title():

    with patch(
        "backend.app.services.title_service.rag_service"
    ) as mock_rag:

        mock_rag.model = "test-model"

        response = MagicMock()

        response.text = (
            '{"title": "Understanding Supervised Learning"}'
        )

        response.usage_metadata = None

        mock_rag.client.models.generate_content.return_value = (
            response
        )

        title = title_service.generate(

            message=(
                "Explain supervised learning "
                "in simple terms."
            ),

            mode="agent",

            allow_external_processing=True,
        )

        assert title == (
            "Understanding Supervised Learning"
        )

        mock_rag.initialize.assert_called_once()

        mock_rag.client.models.generate_content.assert_called_once()

        arguments = (
            mock_rag.client.models.generate_content
            .call_args.kwargs
        )

        assert arguments["model"] == "test-model"

        assert (
            arguments["config"].response_mime_type
            == "application/json"
        )


def test_gemini_failure_uses_fallback():

    with patch(
        "backend.app.services.title_service.rag_service"
    ) as mock_rag:

        mock_rag.model = "test-model"

        mock_rag.client.models.generate_content.side_effect = (
            RuntimeError("Gemini unavailable")
        )

        title = title_service.generate(

            message=(
                "Explain supervised learning "
                "in simple terms."
            ),

            mode="agent",

            allow_external_processing=True,
        )

        assert title == "Supervised learning"

        mock_rag.client.models.generate_content.assert_called_once()


def test_missing_api_key_uses_fallback():

    with patch(
        "backend.app.services.title_service.rag_service"
    ) as mock_rag:

        mock_rag.model = "test-model"

        mock_rag.initialize.side_effect = RuntimeError(
            "Gemini API key is missing."
        )

        title = title_service.generate(

            message="Explain supervised learning.",

            mode="agent",

            allow_external_processing=True,
        )

        assert title == "Supervised learning"

        mock_rag.client.models.generate_content.assert_not_called()


# ==========================================
# STRUCTURED OUTPUT VALIDATION
# ==========================================

def test_invalid_json_uses_fallback():

    with patch(
        "backend.app.services.title_service.rag_service"
    ) as mock_rag:

        mock_rag.model = "test-model"

        response = MagicMock()

        response.text = "Invalid JSON response"

        mock_rag.client.models.generate_content.return_value = (
            response
        )

        title = title_service.generate(

            message="Explain supervised learning.",

            mode="agent",

            allow_external_processing=True,
        )

        assert title == "Supervised learning"


def test_empty_ai_response_uses_fallback():

    with patch(
        "backend.app.services.title_service.rag_service"
    ) as mock_rag:

        mock_rag.model = "test-model"

        response = MagicMock()

        response.text = ""

        mock_rag.client.models.generate_content.return_value = (
            response
        )

        title = title_service.generate(

            message="Explain supervised learning.",

            mode="agent",

            allow_external_processing=True,
        )

        assert title == "Supervised learning"


def test_invalid_generated_title_uses_fallback():

    with patch(
        "backend.app.services.title_service.rag_service"
    ) as mock_rag:

        mock_rag.model = "test-model"

        response = MagicMock()

        response.text = (
            '{"title": "<invalid title>"}'
        )

        mock_rag.client.models.generate_content.return_value = (
            response
        )

        title = title_service.generate(

            message="Explain supervised learning.",

            mode="agent",

            allow_external_processing=True,
        )

        assert title == "Supervised learning"