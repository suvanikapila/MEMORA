from contextlib import contextmanager
from contextvars import ContextVar
from threading import Lock


class StreamBuffer:

    MAX_CHARACTERS = 64_000

    def __init__(self):

        self._lock = Lock()

        self._chunks: list[str] = []

        self._length = 0

        self._version = 0


    def append(self, text: str):

        if not text:

            return

        with self._lock:

            if (
                self._length + len(text)
                > self.MAX_CHARACTERS
            ):

                raise ValueError(
                    "Streaming response exceeded size limit"
                )

            self._chunks.append(text)

            self._length += len(text)

            self._version += 1


    def snapshot(self):

        with self._lock:

            return (
                self._version,
                "".join(self._chunks),
            )


    def has_text(self):

        with self._lock:

            return self._length > 0


_current_buffer: ContextVar[StreamBuffer | None] = (
    ContextVar(
        "memora_current_stream_buffer",
        default=None,
    )
)


def get_stream_buffer():

    return _current_buffer.get()


@contextmanager
def bind_stream_buffer(buffer: StreamBuffer):

    token = _current_buffer.set(buffer)

    try:

        yield buffer

    finally:

        _current_buffer.reset(token)