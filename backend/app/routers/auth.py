"""Authentication endpoints: JWT login + current-user lookup.

The frontend logs in here (JSON body), stores the returned access token, and
sends it as `Authorization: Bearer <token>` on subsequent PHI requests.
"""
from fastapi import APIRouter, Depends, HTTPException, status

from ..config import Settings, get_settings
from ..schemas import LoginRequest, TokenResponse, UserResponse
from ..security import User, authenticate_user, create_access_token, get_current_user

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(
    req: LoginRequest,
    settings: Settings = Depends(get_settings),
) -> TokenResponse:
    user = authenticate_user(req.username, req.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password.",
        )
    token = create_access_token(user, settings)
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        expires_in=settings.jwt_expire_minutes * 60,
        user=UserResponse(
            username=user.username,
            full_name=user.full_name,
            role=user.role,
            provider_id=user.provider_id,
        ),
    )


@router.get("/me", response_model=UserResponse)
def read_current_user(current_user: User = Depends(get_current_user)) -> UserResponse:
    """Return the authenticated user — handy for the frontend to validate a stored token."""
    return UserResponse(**current_user.model_dump())
