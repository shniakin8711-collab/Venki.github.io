from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_permission
from app.core.tenant import TenantContext, get_current_tenant
from app.models import SalonSettings, User
from app.schemas import SettingsOut, SettingsUpdate

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("", response_model=SettingsOut)
def get_settings(
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("settings")),
):
    settings = db.query(SalonSettings).filter(SalonSettings.tenant_id == ctx.tenant.id).first()
    if not settings:
        settings = SalonSettings(tenant_id=ctx.tenant.id, salon_name=ctx.tenant.name)
        db.add(settings)
        db.commit()
        db.refresh(settings)
    return settings


@router.patch("", response_model=SettingsOut)
def update_settings(
    data: SettingsUpdate,
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("settings")),
):
    settings = db.query(SalonSettings).filter(SalonSettings.tenant_id == ctx.tenant.id).first()
    if not settings:
        settings = SalonSettings(tenant_id=ctx.tenant.id)
        db.add(settings)
        db.flush()
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(settings, k, v)
    db.commit()
    db.refresh(settings)
    return settings
