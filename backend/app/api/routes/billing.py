from decimal import Decimal

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.deps import require_permission
from app.core.rbac import PlanCode, UserRole
from app.core.tenant import TenantContext, get_current_tenant
from app.models import Branch, Client, Plan, StaffProfile, Subscription, User
from app.schemas import BillingUsageOut, PlanOut, SubscriptionOut, UpgradePlanRequest
from app.services.billing import get_active_subscription, upgrade_plan

router = APIRouter(prefix="/billing", tags=["billing"])


@router.get("/plans", response_model=list[PlanOut])
def list_plans(db: Session = Depends(get_db)):
    return db.query(Plan).filter(Plan.is_active.is_(True)).order_by(Plan.price_monthly).all()


@router.get("/subscription", response_model=SubscriptionOut)
def current_subscription(
    ctx: TenantContext = Depends(get_current_tenant),
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("billing")),
):
    sub = get_active_subscription(db, ctx.tenant.id)
    if not sub:
        free = db.query(Plan).filter(Plan.code == PlanCode.FREE).first()
        return SubscriptionOut(id=0, status="expired", plan=PlanOut.model_validate(free))
    return sub


@router.get("/usage", response_model=BillingUsageOut)
def usage(
    ctx: TenantContext = Depends(get_current_tenant),
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("billing")),
):
    from app.services.billing import get_plan_limits

    plan = get_plan_limits(db, ctx.tenant.id)
    masters = db.query(func.count(StaffProfile.id)).filter(StaffProfile.tenant_id == ctx.tenant.id).scalar() or 0
    branches = db.query(func.count(Branch.id)).filter(Branch.tenant_id == ctx.tenant.id).scalar() or 0
    clients = db.query(func.count(Client.id)).filter(Client.tenant_id == ctx.tenant.id).scalar() or 0
    return BillingUsageOut(masters=masters, branches=branches, clients=clients, plan=PlanOut.model_validate(plan))


@router.post("/upgrade", response_model=SubscriptionOut)
def upgrade(
    data: UpgradePlanRequest,
    ctx: TenantContext = Depends(get_current_tenant),
    db: Session = Depends(get_db),
    user: User = Depends(require_permission("billing")),
):
    if user.role not in (UserRole.OWNER, UserRole.PLATFORM_SUPER_ADMIN):
        from fastapi import HTTPException

        raise HTTPException(status_code=403, detail="Только владелец может менять тариф")
    sub = upgrade_plan(db, ctx.tenant.id, data.plan_code)
    sub = (
        db.query(Subscription)
        .options(joinedload(Subscription.plan))
        .filter(Subscription.id == sub.id)
        .first()
    )
    return sub
