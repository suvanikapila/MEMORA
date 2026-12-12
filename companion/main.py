
import logging
import queue

from watchdog.observers import Observer

from companion.config import config

from companion.api_client import (
    api_client,
    CompanionAPIError,
)

from companion.file_watcher import (
    DocumentWatcher,
    DocumentProcessor,
)

from companion.notification_service import (
    notification_service,
)

from companion.tray_service import (
    tray_service,
)


logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s | %(levelname)s | "
        "%(name)s | %(message)s"
    ),
)

logger = logging.getLogger("memora.companion")


class ControlledDocumentWatcher(DocumentWatcher):

    def enqueue(self, path):

        if tray_service.paused.is_set():

            return

        if tray_service.stop_requested.is_set():

            return

        super().enqueue(path)


def main():

    observer = Observer()

    file_queue = queue.Queue()

    try:

        config.validate()

        api_client.check_backend()

        print("\nMEMORA Windows Companion")

        print("-" * 40)

        print(
            "Monitoring folder:",
            config.WATCH_DIRECTORY,
        )

        print(
            "Supported files:",
            ", ".join(
                sorted(config.SUPPORTED_EXTENSIONS)
            ),
        )

        print(
            "Supported documents in this folder "
            "will be uploaded to MEMORA."
        )

        consent = input(
            "Enable monitoring? [y/N]: "
        ).strip().lower()

        if consent != "y":

            return

        api_client.login()

        watcher = ControlledDocumentWatcher(
            file_queue
        )

        processor = DocumentProcessor(api_client)

        observer.schedule(
            watcher,
            str(config.WATCH_DIRECTORY),
            recursive=config.RECURSIVE,
        )

        tray_service.start()

        observer.start()

        if config.SCAN_EXISTING:

            files = (
                config.WATCH_DIRECTORY.rglob("*")
                if config.RECURSIVE
                else config.WATCH_DIRECTORY.glob("*")
            )

            for path in files:

                if path.is_file():

                    watcher.enqueue(path)

        notification_service.monitoring_started()

        logger.info(
            "Background monitoring started"
        )

        print(
            "\nMEMORA is running in the system tray."
        )

        print(
            "Use the tray menu to pause, resume "
            "or exit monitoring."
        )

        print(
            "Press Ctrl+C to stop monitoring.\n"
        )

        while not tray_service.stop_requested.is_set():

            if tray_service.paused.is_set():

                tray_service.stop_requested.wait(0.5)

                continue

            try:

                path = file_queue.get(
                    timeout=1
                )

            except queue.Empty:

                continue

            try:

                if tray_service.paused.is_set():

                    file_queue.put(path)

                    continue

                if tray_service.stop_requested.is_set():

                    break

                status = processor.process(path)

                logger.info(
                    "Document processing | status=%s",
                    status,
                )

                if status == "success":

                    notification_service.document_captured()

            except CompanionAPIError as error:

                logger.warning("%s", error)

                if api_client.access_token is None:

                    notification_service.session_expired()

                    api_client.login()

                    file_queue.put(path)

            except Exception as error:

                logger.error(
                    "Document processing failed | "
                    "error=%s",
                    type(error).__name__,
                )

            finally:

                file_queue.task_done()

    except KeyboardInterrupt:

        logger.info(
            "Monitoring stopped by user"
        )

    except Exception as error:

        logger.error(
            "Companion stopped | error=%s",
            type(error).__name__,
        )

    finally:

        tray_service.stop()

        if observer.is_alive():

            observer.stop()

            observer.join()

        api_client.close()

        logger.info(
            "MEMORA companion shut down"
        )


if __name__ == "__main__":

    main()
