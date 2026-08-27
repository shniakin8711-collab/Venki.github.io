from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    create_access_token,
    create_refresh_token_value,
    hash_refresh_token,
)
from app.models import RefreshToken
from app.schemas import SignupRequest, SignupResponse
from app.services.tenants import register_tenant

router = APIRouter(prefix="/signup", tags=["signup"])


@router.post("", response_model=SignupResponse)
def signup(data: SignupRequest, db: Session = Depends(get_db)):
    tenant, owner = register_tenant(
        db,
        salon_name=data.salon_name,
        slug=data.slug,
        owner_email=data.owner_email,
        owner_password=data.owner_password,
        owner_name=data.owner_name,
        city=data.city,
    )
    refresh_raw = create_refresh_token_value()
    db.add(
        RefreshToken(
            user_id=owner.id,
            token_hash=hash_refresh_token(refresh_raw),
            expires_at=datetime.now(timezone.utc) + timedelta(days=30),
        )
    )
    db.commit()
    access = create_access_token(
        owner.id,
        {"role": owner.role.value, "tenant_id": tenant.id, "tenant_slug": tenant.slug},
    )
    return SignupResponse(
        tenant_id=tenant.id,
        tenant_slug=tenant.slug,
        salon_name=tenant.name,
        access_token=access,
        refresh_token=refresh_raw,
    )
