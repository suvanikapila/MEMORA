import pytest

from unittest.mock import Mock, patch

from backend.app.schemas.rag import GeneratedAnswer

from backend.app.services.context_service import (
    context_service,
)

from backend.app.services.rag_service import (
    rag_service,
)

from backend.app.services.hybrid_service import (
    hybrid_service,
)

from backend.app.services.query_service import (
    query_service,
)


def make_memory(chunk_id=1, note_id=1, content=None):

    return {
        "chunk_id": chunk_id,
        "note_id": note_id,
        "title": "Technical Interview",
        "content": content or (
            "Interview on December 15 at 11 AM. "
            "Bring your university identity card."
        ),
        "source": "email",
        "similarity": 0.85,
    }


def test_context_creation():

    result = context_service.build_context(
        [make_memory()]
    )

    assert result["source_count"] == 1
    assert result["sources"][0]["source_id"] == 1


def test_duplicate_context_removal():

    result = context_service.build_context([
        make_memory(chunk_id=1),
        make_memory(chunk_id=2),
    ])

    assert result["source_count"] == 1


def test_empty_context():

    result = context_service.build_context([])

    assert result["source_count"] == 0
    assert result["context"] == ""


def test_context_budget():

    memories = [
        make_memory(
            chunk_id=i,
            note_id=i,
            content=f"Document {i} " + "A" * 1100,
        )
        for i in range(1, 30)
    ]

    result = context_service.build_context(
        memories
    )

    assert (
        result["context_characters"]
        <= context_service.MAX_CONTEXT_CHARACTERS
    )


def test_document_diversity():

    memories = [
        make_memory(
            chunk_id=i,
            note_id=1,
            content=f"Different content {i}",
        )
        for i in range(1, 10)
    ]

    result = context_service.build_context(
        memories
    )

    assert result["source_count"] == 3


def test_valid_citation():

    sources = context_service.build_context(
        [make_memory()]
    )["sources"]

    generated = GeneratedAnswer(
        answerable=True,
        claims=[
            {
                "text": "The interview is on December 15.",
                "source_ids": [1],
            }
        ],
    )

    answer, citations = rag_service.validate_answer(
        generated,
        sources,
    )

    assert "[1]" in answer
    assert len(citations) == 1


def test_invalid_citation():

    sources = context_service.build_context(
        [make_memory()]
    )["sources"]

    generated = GeneratedAnswer(
        answerable=True,
        claims=[
            {
                "text": "The interview is tomorrow.",
                "source_ids": [999],
            }
        ],
    )

    with pytest.raises(ValueError):

        rag_service.validate_answer(
            generated,
            sources,
        )


def test_missing_citation():

    generated = GeneratedAnswer(
        answerable=True,
        claims=[
            {
                "text": "Unsupported claim.",
                "source_ids": [],
            }
        ],
    )

    with pytest.raises(ValueError):

        rag_service.validate_answer(
            generated,
            [],
        )


def test_abstention():

    generated = GeneratedAnswer(
        answerable=False,
        claims=[],
    )

    answer, citations = rag_service.validate_answer(
        generated,
        [],
    )

    assert answer is None
    assert citations == []


def test_privacy_gate():

    with patch(
        "backend.app.services.rag_service."
        "search_service.search"
    ) as semantic, patch(
        "backend.app.services.rag_service."
        "hybrid_service.search"
    ) as hybrid, patch.object(
        query_service, "rewrite"
    ) as rewrite, patch.object(
        rag_service, "generate"
    ) as generate:

        result = rag_service.answer(
            db=Mock(),
            user_id=1,
            question="When is my interview?",
            allow_external_processing=False,
        )

        assert result["status"] == "failed"

        semantic.assert_not_called()
        hybrid.assert_not_called()
        rewrite.assert_not_called()
        generate.assert_not_called()


def test_rrf_fusion():

    semantic = [
        make_memory(chunk_id=1),
        make_memory(chunk_id=2),
    ]

    lexical = [
        {
            **make_memory(chunk_id=2),
            "lexical_score": 5.0,
        },
        {
            **make_memory(chunk_id=3),
            "lexical_score": 3.0,
        },
    ]

    results = hybrid_service.fuse(
        semantic,
        lexical,
    )

    assert len(results) == 3
    assert results[0]["chunk_id"] == 2


def test_lexical_only_candidate():

    lexical = [
        {
            **make_memory(chunk_id=3),
            "lexical_score": 5.0,
        }
    ]

    results = hybrid_service.fuse(
        [],
        lexical,
    )

    assert results[0]["similarity"] is None
    assert results[0]["lexical_rank"] == 1


def test_query_without_history():

    question = "When is my interview?"

    result = query_service.rewrite(
        question=question,
        history=[],
        allow_external_processing=True,
    )

    assert result == question


def test_query_rewriting_privacy():

    question = "What should I bring?"

    with patch.object(
        rag_service,
        "initialize",
    ) as initialize:

        result = query_service.rewrite(
            question=question,
            history=[
                {
                    "role": "user",
                    "content": "Tell me about my interview.",
                }
            ],
            allow_external_processing=False,
        )

        assert result == question
        initialize.assert_not_called()