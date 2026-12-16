from concurrent.futures import Future
from threading import Event
from unittest.mock import MagicMock

from backend.app.services.title_prefetch import (
    TitlePrefetcher,
)


def test_title_prefetch_without_consent():

    service = TitlePrefetcher()

    generator = MagicMock()

    try:

        future = service.start(
            generate=generator,
            message="Explain machine learning",
            mode="agent",
            allow_external_processing=False,
        )

        assert future is None

        generator.assert_not_called()

    finally:

        service.shutdown()


def test_title_prefetch_success():

    service = TitlePrefetcher()

    generator = MagicMock(
        return_value="Understanding Machine Learning"
    )

    try:

        future = service.start(
            generate=generator,
            message="Explain machine learning",
            mode="agent",
            allow_external_processing=True,
        )

        assert future is not None

        future.result(timeout=2)

        title = service.collect(future)

        assert title == (
            "Understanding Machine Learning"
        )

        generator.assert_called_once_with(
            message="Explain machine learning",
            mode="agent",
            allow_external_processing=True,
        )

    finally:

        service.shutdown()


def test_title_prefetch_timeout():

    service = TitlePrefetcher()

    service.TITLE_WAIT_SECONDS = 0.01

    future = Future()

    try:

        title = service.collect(future)

        assert title is None

        assert future.cancelled()

    finally:

        service.shutdown()


def test_title_prefetch_exception():

    service = TitlePrefetcher()

    future = Future()

    future.set_exception(
        RuntimeError("Simulated failure")
    )

    try:

        assert service.collect(future) is None

    finally:

        service.shutdown()


def test_title_prefetch_empty_response():

    service = TitlePrefetcher()

    future = Future()

    future.set_result("   ")

    try:

        assert service.collect(future) is None

    finally:

        service.shutdown()


def test_title_worker_capacity():

    service = TitlePrefetcher()

    release = Event()

    def slow_generator(**kwargs):

        release.wait(timeout=5)

        return "Generated Title"

    try:

        first = service.start(
            generate=slow_generator,
            message="First question",
            mode="agent",
            allow_external_processing=True,
        )

        second = service.start(
            generate=slow_generator,
            message="Second question",
            mode="agent",
            allow_external_processing=True,
        )

        third = service.start(
            generate=slow_generator,
            message="Third question",
            mode="agent",
            allow_external_processing=True,
        )

        assert first is not None

        assert second is not None

        assert third is None

    finally:

        release.set()

        service.shutdown()


def test_discard_pending_title():

    service = TitlePrefetcher()

    future = Future()

    try:

        service.discard(future)

        assert future.cancelled()

    finally:

        service.shutdown()


def test_collect_missing_future():

    service = TitlePrefetcher()

    try:

        assert service.collect(None) is None

    finally:

        service.shutdown()