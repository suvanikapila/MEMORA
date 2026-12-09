
from backend.app.services.chunking_service import (
    ChunkingService,
    chunking_service
)


def main():

    # ======================================
    # 1. SHORT DOCUMENT
    # ======================================

    short_text = (
        "Submit your updated resume "
        "before December 12."
    )

    chunks = chunking_service.chunk_text(
        short_text
    )

    assert len(chunks) == 1

    assert chunks[0].content == short_text

    print("Short document test passed.")


    # ======================================
    # 2. LONG DOCUMENT
    # ======================================

    paragraphs = [

        (
            "The placement department has "
            "announced new recruitment opportunities. "
            "Students must update their resumes "
            "and prepare for technical interviews. "
        ) * 12,

        (
            "The university examination schedule "
            "has been released. Students must "
            "complete all pending assignments "
            "before the examination period. "
        ) * 12,

        (
            "Students must pay their outstanding "
            "university fees before the deadline. "
            "Payment confirmation should be "
            "retained for future reference. "
        ) * 12
    ]

    long_text = "\n\n".join(paragraphs)

    chunks = chunking_service.chunk_text(
        long_text
    )

    print("\n=== LONG DOCUMENT ===")

    print("Original length:", len(long_text))

    print("Total chunks:", len(chunks))

    for chunk in chunks:

        print(
            f"\nChunk {chunk.chunk_index}"
        )

        print(
            "Length:",
            len(chunk.content)
        )

        print(
            "Offsets:",
            chunk.start_char,
            chunk.end_char
        )

        print(
            "Hash:",
            chunk.content_hash[:16]
        )

        print(
            "Preview:",
            chunk.content[:100]
        )

        assert len(chunk.content) <= 1200

        assert chunk.content == long_text[
            chunk.start_char:chunk.end_char
        ]


    # ======================================
    # 3. CONTENT COVERAGE
    # ======================================

    covered = set()

    for chunk in chunks:

        covered.update(
            range(
                chunk.start_char,
                chunk.end_char
            )
        )

    for index, character in enumerate(
        long_text
    ):

        if not character.isspace():

            assert index in covered

    print("\nContent coverage test passed.")


    # ======================================
    # 4. OVERLAP VALIDATION
    # ======================================

    for previous, current in zip(
        chunks,
        chunks[1:]
    ):

        overlap = max(
            0,
            previous.end_char
            - current.start_char
        )

        assert overlap <= 200

        print(
            "Actual overlap:",
            overlap
        )


    # ======================================
    # 5. EMPTY INPUT
    # ======================================

    assert chunking_service.chunk_text("") == []

    assert chunking_service.chunk_text("   ") == []

    print("\nEmpty input test passed.")


    # ======================================
    # 6. DETERMINISTIC OUTPUT
    # ======================================

    repeated = chunking_service.chunk_text(
        long_text
    )

    assert chunks == repeated

    print("Deterministic output test passed.")


    # ======================================
    # 7. LONG UNBROKEN TEXT
    # ======================================

    unbroken = "A" * 5000

    chunks = chunking_service.chunk_text(
        unbroken
    )

    assert all(
        len(chunk.content) <= 1200
        for chunk in chunks
    )

    print("Unbroken text test passed.")


    # ======================================
    # 8. INVALID CONFIGURATION
    # ======================================

    try:

        ChunkingService(
            chunk_size=100,
            overlap=100
        )

    except ValueError:

        print(
            "Invalid configuration test passed."
        )

    else:

        raise AssertionError(
            "Invalid configuration accepted."
        )


    # ======================================
    # 9. TITLE AND CONTENT
    # ======================================

    chunks = chunking_service.chunk_document(

        title="Technical Interview",

        content="Attend the interview on December 15."
    )

    assert "Technical Interview" in chunks[0].content

    print("Document chunking test passed.")

    print("\nALL CHUNKING TESTS PASSED")


if __name__ == "__main__":

    main()
