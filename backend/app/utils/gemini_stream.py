import logging
import time

from backend.app.utils.stream_context import (
    get_stream_buffer,
)

from backend.app.utils.gemini_retry import (
    FAILOVER_STATUS_CODES,
)


logger = logging.getLogger("memora.gemini.stream")


def generate_general_text(

    client,

    model,

    contents,

    config,

    fallback_generator,

) -> str:

    buffer = get_stream_buffer()


    # KEEP TRADITIONAL GENERATION FOR
    # NON-STREAMING API REQUESTS

    if buffer is None:

        response = fallback_generator(

            client=client,

            model=model,

            contents=contents,

            config=config,
        )

        return response.text or ""


    started = time.perf_counter()

    first_text_ms = None

    finish_reason = None

    usage = None

    iterator = None


    try:

        # ACTUAL PROVIDER STREAM

        iterator = client.models.generate_content_stream(

            model=model,

            contents=contents,

            config=config,
        )


        for chunk in iterator:

            metadata = getattr(
                chunk,
                "usage_metadata",
                None,
            )

            if metadata is not None:

                usage = metadata


            candidates = (
                getattr(chunk, "candidates", None)
                or []
            )

            if not candidates:

                continue

            candidate = candidates[0]

            reason = getattr(
                candidate,
                "finish_reason",
                None,
            )

            if reason is not None:

                reason = getattr(
                    reason,
                    "value",
                    reason,
                )

                if reason not in {
                    "",
                    "FINISH_REASON_UNSPECIFIED",
                }:

                    finish_reason = reason


            # Never treat provider-blocked output
            # as a successful response.

            if finish_reason not in {
                None,
                "STOP",
                "MAX_TOKENS",
            }:

                raise RuntimeError(
                    "Provider did not complete generation"
                )


            content = getattr(
                candidate,
                "content",
                None,
            )

            parts = (
                getattr(content, "parts", None)
                or []
            )


            # STREAM VISIBLE ANSWER TEXT ONLY

            for part in parts:

                if getattr(
                    part,
                    "thought",
                    False,
                ):

                    continue

                text = getattr(
                    part,
                    "text",
                    None,
                )

                if (
                    not isinstance(text, str)
                    or not text
                ):

                    continue


                if first_text_ms is None:

                    first_text_ms = (
                        time.perf_counter()
                        - started
                    ) * 1000

                    logger.info(

                        "Gemini first visible text | "
                        "model=%s | ttft_ms=%.2f",

                        model,

                        first_text_ms,
                    )


                buffer.append(text)


        # VALIDATE TERMINAL PROVIDER STATE

        if finish_reason != "STOP":

            raise RuntimeError(
                "Model stream ended without normal completion"
            )

        _, text = buffer.snapshot()

        if not text.strip():

            raise RuntimeError(
                "Model returned no visible answer"
            )


        logger.info(

            "Gemini streaming completed | "
            "model=%s | ttft_ms=%.2f | "
            "total_latency_ms=%.2f | "
            "input_tokens=%s | output_tokens=%s",

            model,

            first_text_ms or 0,

            (
                time.perf_counter()
                - started
            ) * 1000,

            getattr(
                usage,
                "prompt_token_count",
                None,
            ),

            getattr(
                usage,
                "candidates_token_count",
                None,
            ),
        )

        return text


    except Exception as exc:

        code = getattr(exc, "code", None)


        # FAILOVER IS SAFE ONLY BEFORE
        # ANY VISIBLE TEXT HAS BEEN GENERATED

        if (
            not buffer.has_text()
            and code in FAILOVER_STATUS_CODES
        ):

            logger.warning(

                "Streaming unavailable before output | "
                "code=%s | using standard fallback",

                code,
            )

            response = fallback_generator(

                client=client,

                model=model,

                contents=contents,

                config=config,
            )

            return response.text or ""


        # Do not automatically restart generation
        # after partial output has been emitted.

        logger.warning(

            "Gemini streaming interrupted | "
            "error_type=%s | partial_output=%s",

            type(exc).__name__,

            buffer.has_text(),
        )

        raise


    finally:

        close = getattr(
            iterator,
            "close",
            None,
        )

        if callable(close):

            try:

                close()

            except Exception:

                logger.warning(
                    "Gemini stream cleanup failed"
                )