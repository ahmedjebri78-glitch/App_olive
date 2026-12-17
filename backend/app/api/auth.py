"""Authentication and farmer profile endpoints (JWT + Demo Mode login)."""

from __future__ import annotations

import uuid
from datetime import timedelta
from typing import Optional

import jwt
from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.database.seed import hash_password, utc_now, verify_password
from app.models.db_models import User
from app.schemas.api_schemas import (
    AuthTokenResponse,
    UserLoginRequest,
    UserProfileResponse,
    UserProfileUpdateRequest,
    UserRegisterRequest,
)

router = APIRouter(prefix="/auth", tags=["Authentication & Profile"])


def _create_access_token(user_id: str) -> str:
    settings = get_settings()
    exp = utc_now() + timedelta(minutes=settings.jwt_expire_minutes)
    payload = {"sub": user_id, "exp": exp}
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def _to_user_response(u: User) -> UserProfileResponse:
    return UserProfileResponse(
        id=u.id,
        full_name=u.full_name,
        email=u.email,
        preferred_language=u.preferred_language,  # type: ignore[arg-type]
        farm_name=u.farm_name,
        farm_location=u.farm_location,
        avatar_url=u.avatar_url,
        is_demo_user=u.is_demo_user,
        created_at=u.created_at,
    )


def get_optional_user(
    authorization: Optional[str] = Header(default=None),
    db: Session = Depends(get_db),
) -> Optional[User]:
    if not authorization or not authorization.lower().startswith("bearer "):
        return None
    token = authorization.split(" ", 1)[1].strip()
    settings = get_settings()
    try:
        decoded = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        user_id = decoded.get("sub")
        if not user_id:
            return None
        return db.query(User).filter(User.id == user_id).first()
    except Exception:
        return None


def get_current_user(
    user: Optional[User] = Depends(get_optional_user),
) -> User:
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Provide a valid Bearer JWT token or use Demo Login.",
        )
    return user


@router.post("/register", response_model=AuthTokenResponse, summary="Register a new farmer account")
def register(payload: UserRegisterRequest, db: Session = Depends(get_db)) -> AuthTokenResponse:
    existing = db.query(User).filter(User.email == payload.email.lower().strip()).first()
    if existing:
        raise HTTPException(status_code=400, detail="An account with this email already exists.")
    user = User(
        id=f"user-{uuid.uuid4().hex[:8]}",
        full_name=payload.full_name.strip(),
        email=payload.email.lower().strip(),
        password_hash=hash_password(payload.password),
        preferred_language=payload.preferred_language,
        farm_name=payload.farm_name.strip(),
        farm_location=payload.farm_location.strip(),
        is_demo_user=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return AuthTokenResponse(access_token=_create_access_token(user.id), user=_to_user_response(user))


@router.post("/login", response_model=AuthTokenResponse, summary="Authenticate with email and password")
def login(payload: UserLoginRequest, db: Session = Depends(get_db)) -> AuthTokenResponse:
    user = db.query(User).filter(User.email == payload.email.lower().strip()).first()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    return AuthTokenResponse(access_token=_create_access_token(user.id), user=_to_user_response(user))


@router.post("/demo-login", response_model=AuthTokenResponse, summary="Instant Demo Mode farmer session")
def demo_login(db: Session = Depends(get_db)) -> AuthTokenResponse:
    user = db.query(User).filter(User.is_demo_user == True).first()  # noqa: E712
    if user is None:
        user = User(
            id="user-demo-01",
            full_name="Ahmed Jebri",
            email="ahmed.jebri@demo.local",
            password_hash=hash_password("oliveshield2026"),
            preferred_language="fr",
            farm_name="Oliveraie de Kalâa Kebira – Parcelle Nord",
            farm_location="Kalâa Kebira, Sousse, Tunisia",
            is_demo_user=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    return AuthTokenResponse(access_token=_create_access_token(user.id), user=_to_user_response(user))


@router.get("/me", response_model=UserProfileResponse, summary="Get authenticated farmer profile")
def me(user: User = Depends(get_current_user)) -> UserProfileResponse:
    return _to_user_response(user)


@router.patch("/profile", response_model=UserProfileResponse, summary="Update authenticated farmer profile")
def update_profile(
    payload: UserProfileUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserProfileResponse:
    if payload.full_name is not None:
        user.full_name = payload.full_name.strip()
    if payload.preferred_language is not None:
        user.preferred_language = payload.preferred_language
    if payload.farm_name is not None:
        user.farm_name = payload.farm_name.strip()
    if payload.farm_location is not None:
        user.farm_location = payload.farm_location.strip()
    user.updated_at = utc_now()
    db.commit()
    db.refresh(user)
    return _to_user_response(user)
