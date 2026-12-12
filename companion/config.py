
import os

from pathlib import Path
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")


class CompanionConfig:

    API_URL = os.getenv(
        "COMPANION_API_URL",
        "http://localhost:8000",
    ).rstrip("/")

    WATCH_DIRECTORY = Path(
        os.getenv("COMPANION_WATCH_DIR")
        or Path.home() / "Documents" / "MEMORA Inbox"
    ).expanduser().resolve()

    SUPPORTED_EXTENSIONS = {
        ".pdf",
        ".txt",
    }

    MAX_FILE_SIZE = (
        int(
            os.getenv(
                "COMPANION_MAX_FILE_SIZE_MB",
                "5",
            )
        )
        * 1024
        * 1024
    )

    FILE_SETTLE_SECONDS = max(
        1,
        int(
            os.getenv(
                "COMPANION_FILE_SETTLE_SECONDS",
                "3",
            )
        ),
    )

    RECURSIVE = (
        os.getenv(
            "COMPANION_RECURSIVE",
            "false",
        ).lower() == "true"
    )

    SCAN_EXISTING = (
        os.getenv(
            "COMPANION_SCAN_EXISTING",
            "false",
        ).lower() == "true"
    )

    @classmethod
    def validate(cls):

        if not cls.WATCH_DIRECTORY.is_dir():

            raise ValueError(
                "Watch directory does not exist: "
                f"{cls.WATCH_DIRECTORY}"
            )

        if cls.MAX_FILE_SIZE <= 0:

            raise ValueError(
                "Maximum file size must be positive"
            )

        if cls.API_URL not in {
            "http://localhost:8000",
            "http://127.0.0.1:8000",
        }:

            raise ValueError(
                "Companion currently supports "
                "the local MEMORA backend only"
            )


config = CompanionConfig()
