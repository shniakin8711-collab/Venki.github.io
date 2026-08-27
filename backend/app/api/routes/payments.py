from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_permission
from app.core.rbac import PaymentStatus
from app.core.tenant import TenantContext, get_current_tenant
from app.models import Appointment, Client, Payment, User
from app.schemas import PaymentCreate, PaymentOut

router = APIRouter(prefix="/payments", tags=["payments"])


@router.get("", response_model=list[PaymentOut])
def list_payments(
    client_id: int | None = None,
    appointment_id: int | None = None,
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("payments")),
):
    q = db.query(Payment).filter(Payment.tenant_id == ctx.tenant.id)
    if client_id:
        q = q.filter(Payment.client_id == client_id)
    if appointment_id:
        q = q.filter(Payment.appointment_id == appointment_id)
    return q.order_by(Payment.created_at.desc()).limit(200).all()


@router.post("", response_model=PaymentOut)
def create_payment(
    data: PaymentCreate,
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    user: User = Depends(require_permission("payments")),
):
    client = db.query(Client).filter(Client.id == data.client_id, Client.tenant_id == ctx.tenant.id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Клиент не найден")
    if data.appointment_id:
        appt = (
            db.query(Appointment)
            .filter(Appointment.id == data.appointment_id, Appointment.tenant_id == ctx.tenant.id)
            .first()
        )
        if not appt:
            raise HTTPException(status_code=404, detail="Запись не найдена")
    payment = Payment(
        tenant_id=ctx.tenant.id,
        appointment_id=data.appointment_id,
        client_id=data.client_id,
        amount=data.amount,
        method=data.method,
        status=PaymentStatus.PAID,
        note=data.note,
        cashier_id=user.id,
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment


@router.post("/{payment_id}/refund", response_model=PaymentOut)
def refund_payment(
    payment_id: int,
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("payments")),
):
    payment = (
        db.query(Payment)
        .filter(Payment.id == payment_id, Payment.tenant_id == ctx.tenant.id)
        .first()
    )
    if not payment:
        raise HTTPException(status_code=404, detail="Платёж не найден")
    payment.status = PaymentStatus.REFUNDED
    db.commit()
    db.refresh(payment)
    return payment
