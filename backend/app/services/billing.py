from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.core.rbac import PlanCode, SubscriptionStatus, UserRole
from app.models import Client, Plan, StaffProfile, Subscription, Tenant, Branch


class BillingError(HTTPException):
    def __init__(self, code: str, detail: str):
        super().__init__(status_code=402, detail={"code": code, "message": detail})


def get_active_subscription(db: Session, tenant_id: int) -> Subscription | None:
    return (
        db.query(Subscription)
        .options(joinedload(Subscription.plan))
        .filter(
            Subscription.tenant_id == tenant_id,
            Subscription.status.in_([SubscriptionStatus.TRIALING, SubscriptionStatus.ACTIVE]),
        )
        .order_by(Subscription.id.desc())
        .first()
    )


def get_plan_limits(db: Session, tenant_id: int) -> Plan:
    sub = get_active_subscription(db, tenant_id)
    if not sub:
        plan = db.query(Plan).filter(Plan.code == PlanCode.FREE).first()
        if not plan:
            raise HTTPException(status_code=500, detail="Планы не настроены")
        return plan
    if sub.status == SubscriptionStatus.TRIALING and sub.trial_ends_at:
        if sub.trial_ends_at < datetime.now(timezone.utc):
            sub.status = SubscriptionStatus.EXPIRED
            db.commit()
            free = db.query(Plan).filter(Plan.code == PlanCode.FREE).first()
            return free or sub.plan
    return sub.plan


def check_limit(db: Session, tenant_id: int, resource: str) -> None:
    plan = get_plan_limits(db, tenant_id)
    if resource == "masters":
        limit = plan.max_masters
        if limit is None:
            return
        count = (
            db.query(func.count(StaffProfile.id))
            .join(StaffProfile.user)
            .filter(
                StaffProfile.tenant_id == tenant_id,
                StaffProfile.is_bookable.is_(True),
            )
            .scalar()
            or 0
        )
        if count >= limit:
            raise BillingError("TENANT_LIMIT_EXCEEDED", f"Лимит мастеров ({limit}) для тарифа {plan.name}")
    elif resource == "branches":
        limit = plan.max_branches
        if limit is None:
            return
        count = db.query(func.count(Branch.id)).filter(Branch.tenant_id == tenant_id).scalar() or 0
        if count >= limit:
            raise BillingError("TENANT_LIMIT_EXCEEDED", f"Лимит филиалов ({limit}) для тарифа {plan.name}")
    elif resource == "clients":
        limit = plan.max_clients
        if limit is None:
            return
        count = db.query(func.count(Client.id)).filter(Client.tenant_id == tenant_id).scalar() or 0
        if count >= limit:
            raise BillingError("TENANT_LIMIT_EXCEEDED", f"Лимит клиентов ({limit}) для тарифа {plan.name}")


def upgrade_plan(db: Session, tenant_id: int, plan_code: PlanCode) -> Subscription:
    plan = db.query(Plan).filter(Plan.code == plan_code).first()
    if not plan:
        raise HTTPException(status_code=404, detail="План не найден")
    sub = get_active_subscription(db, tenant_id)
    now = datetime.now(timezone.utc)
    if sub:
        sub.plan_id = plan.id
        sub.status = SubscriptionStatus.ACTIVE
        sub.current_period_start = now
        sub.trial_ends_at = None
    else:
        sub = Subscription(
            tenant_id=tenant_id,
            plan_id=plan.id,
            status=SubscriptionStatus.ACTIVE,
            current_period_start=now,
        )
        db.add(sub)
    db.commit()
    db.refresh(sub)
    return sub


def seed_plans(db: Session) -> None:
    if db.query(Plan).first():
        return
    plans = [
        Plan(code=PlanCode.FREE, name="Free", price_monthly=0, max_masters=2, max_branches=1, max_clients=100, sms_enabled=False, api_enabled=False),
        Plan(code=PlanCode.PRO, name="Pro", price_monthly=9990, max_masters=10, max_branches=3, max_clients=None, sms_enabled=True, api_enabled=False),
        Plan(code=PlanCode.BUSINESS, name="Business", price_monthly=24990, max_masters=None, max_branches=None, max_clients=None, sms_enabled=True, api_enabled=True),
    ]
    db.add_all(plans)
    db.commit()
