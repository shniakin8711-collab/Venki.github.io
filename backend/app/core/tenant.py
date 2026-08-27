from dataclasses import dataclass

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.rbac import TENANT_SCOPED_ROLES, UserRole
from app.models import Tenant, User


@dataclass
class TenantContext:
    tenant: Tenant
    impersonating: bool = False


def get_current_tenant(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    x_tenant_slug: str | None = Header(default=None, alias="X-Tenant-Slug"),
) -> TenantContext:
    impersonating = False

    if user.role == UserRole.PLATFORM_SUPER_ADMIN:
        slug = x_tenant_slug
        if not slug:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Укажите X-Tenant-Slug для работы с tenant",
            )
        tenant = db.query(Tenant).filter(Tenant.slug == slug).first()
        if not tenant:
            raise HTTPException(status_code=404, detail="Tenant не найден")
        impersonating = True
        return TenantContext(tenant=tenant, impersonating=True)

    if user.role not in TENANT_SCOPED_ROLES or not user.tenant_id:
        raise HTTPException(status_code=403, detail="Нет привязки к салону")

    tenant = (
        db.query(Tenant)
        .options(joinedload(Tenant.subscriptions))
        .filter(Tenant.id == user.tenant_id)
        .first()
    )
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant не найден")
    if tenant.is_suspended or not tenant.is_active:
        raise HTTPException(status_code=403, detail="Салон приостановлен")

    # Optional slug header must match user's tenant
    if x_tenant_slug and x_tenant_slug != tenant.slug:
        raise HTTPException(status_code=403, detail="Доступ к другому tenant запрещён")

    return TenantContext(tenant=tenant, impersonating=impersonating)


def require_tenant_id(ctx: TenantContext = Depends(get_current_tenant)) -> int:
    return ctx.tenant.id
