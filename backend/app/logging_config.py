
import logging

from pathlib import Path
from logging.handlers import RotatingFileHandler


def configure_logging():

    log_directory = Path("logs")
    log_directory.mkdir(exist_ok=True)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    file_handler = RotatingFileHandler(
        log_directory / "memora.log",
        maxBytes=5_000_000,
        backupCount=3,
        encoding="utf-8"
    )

    file_handler.setFormatter(formatter)

    logger = logging.getLogger("memora")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if not logger.handlers:
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
    else:
        file_handler.close()
        console_handler.close()

    return logger
