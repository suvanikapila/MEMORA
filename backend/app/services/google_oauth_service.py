
import os
import secrets
import hashlib
import base64

from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

import httpx

from sqlalchemy import select, delete
from sqlalchemy.orm import Session
from dotenv import load_dotenv

from backend.app.models.connected_account import ConnectedAccount
from backend.app.models.oauth_state import OAuthState
from backend.app.models.user import User

from backend.app.utils.encryption import (
    encrypt_token,
    decrypt_token,
)

load_dotenv()


class GoogleOAuthError(RuntimeError):
    pass


class GoogleOAuthService:

    AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
    TOKEN_URL = "https://oauth2.googleapis.com/token"
    REVOKE_URL = "https://oauth2.googleapis.com/revoke"

    PROFILE_URL = (
        "https://gmail.googleapis.com/gmail/v1/users/me/profile"
    )

    SCOPES = (
        "https://www.googleapis.com/auth/gmail.readonly",
        "https://www.googleapis.com/auth/calendar.readonly",
        "https://www.googleapis.com/auth/calendar.events",
        "https://www.googleapis.com/auth/tasks",
    )

    STATE_EXPIRY_MINUTES = 10

    @staticmethod
    def now():
        return datetime.now(timezone.utc)

    @staticmethod
    def hash_state(state):
        return hashlib.sha256(
            state.encode("utf-8")
        ).hexdigest()

    @staticmethod
    def generate_challenge(verifier):

        digest = hashlib.sha256(
            verifier.encode("utf-8")
        ).digest()

        return base64.urlsafe_b64encode(
            digest
        ).decode("utf-8").rstrip("=")

    def configuration(self):

        config = {
            "client_id": os.getenv("GOOGLE_CLIENT_ID"),
            "client_secret": os.getenv("GOOGLE_CLIENT_SECRET"),
            "redirect_uri": os.getenv("GOOGLE_REDIRECT_URI"),
        }

        if not all(config.values()):
            raise GoogleOAuthError(
                "Google OAuth configuration is incomplete"
            )

        return config

    def get_account(self, db: Session, user_id: int):

        return db.scalar(
            select(ConnectedAccount).where(
                ConnectedAccount.user_id == user_id,
                ConnectedAccount.provider == "google",
            )
        )

    def create_authorization_url(
        self,
        db: Session,
        user_id: int,
    ):

        config = self.configuration()

        state = secrets.token_urlsafe(32)
        verifier = secrets.token_urlsafe(64)

        challenge = self.generate_challenge(verifier)

        db.execute(
            delete(OAuthState).where(
                OAuthState.expires_at <= self.now()
            )
        )

        oauth_state = OAuthState(
            state_hash=self.hash_state(state),
            user_id=user_id,
            encrypted_code_verifier=encrypt_token(verifier),
            expires_at=self.now() + timedelta(
                minutes=self.STATE_EXPIRY_MINUTES
            ),
        )

        db.add(oauth_state)
        db.commit()

        params = {
            "client_id": config["client_id"],
            "redirect_uri": config["redirect_uri"],
            "response_type": "code",
            "scope": " ".join(self.SCOPES),
            "access_type": "offline",
            "prompt": "consent",
            "state": state,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
        }

        return self.AUTH_URL + "?" + urlencode(params)

    def consume_state(self, db: Session, state: str):

        result = db.execute(
            delete(OAuthState)
            .where(
                OAuthState.state_hash == self.hash_state(state),
                OAuthState.expires_at > self.now(),
            )
            .returning(
                OAuthState.user_id,
                OAuthState.encrypted_code_verifier,
            )
        ).first()

        db.commit()

        if result is None:
            raise GoogleOAuthError(
                "Invalid, expired or previously used OAuth state"
            )

        return (
            result.user_id,
            decrypt_token(result.encrypted_code_verifier),
        )

    def token_request(self, payload):

        try:

            response = httpx.post(
                self.TOKEN_URL,
                data=payload,
                timeout=20.0,
            )

            if response.status_code != 200:

                try:
                    error = response.json().get("error")
                except ValueError:
                    error = None

                if error == "invalid_grant":
                    raise GoogleOAuthError("invalid_grant")

                raise GoogleOAuthError(
                    "Google token request failed"
                )

            data = response.json()

            if not data.get("access_token"):
                raise GoogleOAuthError(
                    "Google did not return an access token"
                )

            return data

        except (httpx.HTTPError, ValueError):

            raise GoogleOAuthError(
                "Unable to communicate with Google"
            ) from None

    def get_google_email(self, access_token):

        try:

            response = httpx.get(
                self.PROFILE_URL,
                headers={
                    "Authorization": f"Bearer {access_token}"
                },
                timeout=20.0,
            )

            response.raise_for_status()

            email = response.json().get("emailAddress")

            if not email:
                raise GoogleOAuthError(
                    "Google account identification failed"
                )

            return email

        except (httpx.HTTPError, ValueError):

            raise GoogleOAuthError(
                "Unable to retrieve Google account profile"
            ) from None

    def validate_scopes(self, scopes):

        granted = set(scopes.split())

        required = set(self.SCOPES)

        if not required.issubset(granted):

            raise GoogleOAuthError(
                "Required Google permissions were not granted"
            )

    def complete_authorization(
        self,
        db: Session,
        code: str,
        state: str,
    ):

        config = self.configuration()

        user_id, verifier = self.consume_state(db, state)

        tokens = self.token_request({
            "client_id": config["client_id"],
            "client_secret": config["client_secret"],
            "redirect_uri": config["redirect_uri"],
            "grant_type": "authorization_code",
            "code": code,
            "code_verifier": verifier,
        })

        access_token = tokens["access_token"]
        refresh_token = tokens.get("refresh_token")
        scopes = tokens.get("scope", "")

        self.validate_scopes(scopes)

        email = self.get_google_email(access_token)

        # Lock the parent user to serialize connection updates.
        user = db.scalar(
            select(User)
            .where(User.user_id == user_id)
            .with_for_update()
        )

        if user is None or not user.is_active:

            db.rollback()

            raise GoogleOAuthError(
                "MEMORA user is unavailable"
            )

        account = self.get_account(db, user_id)

        if account is None:

            if not refresh_token:

                db.rollback()

                raise GoogleOAuthError(
                    "Offline access was not granted"
                )

            account = ConnectedAccount(
                user_id=user_id,
                provider="google",
            )

            db.add(account)

        elif not refresh_token:

            if (
                account.provider_email != email
                or not account.encrypted_refresh_token
            ):

                db.rollback()

                raise GoogleOAuthError(
                    "Google refresh token is unavailable"
                )

        if account.provider_email != email:
            account.gmail_history_id = None
            account.gmail_last_synced_at = None
        
        account.provider_email = email

        account.encrypted_access_token = encrypt_token(
            access_token
        )

        if refresh_token:

            account.encrypted_refresh_token = encrypt_token(
                refresh_token
            )

        account.token_expires_at = (
            self.now()
            + timedelta(
                seconds=int(tokens.get("expires_in", 3600))
            )
        )

        account.granted_scopes = scopes
        account.connection_status = "connected"
        account.last_synced_at = None

        db.commit()

        return {
            "status": "connected",
            "provider": "google",
        }

    def get_valid_access_token(
        self,
        db: Session,
        user_id: int,
    ):

        config = self.configuration()

        account = self.get_account(db, user_id)

        if account is None:

            db.rollback()

            raise GoogleOAuthError(
                "Google account is not connected"
            )

        if account.connection_status != "connected":

            db.rollback()

            raise GoogleOAuthError(
                "Google account requires reconnection"
            )

        if account.token_expires_at > (
            self.now() + timedelta(seconds=60)
        ):

            token = decrypt_token(
                account.encrypted_access_token
            )

            db.rollback()

            return token

        account_id = account.account_id

        previous_access = account.encrypted_access_token
        previous_refresh = account.encrypted_refresh_token
        previous_scopes = account.granted_scopes

        db.rollback()

        if not previous_refresh:

            raise GoogleOAuthError(
                "Refresh token is unavailable"
            )

        refresh_token = decrypt_token(previous_refresh)

        try:

            tokens = self.token_request({
                "client_id": config["client_id"],
                "client_secret": config["client_secret"],
                "grant_type": "refresh_token",
                "refresh_token": refresh_token,
            })

        except GoogleOAuthError as error:

            if str(error) == "invalid_grant":

                current = db.scalar(
                    select(ConnectedAccount)
                    .where(
                        ConnectedAccount.account_id == account_id,
                        ConnectedAccount.user_id == user_id,
                    )
                    .with_for_update()
                    .execution_options(populate_existing=True)
                )

                if (
                    current is not None
                    and current.encrypted_access_token
                    == previous_access
                    and current.encrypted_refresh_token
                    == previous_refresh
                ):

                    current.connection_status = (
                        "reconnect_required"
                    )

                    db.commit()

                else:
                    db.rollback()

            raise

        scopes = tokens.get("scope", previous_scopes)

        self.validate_scopes(scopes)

        current = db.scalar(
            select(ConnectedAccount)
            .where(
                ConnectedAccount.account_id == account_id,
                ConnectedAccount.user_id == user_id,
            )
            .with_for_update()
            .execution_options(populate_existing=True)
        )

        if current is None:

            db.rollback()

            raise GoogleOAuthError(
                "Google account was disconnected"
            )

        if (
            current.encrypted_access_token != previous_access
            or current.encrypted_refresh_token != previous_refresh
        ):

            if (
                current.connection_status == "connected"
                and current.token_expires_at > self.now()
            ):

                token = decrypt_token(
                    current.encrypted_access_token
                )

                db.rollback()

                return token

            db.rollback()

            raise GoogleOAuthError(
                "Connection changed; retry the request"
            )

        access_token = tokens["access_token"]

        current.encrypted_access_token = encrypt_token(
            access_token
        )

        if tokens.get("refresh_token"):

            current.encrypted_refresh_token = encrypt_token(
                tokens["refresh_token"]
            )

        current.token_expires_at = (
            self.now()
            + timedelta(
                seconds=int(tokens.get("expires_in", 3600))
            )
        )

        current.granted_scopes = scopes
        current.connection_status = "connected"

        db.commit()

        return access_token

    def get_status(self, db: Session, user_id: int):

        account = self.get_account(db, user_id)

        if account is None:

            return {
                "provider": "google",
                "connected": False,
                "status": "disconnected",
            }

        return {
            "provider": account.provider,
            "connected": (
                account.connection_status == "connected"
            ),
            "status": account.connection_status,
            "provider_email": account.provider_email,
            "granted_scopes": account.granted_scopes.split(),
            "token_expires_at": (
                account.token_expires_at.isoformat()
            ),
            "last_synced_at": (
                account.last_synced_at.isoformat()
                if account.last_synced_at
                else None
            ),
        }

    def disconnect(self, db: Session, user_id: int):

        account = db.scalar(
            select(ConnectedAccount)
            .where(
                ConnectedAccount.user_id == user_id,
                ConnectedAccount.provider == "google",
            )
            .with_for_update()
        )

        db.execute(
            delete(OAuthState).where(
                OAuthState.user_id == user_id
            )
        )

        if account is None:

            db.commit()

            return {
                "status": "disconnected",
                "remote_revoked": None,
            }

        encrypted = (
            account.encrypted_refresh_token
            or account.encrypted_access_token
        )

        db.delete(account)
        db.commit()

        revoked = False

        try:

            token = decrypt_token(encrypted)

            response = httpx.post(
                self.REVOKE_URL,
                data={"token": token},
                timeout=20.0,
            )

            revoked = response.status_code == 200

        except (httpx.HTTPError, RuntimeError):
            pass

        return {
            "status": "disconnected",
            "remote_revoked": revoked,
            "message": (
                "Google account disconnected"
                if revoked
                else "Local credentials removed. "
                     "Review Google account permissions manually."
            ),
        }


google_oauth_service = GoogleOAuthService()
