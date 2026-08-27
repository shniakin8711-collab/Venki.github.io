from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.deps import require_permission
from app.core.rbac import UserRole
from app.core.security import hash_password
from app.core.tenant import TenantContext, get_current_tenant
from app.models import StaffProfile, StaffSchedule, StaffService, User
from app.schemas import StaffCreate, StaffOut
from app.services.billing import check_limit

router = APIRouter(prefix="/staff", tags=["staff"])


def _to_out(staff: StaffProfile) -> StaffOut:
    return StaffOut(
        id=staff.id,
        user_id=staff.user_id,
        full_name=staff.user.full_name,
        email=staff.user.email,
        phone=staff.user.phone,
        specialization=staff.specialization,
        commission_percent=staff.commission_percent,
        color=staff.color,
        is_bookable=staff.is_bookable,
        service_ids=[s.service_id for s in staff.services],
    )


@router.get("", response_model=list[StaffOut])
def list_staff(
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("staff")),
):
    rows = (
        db.query(StaffProfile)
        .options(joinedload(StaffProfile.user), joinedload(StaffProfile.services))
        .filter(StaffProfile.tenant_id == ctx.tenant.id)
        .all()
    )
    return [_to_out(s) for s in rows]


@router.post("", response_model=StaffOut)
def create_staff(
    data: StaffCreate,
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("staff")),
):
    check_limit(db, ctx.tenant.id, "masters")
    if (
        db.query(User)
        .filter(User.tenant_id == ctx.tenant.id, User.email == data.email)
        .first()
    ):
        raise HTTPException(status_code=400, detail="Email уже занят")
    user = User(
        tenant_id=ctx.tenant.id,
        email=data.email,
        phone=data.phone,
        full_name=data.full_name,
        hashed_password=hash_password(data.password),
        role=UserRole.MASTER,
        branch_id=data.branch_id,
    )
    db.add(user)
    db.flush()
    staff = StaffProfile(
        tenant_id=ctx.tenant.id,
        user_id=user.id,
        specialization=data.specialization,
        commission_percent=data.commission_percent,
        color=data.color,
    )
    db.add(staff)
    db.flush()
    for sid in data.service_ids:
        db.add(StaffService(staff_id=staff.id, service_id=sid))
    for sch in data.schedules:
        db.add(StaffSchedule(staff_id=staff.id, **sch.model_dump()))
    db.commit()
    staff = (
        db.query(StaffProfile)
        .options(joinedload(StaffProfile.user), joinedload(StaffProfile.services))
        .filter(StaffProfile.id == staff.id)
        .first()
    )
    return _to_out(staff)


@router.get("/{staff_id}", response_model=StaffOut)
def get_staff(
    staff_id: int,
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("staff")),
):
    staff = (
        db.query(StaffProfile)
        .options(joinedload(StaffProfile.user), joinedload(StaffProfile.services))
        .filter(StaffProfile.id == staff_id, StaffProfile.tenant_id == ctx.tenant.id)
        .first()
    )
    if not staff:
        raise HTTPException(status_code=404, detail="Мастер не найден")
    return _to_out(staff)
