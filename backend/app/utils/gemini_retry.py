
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
        raise ValueError("max_attempts must be at least 1")

    fallback_model = os.getenv(
        "GEMINI_FALLBACK_MODEL", ""
    ).strip()

    models = [model]

    if fallback_model and fallback_model != model:
        models.append(fallback_model)

    last_error = None

    for model_index, active_model in enumerate(models):

        if model_index > 0:
            logger.warning(
                "Activating fallback model | model=%s",
                active_model
            )

        for attempt in range(1, max_attempts + 1):

            try:
                result = client.models.generate_content(
                    model=active_model,
                    contents=contents,
                    config=config
                )

                logger.info(
                    "Gemini generation successful | "
                    "model=%s | attempt=%s",
                    active_model,
                    attempt
                )

                return result

            except Exception as exc:

                last_error = exc
                code = getattr(exc, "code", None)

                retryable = code in RETRYABLE_STATUS_CODES

                logger.warning(
                    "Gemini request failed | model=%s | "
                    "attempt=%s/%s | code=%s | retryable=%s",
                    active_model,
                    attempt,
                    max_attempts,
                    code,
                    retryable
                )

                if code not in FAILOVER_STATUS_CODES:
                    raise

                if not retryable or attempt == max_attempts:
                    break

                delay = (2 ** attempt) + random.uniform(0, 1)

                logger.info(
                    "Retrying Gemini request | delay=%.2fs",
                    delay
                )

                time.sleep(delay)

    logger.error("All configured Gemini models failed")

    if last_error is not None:
        raise last_error

    raise RuntimeError("No Gemini model available")
