import logging

from concurrent.futures import (
    Future,
    ThreadPoolExecutor,
    TimeoutError,
)

from threading import BoundedSemaphore
from typing import Callable


logger = logging.getLogger("memora.titles.prefetch")


class TitlePrefetcher:

    MAX_WORKERS = 2

    TITLE_WAIT_SECONDS = 0.1

    def __init__(self):

        self.executor = ThreadPoolExecutor(
            max_workers=self.MAX_WORKERS,
            thread_name_prefix="memora-title",
        )

        self.slots = BoundedSemaphore(
            self.MAX_WORKERS
        )

    def start(
        self,
        generate: Callable[..., str],
        message: str,
        mode: str,
        allow_external_processing: bool,
    ) -> Future | None:

        # Never send information externally
        # without explicit permission.

        if not allow_external_processing:

            return None

        if not message.strip():

            return None

        # Prevent an unlimited queue of title requests.

        if not self.slots.acquire(
            blocking=False
        ):

            logger.info(
                "Title prefetch skipped | "
                "reason=worker_capacity"
            )

            return None

        try:

            future = self.executor.submit(
                generate,
                message=message,
                mode=mode,
                allow_external_processing=True,
            )

            future.add_done_callback(
                lambda _: self.slots.release()
            )

            logger.info(
                "Title prefetch started | mode=%s",
                mode,
            )

            return future

        except Exception as exc:

            self.slots.release()

            logger.warning(
                "Title prefetch submission failed | "
                "error_type=%s",
                type(exc).__name__,
            )

            return None

    def collect(
        self,
        future: Future | None,
    ) -> str | None:

        if future is None:

            return None

        try:

            title = future.result(
                timeout=self.TITLE_WAIT_SECONDS
            )

            if not isinstance(title, str):

                return None

            title = title.strip()

            if not title:

                return None

            logger.info(
                "Prefetched conversation title ready"
            )

            return title

        except TimeoutError:

            future.cancel()

            logger.info(
                "Title prefetch deadline reached | "
                "fallback_retained=true"
            )

            return None

        except Exception as exc:

            logger.warning(
                "Title prefetch failed | "
                "error_type=%s",
                type(exc).__name__,
            )

            return None

    def discard(
        self,
        future: Future | None,
    ):

        if future is not None:

            future.cancel()

    def shutdown(self):

        self.executor.shutdown(
            wait=True,
            cancel_futures=True,
        )


title_prefetcher = TitlePrefetcher()