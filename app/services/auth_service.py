from datetime import timedelta

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import create_token, hash_password, verify_password
from app.models import User
from app.schemas import RefreshRequest, TokenPair, UserCreate, UserLogin


def register_user(db: Session, payload: UserCreate) -> User:
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status_code=409, detail="Email already registered")
    user = User(email=payload.email, full_name=payload.full_name, hashed_password=hash_password(payload.password), role=payload.role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def login_user(db: Session, payload: UserLogin) -> TokenPair:
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    return issue_tokens(user)


def issue_tokens(user: User) -> TokenPair:
    settings = get_settings()
    access = create_token(str(user.id), "access", claims={"role": user.role.value})
    refresh = create_token(str(user.id), "refresh", expires_delta=timedelta(days=settings.refresh_token_expire_days), claims={"role": user.role.value})
    return TokenPair(access_token=access, refresh_token=refresh)


def refresh_tokens(db: Session, payload: RefreshRequest) -> TokenPair:
    from app.core.security import decode_token

    try:
        decoded = decode_token(payload.refresh_token)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail="Invalid refresh token") from exc
    if decoded.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Refresh token required")
    user = db.get(User, int(decoded["sub"]))
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return issue_tokens(user)
