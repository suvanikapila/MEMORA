
import hashlib

from dataclasses import dataclass


@dataclass(frozen=True)
class TextChunk:

    chunk_index: int

    content: str

    start_char: int

    end_char: int

    content_hash: str


class ChunkingService:

    VERSION = "1.0.0"

    def __init__(
        self,
        chunk_size=1200,
        overlap=200
    ):

        if chunk_size <= 0:

            raise ValueError(
                "Chunk size must be positive."
            )

        if not 0 <= overlap < chunk_size:

            raise ValueError(
                "Overlap must be smaller than chunk size."
            )

        self.chunk_size = chunk_size

        self.overlap = overlap


    @staticmethod
    def hash_content(content):

        return hashlib.sha256(
            content.encode("utf-8")
        ).hexdigest()


    def find_boundary(
        self,
        text,
        start,
        end
    ):

        if end >= len(text):

            return len(text)

        minimum_end = start + int(
            self.chunk_size * 0.7
        )

        minimum_end = max(
            minimum_end,
            start + self.overlap + 1
        )

        separators = [
            "\n\n",
            "\n",
            ". ",
            "? ",
            "! ",
            " "
        ]

        for separator in separators:

            position = text.rfind(
                separator,
                minimum_end,
                end
            )

            if position != -1:

                return position + len(separator)

        return end


    def chunk_text(self, text):

        if not isinstance(text, str):

            raise TypeError(
                "Input must be a string."
            )

        if not text.strip():

            return []

        chunks = []

        start = 0

        text_length = len(text)

        while start < text_length:

            maximum_end = min(
                start + self.chunk_size,
                text_length
            )

            end = self.find_boundary(
                text,
                start,
                maximum_end
            )

            raw_content = text[start:end]

            content = raw_content.strip()

            if content:

                leading_whitespace = (
                    len(raw_content)
                    - len(raw_content.lstrip())
                )

                trailing_whitespace = (
                    len(raw_content)
                    - len(raw_content.rstrip())
                )

                chunks.append(

                    TextChunk(

                        chunk_index=len(chunks),

                        content=content,

                        start_char=(
                            start + leading_whitespace
                        ),

                        end_char=(
                            end - trailing_whitespace
                        ),

                        content_hash=self.hash_content(
                            content
                        )
                    )
                )

            if end >= text_length:

                break

            next_start = max(
                start + 1,
                end - self.overlap
            )

            # Prefer starting at a word boundary.

            if (
                next_start > 0
                and not text[next_start - 1].isspace()
                and not text[next_start].isspace()
            ):

                boundary = next_start

                while (
                    boundary < end
                    and not text[boundary].isspace()
                ):

                    boundary += 1

                if boundary < end:

                    next_start = boundary + 1

            start = next_start

        return chunks


    def chunk_document(
        self,
        title,
        content
    ):

        combined_text = (
            f"{title.strip()}\n\n{content.strip()}"
        ).strip()

        return self.chunk_text(combined_text)


chunking_service = ChunkingService()
