
import logging

from getpass import getpass

import httpx

from companion.config import config


logger = logging.getLogger("memora.companion.api")


class CompanionAPIError(Exception):
    pass


class CompanionAPIClient:

    def __init__(self):

        self.client = httpx.Client(
            base_url=config.API_URL,
            timeout=60.0,
        )

        self.access_token = None

    def check_backend(self):

        try:

            response = self.client.get("/health")

            response.raise_for_status()

        except httpx.HTTPError as error:

            raise CompanionAPIError(
                "MEMORA backend is unavailable"
            ) from error

    def login(self):

        print("\nSign in to MEMORA")

        email = input("Email: ").strip()

        password = getpass("Password: ")

        try:

            response = self.client.post(
                "/auth/login",
                data={
                    "username": email,
                    "password": password,
                },
            )

        finally:

            del password

        if response.status_code != 200:

            raise CompanionAPIError(
                "MEMORA authentication failed"
            )

        self.access_token = (
            response.json().get("access_token")
        )

        if not self.access_token:

            raise CompanionAPIError(
                "Access token was not returned"
            )

        logger.info("Authentication successful")

    def upload_document(self, file_path):

        if not self.access_token:

            raise CompanionAPIError(
                "Authentication required"
            )

        content_type = (
            "application/pdf"
            if file_path.suffix.lower() == ".pdf"
            else "text/plain"
        )

        with file_path.open("rb") as file:

            response = self.client.post(
                "/documents/upload",
                headers={
                    "Authorization": (
                        f"Bearer {self.access_token}"
                    ),
                },
                files={
                    "file": (
                        file_path.name,
                        file,
                        content_type,
                    ),
                },
            )

        if response.status_code == 401:

            self.access_token = None

            raise CompanionAPIError(
                "Session expired. Sign in again."
            )

        if response.status_code == 409:

            return {
                "status": "duplicate",
            }

        if response.status_code not in {200, 201}:

            raise CompanionAPIError(
                "Document upload failed | "
                f"HTTP {response.status_code}"
            )

        return {
            "status": "success",
            "data": response.json(),
        }

    def close(self):

        self.access_token = None

        self.client.close()


api_client = CompanionAPIClient()
