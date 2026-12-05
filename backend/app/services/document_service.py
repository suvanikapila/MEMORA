
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader

from backend.app.utils.text_processing import clean_text


MAX_FILE_SIZE = 5 * 1024 * 1024
MAX_PDF_PAGES = 100
MAX_CONTENT_LENGTH = 20000

SUPPORTED_EXTENSIONS = {".pdf", ".txt"}


class DocumentProcessingError(Exception):
    pass


class UnsupportedDocumentError(DocumentProcessingError):
    pass


class DocumentTooLargeError(DocumentProcessingError):
    pass


def extract_pdf_text(file_bytes: bytes) -> str:

    try:

        reader = PdfReader(BytesIO(file_bytes))

        if reader.is_encrypted:
            raise DocumentProcessingError(
                "Encrypted PDFs are not supported"
            )

        if len(reader.pages) > MAX_PDF_PAGES:
            raise DocumentTooLargeError(
                "PDF cannot exceed 100 pages"
            )

        pages = []

        for page in reader.pages:

            text = page.extract_text() or ""
            pages.append(text)

        return "\n\n".join(pages)

    except DocumentProcessingError:
        raise

    except Exception as error:

        raise DocumentProcessingError(
            "Unable to read PDF document"
        ) from error


def extract_txt_text(file_bytes: bytes) -> str:

    try:

        return file_bytes.decode("utf-8-sig")

    except UnicodeDecodeError as error:

        raise DocumentProcessingError(
            "TXT files must use UTF-8 encoding"
        ) from error


def process_document(
    filename: str,
    file_bytes: bytes
) -> dict:

    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:

        raise UnsupportedDocumentError(
            "Only PDF and TXT files are supported"
        )

    if not file_bytes:

        raise DocumentProcessingError(
            "Uploaded file is empty"
        )

    if len(file_bytes) > MAX_FILE_SIZE:

        raise DocumentTooLargeError(
            "File cannot exceed 5 MB"
        )

    if extension == ".pdf":

        raw_text = extract_pdf_text(file_bytes)

    else:

        raw_text = extract_txt_text(file_bytes)

    cleaned_text = clean_text(raw_text)

    if not cleaned_text:

        raise DocumentProcessingError(
            "No readable text found in document"
        )

    if len(cleaned_text) > MAX_CONTENT_LENGTH:

        raise DocumentTooLargeError(
            "Extracted text cannot exceed 20000 characters"
        )

    title = clean_text(Path(filename).stem)[:200]

    if not title:
        title = "Untitled Document"

    return {
        "title": title,
        "content": cleaned_text,
        "source": "document"
    }
