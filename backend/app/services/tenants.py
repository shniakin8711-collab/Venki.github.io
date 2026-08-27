import re
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.rbac import PlanCode, SubscriptionStatus, UserRole
from app.core.security import hash_password
from app.models import Branch, Plan, SalonSettings, Subscription, Tenant, User
from app.services.billing import seed_plans

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def normalize_slug(raw: str) -> str:
    slug = raw.strip().lower().replace("_", "-").replace(" ", "-")
    slug = re.sub(r"[^a-z0-9-]", "", slug)
    slug = re.sub(r"-+", "-", slug).strip("-")
    if not slug or not SLUG_RE.match(slug):
        raise HTTPException(status_code=400, detail="Некорректный slug")
    return slug


def register_tenant(
    db: Session,
    *,
    salon_name: str,
    slug: str,
    owner_email: str,
    owner_password: str,
    owner_name: str,
    city: str | None = None,
) -> tuple[Tenant, User]:
    seed_plans(db)
    slug = normalize_slug(slug)

    if db.query(Tenant).filter(Tenant.slug == slug).first():
        raise HTTPException(status_code=409, detail="Slug уже занят")

    pro_plan = db.query(Plan).filter(Plan.code == PlanCode.PRO).first()
    if not pro_plan:
        raise HTTPException(status_code=500, detail="План Pro не найден")

    tenant = Tenant(name=salon_name, slug=slug)
    db.add(tenant)
    db.flush()

    now = datetime.now(timezone.utc)
    db.add(
        Subscription(
            tenant_id=tenant.id,
            plan_id=pro_plan.id,
            status=SubscriptionStatus.TRIALING,
            trial_ends_at=now + timedelta(days=14),
            current_period_start=now,
        )
    )

    branch = Branch(
        tenant_id=tenant.id,
        name=f"{salon_name} — главный",
        address=city,
        phone=None,
    )
    db.add(branch)
    db.flush()

    owner = User(
        tenant_id=tenant.id,
        email=owner_email,
        full_name=owner_name,
        hashed_password=hash_password(owner_password),
        role=UserRole.OWNER,
        branch_id=branch.id,
    )
    db.add(owner)

    db.add(
        SalonSettings(
            tenant_id=tenant.id,
            salon_name=salon_name,
            primary_color=tenant.primary_color,
        )
    )

    db.commit()
    db.refresh(tenant)
    db.refresh(owner)
    return tenant, owner
