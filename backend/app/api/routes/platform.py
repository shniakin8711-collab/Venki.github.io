from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.deps import get_current_user, require_permission
from app.core.rbac import SubscriptionStatus, UserRole
from app.models import Plan, Subscription, Tenant, User
from app.schemas import PlatformStatsOut, PlatformTenantOut, TenantOut
from app.services.audit import audit

router = APIRouter(prefix="/platform", tags=["platform"])


def _require_platform(user: User = Depends(get_current_user)) -> User:
    if user.role != UserRole.PLATFORM_SUPER_ADMIN:
        raise HTTPException(status_code=403, detail="Только platform admin")
    return user


@router.get("/stats", response_model=PlatformStatsOut)
def platform_stats(db: Session = Depends(get_db), _: User = Depends(_require_platform)):
    tenants_total = db.query(func.count(Tenant.id)).scalar() or 0
    tenants_active = (
        db.query(func.count(Tenant.id)).filter(Tenant.is_active.is_(True), Tenant.is_suspended.is_(False)).scalar()
        or 0
    )
    subs = (
        db.query(Subscription, Plan)
        .join(Plan, Subscription.plan_id == Plan.id)
        .filter(Subscription.status.in_([SubscriptionStatus.ACTIVE, SubscriptionStatus.TRIALING]))
        .all()
    )
    mrr = sum((p.price_monthly for s, p in subs if s.status == SubscriptionStatus.ACTIVE), Decimal("0"))
    return PlatformStatsOut(tenants_total=tenants_total, tenants_active=tenants_active, mrr=mrr)


@router.get("/tenants", response_model=list[PlatformTenantOut])
def list_tenants(db: Session = Depends(get_db), _: User = Depends(_require_platform)):
    tenants = db.query(Tenant).order_by(Tenant.created_at.desc()).all()
    result = []
    for t in tenants:
        sub = (
            db.query(Subscription)
            .options(joinedload(Subscription.plan))
            .filter(Subscription.tenant_id == t.id)
            .order_by(Subscription.id.desc())
            .first()
        )
        users_count = db.query(func.count(User.id)).filter(User.tenant_id == t.id).scalar() or 0
        mrr = sub.plan.price_monthly if sub and sub.status == SubscriptionStatus.ACTIVE else Decimal("0")
        result.append(
            PlatformTenantOut(
                id=t.id,
                name=t.name,
                slug=t.slug,
                is_active=t.is_active,
                is_suspended=t.is_suspended,
                primary_color=t.primary_color,
                currency_symbol=t.currency_symbol,
                plan_name=sub.plan.name if sub else None,
                subscription_status=sub.status if sub else None,
                mrr=mrr,
                users_count=users_count,
            )
        )
    return result


@router.post("/tenants/{tenant_id}/suspend")
def suspend_tenant(
    tenant_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(_require_platform),
):
    tenant = db.get(Tenant, tenant_id)
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant не найден")
    tenant.is_suspended = True
    audit(db, action="tenant.suspend", user_id=user.id, tenant_id=tenant_id)
    db.commit()
    return {"ok": True}


@router.post("/tenants/{tenant_id}/activate")
def activate_tenant(
    tenant_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(_require_platform),
):
    tenant = db.get(Tenant, tenant_id)
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant не найден")
    tenant.is_suspended = False
    tenant.is_active = True
    audit(db, action="tenant.activate", user_id=user.id, tenant_id=tenant_id)
    db.commit()
    return {"ok": True}


@router.get("/tenants/{slug}", response_model=TenantOut)
def get_tenant_public(slug: str, db: Session = Depends(get_db)):
    tenant = db.query(Tenant).filter(Tenant.slug == slug, Tenant.is_active.is_(True)).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Салон не найден")
    return tenant
