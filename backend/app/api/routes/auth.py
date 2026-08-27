from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.rbac import UserRole
from app.core.security import (
    create_access_token,
    create_refresh_token_value,
    hash_refresh_token,
    verify_password,
)
from app.models import RefreshToken, Tenant, User
from app.schemas import LoginRequest, RefreshRequest, TokenOut, UserOut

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


def _issue_tokens(db: Session, user: User) -> TokenOut:
    tenant_slug = None
    if user.tenant_id:
        tenant = db.get(Tenant, user.tenant_id)
        tenant_slug = tenant.slug if tenant else None

    extra = {
        "role": user.role.value,
        "tenant_id": user.tenant_id,
        "tenant_slug": tenant_slug,
    }
    access = create_access_token(user.id, extra)

    refresh_raw = create_refresh_token_value()
    refresh = RefreshToken(
        user_id=user.id,
        token_hash=hash_refresh_token(refresh_raw),
        expires_at=datetime.now(timezone.utc) + timedelta(days=30),
    )
    db.add(refresh)
    db.commit()

    return TokenOut(
        access_token=access,
        refresh_token=refresh_raw,
        tenant_id=user.tenant_id,
        tenant_slug=tenant_slug,
        role=user.role,
    )


def _find_user(db: Session, email: str, tenant_slug: str | None) -> User | None:
    q = db.query(User).options(joinedload(User.tenant)).filter(User.email == email)
    if tenant_slug:
        q = q.join(Tenant, User.tenant_id == Tenant.id).filter(Tenant.slug == tenant_slug)
    elif db.query(User).filter(User.email == email, User.role == UserRole.PLATFORM_SUPER_ADMIN).first():
        return db.query(User).filter(User.email == email, User.role == UserRole.PLATFORM_SUPER_ADMIN).first()
    return q.first()


@router.post("/login", response_model=TokenOut)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
    request: Request = None,
):
    ip = request.client.host if request and request.client else "unknown"
    _rate_limit(f"{ip}:{form_data.username}")
    user = _find_user(db, form_data.username, None)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Пользователь деактивирован")
    return _issue_tokens(db, user)


@router.post("/login-json", response_model=TokenOut)
def login_json(data: LoginRequest, db: Session = Depends(get_db), request: Request = None):
    ip = request.client.host if request and request.client else "unknown"
    _rate_limit(f"{ip}:{data.email}")
    user = _find_user(db, data.email, data.tenant_slug)
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Пользователь деактивирован")
    return _issue_tokens(db, user)


@router.post("/refresh", response_model=TokenOut)
def refresh_token(data: RefreshRequest, db: Session = Depends(get_db)):
    token_hash = hash_refresh_token(data.refresh_token)
    row = (
        db.query(RefreshToken)
        .filter(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked.is_(False),
            RefreshToken.expires_at > datetime.now(timezone.utc),
        )
        .first()
    )
    if not row:
        raise HTTPException(status_code=401, detail="Refresh token недействителен")
    user = db.get(User, row.user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="Пользователь не найден")
    row.revoked = True
    db.commit()
    return _issue_tokens(db, user)


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    out = UserOut.model_validate(user)
    if user.tenant_id:
        tenant = db.get(Tenant, user.tenant_id)
        out.tenant_slug = tenant.slug if tenant else None
    return out
