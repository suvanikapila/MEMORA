import asyncio

from types import SimpleNamespace
from unittest.mock import MagicMock

from concurrent.futures import ThreadPoolExecutor

from uuid import uuid4

import pytest

from backend.app.utils.stream_context import (
    StreamBuffer,
    bind_stream_buffer,
    get_stream_buffer,
)

from backend.app.utils.gemini_stream import (
    generate_general_text,
)

from backend.app.services.conversation_stream_service import (
    ConversationStreamService,
)

from backend.app.schemas.conversation import (
    ConversationMessageRequest,
)


def make_chunk(
    text="",
    finish_reason=None,
    thought=False,
):

    return SimpleNamespace(

        candidates=[

            SimpleNamespace(

                finish_reason=finish_reason,

                content=SimpleNamespace(

                    parts=[

                        SimpleNamespace(

                            text=text,

                            thought=thought,
                        )
                    ]
                ),
            )
        ],

        usage_metadata=None,
    )


def generate(client, fallback):

    return generate_general_text(

        client=client,

        model="test-model",

        contents="Explain machine learning",

        config={},

        fallback_generator=fallback,
    )


# CONTEXT RESET

def test_stream_context_reset():

    assert get_stream_buffer() is None

    buffer = StreamBuffer()

    with bind_stream_buffer(buffer):

        assert get_stream_buffer() is buffer

    assert get_stream_buffer() is None


# BUFFER SNAPSHOTS

def test_buffer_snapshot():

    buffer = StreamBuffer()

    buffer.append("Hello ")

    buffer.append("MEMORA")

    version, text = buffer.snapshot()

    assert version == 2

    assert text == "Hello MEMORA"


# CONCURRENT CONTEXT ISOLATION

def test_concurrent_stream_isolation():

    def worker(text):

        buffer = StreamBuffer()

        with bind_stream_buffer(buffer):

            get_stream_buffer().append(text)

            return buffer.snapshot()[1]

    with ThreadPoolExecutor(
        max_workers=2
    ) as executor:

        results = list(

            executor.map(

                worker,

                [
                    "Private user A answer",

                    "Private user B answer",
                ],
            )
        )

    assert results == [

        "Private user A answer",

        "Private user B answer",
    ]


# BUFFER LIMIT

def test_stream_buffer_limit():

    buffer = StreamBuffer()

    buffer.MAX_CHARACTERS = 5

    with pytest.raises(ValueError):

        buffer.append("Too long")


# STANDARD NON-STREAMING REQUEST

def test_non_streaming_request():

    client = MagicMock()

    fallback = MagicMock(

        return_value=SimpleNamespace(
            text="Normal answer"
        )
    )

    result = generate(client, fallback)

    assert result == "Normal answer"

    fallback.assert_called_once()

    client.models.generate_content_stream \
        .assert_not_called()


# ACTUAL STREAM ASSEMBLY

def test_model_stream_assembly():

    client = MagicMock()

    fallback = MagicMock()

    client.models.generate_content_stream.return_value = iter([

        make_chunk("Machine "),

        make_chunk("learning "),

        make_chunk(
            "works.",
            finish_reason="STOP",
        ),
    ])

    buffer = StreamBuffer()

    with bind_stream_buffer(buffer):

        result = generate(client, fallback)

    assert result == "Machine learning works."

    assert buffer.snapshot()[1] == result

    fallback.assert_not_called()


# HIDDEN MODEL THOUGHTS NOT STREAMED

def test_hidden_thoughts_excluded():

    client = MagicMock()

    fallback = MagicMock()

    client.models.generate_content_stream.return_value = iter([

        make_chunk(
            "Private internal reasoning",
            thought=True,
        ),

        make_chunk(
            "Visible answer",
            finish_reason="STOP",
        ),
    ])

    buffer = StreamBuffer()

    with bind_stream_buffer(buffer):

        result = generate(client, fallback)

    assert result == "Visible answer"

    assert "Private internal reasoning" not in (
        buffer.snapshot()[1]
    )


# EMPTY OUTPUT

def test_empty_stream_rejected():

    client = MagicMock()

    fallback = MagicMock()

    client.models.generate_content_stream.return_value = iter([

        make_chunk(
            "",
            finish_reason="STOP",
        ),
    ])

    with bind_stream_buffer(StreamBuffer()):

        with pytest.raises(RuntimeError):

            generate(client, fallback)

    fallback.assert_not_called()


# INTERRUPTED STREAM

def test_no_retry_after_partial_output():

    client = MagicMock()

    fallback = MagicMock()

    def interrupted_stream():

        yield make_chunk("Partial answer")

        error = RuntimeError(
            "Provider disconnected"
        )

        error.code = 503

        raise error

    client.models.generate_content_stream.return_value = (
        interrupted_stream()
    )

    buffer = StreamBuffer()

    with bind_stream_buffer(buffer):

        with pytest.raises(RuntimeError):

            generate(client, fallback)

    assert buffer.snapshot()[1] == (
        "Partial answer"
    )

    fallback.assert_not_called()


# SAFE FALLBACK BEFORE OUTPUT

def test_fallback_before_first_output():

    client = MagicMock()

    error = RuntimeError(
        "Provider unavailable"
    )

    error.code = 503

    client.models.generate_content_stream.side_effect = (
        error
    )

    fallback = MagicMock(

        return_value=SimpleNamespace(
            text="Fallback answer"
        )
    )

    with bind_stream_buffer(StreamBuffer()):

        result = generate(client, fallback)

    assert result == "Fallback answer"

    fallback.assert_called_once()


# INCOMPLETE GENERATION MUST NOT SUCCEED

def test_missing_finish_reason_rejected():

    client = MagicMock()

    fallback = MagicMock()

    client.models.generate_content_stream.return_value = iter([

        make_chunk("Unfinished response"),
    ])

    with bind_stream_buffer(StreamBuffer()):

        with pytest.raises(RuntimeError):

            generate(client, fallback)


# SAFETY-BLOCKED STREAM

def test_blocked_stream_rejected():

    client = MagicMock()

    fallback = MagicMock()

    client.models.generate_content_stream.return_value = iter([

        make_chunk(
            "Blocked content",
            finish_reason="SAFETY",
        ),
    ])

    buffer = StreamBuffer()

    with bind_stream_buffer(buffer):

        with pytest.raises(RuntimeError):

            generate(client, fallback)

    assert not buffer.has_text()

    fallback.assert_not_called()


# LANGGRAPH CONTEXT PROPAGATION

def test_langgraph_stream_context():

    from langgraph.graph import (
        StateGraph,
        START,
        END,
    )

    def graph_node(state):

        buffer = get_stream_buffer()

        assert buffer is not None

        buffer.append("Graph output")

        return state

    graph = StateGraph(dict)

    graph.add_node("generate", graph_node)

    graph.add_edge(START, "generate")

    graph.add_edge("generate", END)

    compiled = graph.compile()

    buffer = StreamBuffer()

    with bind_stream_buffer(buffer):

        compiled.invoke({})

    assert buffer.snapshot()[1] == (
        "Graph output"
    )


# STREAM TRANSPORT DELIVERS PREVIEW
# BEFORE AUTHORITATIVE FINAL RESPONSE

def test_preview_before_final(monkeypatch):

    service = ConversationStreamService()

    def process_turn(*args):

        get_stream_buffer().append(
            "Generated answer"
        )

        return {
            "status": "completed"
        }

    monkeypatch.setattr(

        service,

        "process_turn",

        process_turn,
    )

    async def collect():

        request = ConversationMessageRequest(

            request_id=uuid4(),

            message="Hello",

            allow_external_processing=True,
        )

        events = []

        async for event in service.stream(

            user_id=1,

            conversation_id=uuid4(),

            request=request,
        ):

            events.append(event)

        return events

    events = asyncio.run(collect())

    names = [

        event.splitlines()[0].removeprefix(
            "event: "
        )

        for event in events
    ]

    assert names[0] == "processing"

    assert "preview" in names

    assert names[-1] == "final"

    assert names.index("preview") < (
        names.index("final")
    )