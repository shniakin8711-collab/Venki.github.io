from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_permission
from app.core.rbac import PaymentStatus
from app.models import Appointment, Client, Payment, User
from app.schemas import PaymentCreate, PaymentOut

router = APIRouter(prefix="/payments", tags=["payments"])


@router.get("", response_model=list[PaymentOut])
def list_payments(
    client_id: int | None = None,
    appointment_id: int | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("payments")),
):
    q = db.query(Payment)
    if client_id:
        q = q.filter(Payment.client_id == client_id)
    if appointment_id:
        q = q.filter(Payment.appointment_id == appointment_id)
    return q.order_by(Payment.created_at.desc()).limit(200).all()


@router.post("", response_model=PaymentOut)
def create_payment(
    data: PaymentCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_permission("payments")),
):
    if not db.get(Client, data.client_id):
        raise HTTPException(status_code=404, detail="Клиент не найден")
    if data.appointment_id and not db.get(Appointment, data.appointment_id):
        raise HTTPException(status_code=404, detail="Запись не найдена")
    payment = Payment(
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
    _: User = Depends(require_permission("payments")),
):
    payment = db.get(Payment, payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Платёж не найден")
    payment.status = PaymentStatus.REFUNDED
    db.commit()
    db.refresh(payment)
    return payment
