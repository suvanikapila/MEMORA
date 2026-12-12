
from threading import Lock

from contextlib import contextmanager


_sync_lock = Lock()


class SyncBusyError(Exception):
    pass


@contextmanager
def synchronization_lock():

    acquired = _sync_lock.acquire(
        blocking=False
    )

    if not acquired:
        raise SyncBusyError(
            "Synchronization already running"
        )

    try:
        yield

    finally:
        _sync_lock.release()
