
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File
)

from sqlalchemy.orm import Session
from pydantic import ValidationError

from backend.app.database import get_db
from backend.app.models.user import User

from backend.app.dependencies.auth import get_current_user

from backend.app.schemas.information import (
    InformationInput,
    IngestionResponse
)

from backend.app.services.document_service import (
    process_document,
    MAX_FILE_SIZE,
    DocumentProcessingError,
    UnsupportedDocumentError,
    DocumentTooLargeError
)

from backend.app.services.note_service import create_note
from backend.app.exceptions import DuplicateNoteError


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


@router.post(
    "/upload",
    status_code=201,
    response_model=IngestionResponse
)
def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    try:

        file_bytes = file.file.read(MAX_FILE_SIZE + 1)

        extracted_data = process_document(
            file.filename or "",
            file_bytes
        )

        validated_data = InformationInput(
            **extracted_data
        )

        result = create_note(
            db,
            validated_data.model_dump(),
            current_user.user_id
        )

        return {
            "message": "Document ingested successfully",
            **result
        }

    except UnsupportedDocumentError as error:

        raise HTTPException(
            status_code=415,
            detail=str(error)
        ) from error

    except DocumentTooLargeError as error:

        raise HTTPException(
            status_code=413,
            detail=str(error)
        ) from error

    except DocumentProcessingError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        ) from error

    except ValidationError as error:

        raise HTTPException(
            status_code=422,
            detail="Invalid extracted document data"
        ) from error

    except DuplicateNoteError as error:

        raise HTTPException(
            status_code=409,
            detail=str(error)
        ) from error

    finally:

        file.file.close()
