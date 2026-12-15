
from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from fastapi.security import OAuth2PasswordRequestForm

from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.user import User

from backend.app.schemas.auth import (
    UserRegister,
    UserResponse,
    UserProfileUpdate,
    TokenResponse
)

from backend.app.services.auth_service import (
    register_user,
    authenticate_user,
    update_user_profile,
    DuplicateUserError
)

from backend.app.utils.security import create_access_token
from backend.app.dependencies.auth import get_current_user


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    status_code=201,
    response_model=UserResponse
)
def register(
    data: UserRegister,
    db: Session = Depends(get_db)
):

    try:

        return register_user(
            db,
            data.email,
            data.password,
            full_name=data.full_name
        )

    except DuplicateUserError as error:

        raise HTTPException(
            status_code=409,
            detail=str(error)
        ) from error


@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):

    if len(form_data.password) > 128:

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user = authenticate_user(
        db,
        form_data.username,
        form_data.password
    )

    if user is None:

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    token = create_access_token(user.user_id)

    return {
        "access_token": token,
        "token_type": "bearer"
    }


@router.get(
    "/me",
    response_model=UserResponse
)
def get_profile(
    current_user: User = Depends(get_current_user)
):

    return current_user


@router.patch(
    "/me",
    response_model=UserResponse
)
def update_profile(
    data: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    return update_user_profile(
        db=db,
        user=current_user,
        full_name=data.full_name
    )
