import os
import time
import random
import logging

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("memora.gemini.retry")


RETRYABLE_STATUS_CODES = {
    429, 500, 502, 503, 504
}

FAILOVER_STATUS_CODES = {
    404, 429, 500, 502, 503, 504
}


def generate_with_retry(
    client,
    model,
    contents,
    config,
    max_attempts=3
):

    if max_attempts < 1:
        raise ValueError(
            "max_attempts must be at least 1"
        )

    total_start = time.perf_counter()

    fallback_model = os.getenv(
        "GEMINI_FALLBACK_MODEL", ""
    ).strip()

    models = [model]

    if fallback_model and fallback_model != model:
        models.append(fallback_model)

    last_error = None
    total_attempts = 0

    for model_index, active_model in enumerate(models):

        if model_index > 0:

            logger.warning(
                "Activating fallback model | model=%s",
                active_model
            )

        for attempt in range(1, max_attempts + 1):

            total_attempts += 1

            attempt_start = time.perf_counter()

            try:

                result = client.models.generate_content(
                    model=active_model,
                    contents=contents,
                    config=config
                )

                attempt_latency = (
                    time.perf_counter() - attempt_start
                ) * 1000

                total_latency = (
                    time.perf_counter() - total_start
                ) * 1000

                usage = getattr(
                    result,
                    "usage_metadata",
                    None
                )

                logger.info(
                    "Gemini generation successful | "
                    "model=%s | attempt=%s | "
                    "total_attempts=%s | "
                    "request_latency_ms=%.2f | "
                    "total_latency_ms=%.2f | "
                    "input_tokens=%s | output_tokens=%s",
                    active_model,
                    attempt,
                    total_attempts,
                    attempt_latency,
                    total_latency,
                    getattr(
                        usage,
                        "prompt_token_count",
                        None
                    ),
                    getattr(
                        usage,
                        "candidates_token_count",
                        None
                    )
                )

                return result

            except Exception as exc:

                last_error = exc

                code = getattr(exc, "code", None)

                retryable = (
                    code in RETRYABLE_STATUS_CODES
                )

                attempt_latency = (
                    time.perf_counter() - attempt_start
                ) * 1000

                logger.warning(
                    "Gemini request failed | model=%s | "
                    "attempt=%s/%s | code=%s | "
                    "retryable=%s | latency_ms=%.2f",
                    active_model,
                    attempt,
                    max_attempts,
                    code,
                    retryable,
                    attempt_latency
                )

                if code not in FAILOVER_STATUS_CODES:
                    raise

                if (
                    not retryable
                    or attempt == max_attempts
                ):
                    break

                delay = (
                    (2 ** attempt)
                    + random.uniform(0, 1)
                )

                logger.info(
                    "Retrying Gemini request | delay=%.2fs",
                    delay
                )

                time.sleep(delay)

    total_latency = (
        time.perf_counter() - total_start
    ) * 1000

    logger.error(
        "All configured Gemini models failed | "
        "total_attempts=%s | total_latency_ms=%.2f",
        total_attempts,
        total_latency
    )

    if last_error is not None:
        raise last_error

    raise RuntimeError(
        "No Gemini model available"
    )