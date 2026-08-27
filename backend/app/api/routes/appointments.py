from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, require_permission
from app.core.rbac import AppointmentStatus, UserRole
from app.core.tenant import TenantContext, get_current_tenant
from app.models import User
from app.schemas import AppointmentCreate, AppointmentOut, AppointmentUpdate
from app.services import appointments as svc

router = APIRouter(prefix="/appointments", tags=["appointments"])


@router.get("", response_model=list[AppointmentOut])
def list_appointments(
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    master_id: int | None = None,
    client_id: int | None = None,
    status: AppointmentStatus | None = None,
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    user: User = Depends(require_permission("appointments")),
):
    if user.role == UserRole.MASTER and user.staff_profile:
        master_id = user.staff_profile.id
    rows = svc.list_appointments(db, ctx.tenant.id, date_from, date_to, master_id, client_id, status)
    return [svc.serialize_appointment(a) for a in rows]


@router.post("", response_model=AppointmentOut)
def create_appointment(
    data: AppointmentCreate,
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("appointments")),
):
    appt = svc.create_appointment(db, data, ctx.tenant.id)
    return svc.serialize_appointment(appt)


@router.get("/{appointment_id}", response_model=AppointmentOut)
def get_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("appointments")),
):
    return svc.serialize_appointment(svc.get_appointment(db, appointment_id, ctx.tenant.id))


@router.patch("/{appointment_id}", response_model=AppointmentOut)
def update_appointment(
    appointment_id: int,
    data: AppointmentUpdate,
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    user: User = Depends(require_permission("appointments")),
):
    if user.role == UserRole.MASTER:
        appt = svc.get_appointment(db, appointment_id, ctx.tenant.id)
        if not user.staff_profile or appt.master_id != user.staff_profile.id:
            raise HTTPException(status_code=403, detail="Недостаточно прав")
        data = AppointmentUpdate(status=data.status, notes=data.notes, cancel_reason=data.cancel_reason)
    appt = svc.update_appointment(db, appointment_id, data, ctx.tenant.id)
    return svc.serialize_appointment(appt)
