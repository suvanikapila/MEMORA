
import hashlib
import logging
import queue
import time

from pathlib import Path

from watchdog.events import FileSystemEventHandler

from companion.config import config


logger = logging.getLogger("memora.companion.watcher")


class DocumentWatcher(FileSystemEventHandler):

    def __init__(self, file_queue):

        super().__init__()

        self.file_queue = file_queue

    def enqueue(self, path):

        path = Path(path)

        if (
            path.suffix.lower()
            not in config.SUPPORTED_EXTENSIONS
        ):

            return

        self.file_queue.put(path)

    def on_created(self, event):

        if not event.is_directory:

            self.enqueue(event.src_path)

    def on_modified(self, event):

        if not event.is_directory:

            self.enqueue(event.src_path)

    def on_moved(self, event):

        if not event.is_directory:

            self.enqueue(event.dest_path)


class DocumentProcessor:

    def __init__(self, api_client):

        self.api_client = api_client

        self.processed_hashes = set()

    def validate_file(self, path):

        if path.is_symlink():

            return False

        path = path.resolve()

        if not path.is_relative_to(
            config.WATCH_DIRECTORY
        ):

            return False

        if not path.is_file():

            return False

        if (
            path.suffix.lower()
            not in config.SUPPORTED_EXTENSIONS
        ):

            return False

        size = path.stat().st_size

        return (
            0 < size <= config.MAX_FILE_SIZE
        )

    def wait_until_stable(self, path):

        previous = None

        for _ in range(10):

            if not self.validate_file(path):

                return False

            stat = path.stat()

            current = (
                stat.st_size,
                stat.st_mtime_ns,
            )

            if current == previous:

                return True

            previous = current

            time.sleep(
                config.FILE_SETTLE_SECONDS
            )

        return False

    def generate_hash(self, path):

        digest = hashlib.sha256()

        with path.open("rb") as file:

            for block in iter(
                lambda: file.read(65536),
                b"",
            ):

                digest.update(block)

        return digest.hexdigest()

    def process(self, path):

        if not self.validate_file(path):

            return "skipped"

        if not self.wait_until_stable(path):

            return "unstable"

        file_hash = self.generate_hash(path)

        if file_hash in self.processed_hashes:

            return "duplicate"

        result = self.api_client.upload_document(
            path
        )

        status = result.get("status")

        if status in {"success", "duplicate"}:

            self.processed_hashes.add(file_hash)

        return status
