from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.security import create_access_token, verify_password
from app.models import User
from app.schemas import LoginRequest, TokenOut, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])

_login_attempts: dict[str, list[float]] = {}


def _rate_limit(key: str, limit: int = 10, window_sec: int = 300) -> None:
    import time

    now = time.time()
    attempts = _login_attempts.setdefault(key, [])
    _login_attempts[key] = [t for t in attempts if now - t < window_sec]
    if len(_login_attempts[key]) >= limit:
        raise HTTPException(status_code=429, detail="Слишком много попыток входа")
    _login_attempts[key].append(now)


@router.post("/login", response_model=TokenOut)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
    request: Request = None,
):
    ip = request.client.host if request and request.client else "unknown"
    _rate_limit(f"{ip}:{form_data.username}")
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Пользователь деактивирован")
    token = create_access_token(user.id, {"role": user.role.value})
    return TokenOut(access_token=token)


@router.post("/login-json", response_model=TokenOut)
def login_json(data: LoginRequest, db: Session = Depends(get_db), request: Request = None):
    ip = request.client.host if request and request.client else "unknown"
    _rate_limit(f"{ip}:{data.email}")
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")
    token = create_access_token(user.id, {"role": user.role.value})
    return TokenOut(access_token=token)


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user
