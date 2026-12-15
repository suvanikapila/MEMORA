
from datetime import datetime

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ConfigDict,
    field_validator
)


def normalize_name(value):

    if isinstance(value, str):
        return " ".join(value.split())

    return value


class UserRegister(BaseModel):

    email: EmailStr

    full_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    password: str = Field(
        min_length=8,
        max_length=128
    )

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value):

        if isinstance(value, str):
            return value.strip().lower()

        return value

    @field_validator("full_name", mode="before")
    @classmethod
    def validate_name(cls, value):

        return normalize_name(value)


class UserProfileUpdate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    full_name: str = Field(
        min_length=2,
        max_length=100
    )

    @field_validator("full_name", mode="before")
    @classmethod
    def validate_name(cls, value):

        return normalize_name(value)


class UserResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    user_id: int
    full_name: str | None = None
    email: EmailStr
    is_active: bool
    created_at: datetime


class TokenResponse(BaseModel):

    access_token: str
    token_type: str = "bearer"
