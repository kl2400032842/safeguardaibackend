from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.models import User
from app.schemas import Profile, RefreshRequest, TokenPair, UserCreate, UserLogin, UserRead
from app.services.auth_service import login_user, refresh_tokens, register_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserRead)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    return register_user(db, payload)


@router.post("/login", response_model=TokenPair)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    return login_user(db, payload)


@router.post("/refresh", response_model=TokenPair)
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    return refresh_tokens(db, payload)


@router.get("/profile", response_model=Profile)
def profile(user: User = Depends(get_current_user)):
    return {"user": user}


@router.post("/logout")
def logout():
    return {"message": "Client token discarded. Add token blacklist with Redis for strict server-side logout."}
