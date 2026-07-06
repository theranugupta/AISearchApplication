"""JWT authentication for the secured PHI endpoints.

Demo-grade: users live in the in-memory store below with hashed passwords, and
tokens are signed with a symmetric HS256 secret from settings. In production,
replace the user store with your IdP / database and use OAuth2/OIDC, and add
audit logging for every patient search (see README → Security notes).

The token carries the user's role and (for providers) their `provider_id`, which
the patient-search endpoint uses to enforce row-level scoping server-side.
"""
from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext
from pydantic import BaseModel

from .config import Settings, get_settings

# pbkdf2_sha256 is pure-Python (no native bcrypt build needed) — fine for a demo.
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

# tokenUrl is used by the OpenAPI docs "Authorize" button; login also accepts JSON.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")


class User(BaseModel):
    username: str
    full_name: str
    # "admin" may search all patients; "provider" is scoped to their own panel.
    role: str
    provider_id: Optional[str] = None


class UserInDB(User):
    hashed_password: str


# ---- Demo user store. Passwords are hashed once at import time. ----
DEMO_USERS = {
    "admin": UserInDB(
        username="admin",
        full_name="Admin User",
        role="admin",
        provider_id=None,
        hashed_password=pwd_context.hash("admin123"),
    ),
    "dr.smith": UserInDB(
        username="dr.smith",
        full_name="Dr. Alice Smith",
        role="provider",
        provider_id="doc_0007",
        hashed_password=pwd_context.hash("provider123"),
    ),
}


def authenticate_user(username: str, password: str) -> Optional[UserInDB]:
    """Return the user record if credentials are valid, else None."""
    user = DEMO_USERS.get(username)
    if not user or not pwd_context.verify(password, user.hashed_password):
        return None
    return user


def create_access_token(user: UserInDB, settings: Settings) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user.username,
        "role": user.role,
        "provider_id": user.provider_id,
        "iat": now,
        "exp": now + timedelta(minutes=settings.jwt_expire_minutes),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    settings: Settings = Depends(get_settings),
) -> User:
    """FastAPI dependency: decode + validate the bearer JWT, return the user."""
    credentials_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm]
        )
    except jwt.PyJWTError:
        raise credentials_exc

    username = payload.get("sub")
    if not username or username not in DEMO_USERS:
        raise credentials_exc

    return User(
        username=username,
        full_name=DEMO_USERS[username].full_name,
        role=payload.get("role", "provider"),
        provider_id=payload.get("provider_id"),
    )
