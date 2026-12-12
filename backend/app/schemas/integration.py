
from pydantic import BaseModel


class GoogleConnectResponse(BaseModel):

    authorization_url: str
    expires_in_seconds: int


class GoogleConnectionStatus(BaseModel):

    provider: str = "google"
    connected: bool
    status: str

    provider_email: str | None = None
    granted_scopes: list[str] | None = None
    token_expires_at: str | None = None
    last_synced_at: str | None = None


class GoogleDisconnectResponse(BaseModel):

    status: str
    remote_revoked: bool | None = None
    message: str | None = None
