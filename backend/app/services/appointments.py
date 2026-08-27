from datetime import datetime, timedelta, timezone
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from app.core.rbac import AppointmentStatus, StockMovementType
from app.models import (
    Appointment,
    AppointmentItem,
    Client,
    Product,
    Service,
    ServiceConsumable,
    StaffProfile,
    StockMovement,
)
from app.schemas import AppointmentCreate, AppointmentUpdate


def _aware(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def check_conflicts(
    db: Session,
    tenant_id: int,
    master_id: int,
    starts_at: datetime,
    ends_at: datetime,
    room_id: int | None = None,
    exclude_id: int | None = None,
) -> None:
    starts_at = _aware(starts_at)
    ends_at = _aware(ends_at)
    active = [
        AppointmentStatus.NEW,
        AppointmentStatus.CONFIRMED,
        AppointmentStatus.ARRIVED,
        AppointmentStatus.IN_PROGRESS,
    ]
    q = db.query(Appointment).filter(
        Appointment.tenant_id == tenant_id,
        Appointment.status.in_(active),
        Appointment.starts_at < ends_at,
        Appointment.ends_at > starts_at,
    )
    if exclude_id:
        q = q.filter(Appointment.id != exclude_id)

    if q.filter(Appointment.master_id == master_id).first():
        raise HTTPException(status_code=409, detail="Мастер уже занят в это время")
    if room_id and q.filter(Appointment.room_id == room_id).first():
        raise HTTPException(status_code=409, detail="Кабинет уже занят в это время")


def build_items(db: Session, service_ids: list[int], tenant_id: int) -> tuple[list[dict], Decimal, int]:
    if not service_ids:
        raise HTTPException(status_code=400, detail="Нужна хотя бы одна услуга")
    services = (
        db.query(Service)
        .filter(Service.id.in_(service_ids), Service.is_active.is_(True), Service.tenant_id == tenant_id)
        .all()
    )
    if len(services) != len(set(service_ids)):
        raise HTTPException(status_code=400, detail="Услуга не найдена или неактивна")
    by_id = {s.id: s for s in services}
    items: list[dict] = []
    total = Decimal("0")
    duration = 0
    for sid in service_ids:
        s = by_id[sid]
        items.append(
            {
                "service_id": s.id,
                "price": s.price,
                "duration_minutes": s.duration_minutes,
                "quantity": 1,
            }
        )
        total += s.price
        duration += s.duration_minutes
    return items, total, duration


def serialize_appointment(a: Appointment) -> dict:
    return {
        "id": a.id,
        "branch_id": a.branch_id,
        "client_id": a.client_id,
        "master_id": a.master_id,
        "room_id": a.room_id,
        "starts_at": a.starts_at,
        "ends_at": a.ends_at,
        "status": a.status,
        "notes": a.notes,
        "cancel_reason": a.cancel_reason,
        "total_amount": a.total_amount,
        "discount_amount": a.discount_amount,
        "client_name": a.client.full_name if a.client else None,
        "master_name": a.master.user.full_name if a.master and a.master.user else None,
        "items": [
            {
                "id": i.id,
                "service_id": i.service_id,
                "price": i.price,
                "duration_minutes": i.duration_minutes,
                "quantity": i.quantity,
                "service_name": i.service.name if i.service else None,
            }
            for i in a.items
        ],
    }


def get_appointment(db: Session, appointment_id: int, tenant_id: int) -> Appointment:
    appt = (
        db.query(Appointment)
        .options(
            joinedload(Appointment.client),
            joinedload(Appointment.master).joinedload(StaffProfile.user),
            joinedload(Appointment.items).joinedload(AppointmentItem.service),
        )
        .filter(Appointment.id == appointment_id, Appointment.tenant_id == tenant_id)
        .first()
    )
    if not appt:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    return appt


def create_appointment(db: Session, data: AppointmentCreate, tenant_id: int) -> Appointment:
    client = db.query(Client).filter(Client.id == data.client_id, Client.tenant_id == tenant_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Клиент не найден")
    master = (
        db.query(StaffProfile)
        .filter(StaffProfile.id == data.master_id, StaffProfile.tenant_id == tenant_id)
        .first()
    )
    if not master or not master.is_bookable:
        raise HTTPException(status_code=404, detail="Мастер не найден")

    items_data, total, duration = build_items(db, data.service_ids, tenant_id)
    starts = _aware(data.starts_at)
    ends = starts + timedelta(minutes=duration)
    check_conflicts(db, tenant_id, data.master_id, starts, ends, data.room_id)

    discount = data.discount_amount or Decimal("0")
    appt = Appointment(
        tenant_id=tenant_id,
        branch_id=data.branch_id or 1,
        client_id=data.client_id,
        master_id=data.master_id,
        room_id=data.room_id,
        starts_at=starts,
        ends_at=ends,
        status=AppointmentStatus.NEW,
        notes=data.notes,
        total_amount=max(total - discount, Decimal("0")),
        discount_amount=discount,
    )
    db.add(appt)
    db.flush()
    for item in items_data:
        db.add(AppointmentItem(appointment_id=appt.id, **item))
    db.commit()
    return get_appointment(db, appt.id, tenant_id)


def update_appointment(db: Session, appointment_id: int, data: AppointmentUpdate, tenant_id: int) -> Appointment:
    appt = get_appointment(db, appointment_id, tenant_id)
    payload = data.model_dump(exclude_unset=True)
    service_ids = payload.pop("service_ids", None)

    if service_ids is not None:
        items_data, total, duration = build_items(db, service_ids, tenant_id)
        for old in list(appt.items):
            db.delete(old)
        db.flush()
        for item in items_data:
            db.add(AppointmentItem(appointment_id=appt.id, **item))
        starts = _aware(payload.get("starts_at", appt.starts_at))
        appt.starts_at = starts
        appt.ends_at = starts + timedelta(minutes=duration)
        discount = payload.get("discount_amount", appt.discount_amount)
        appt.total_amount = max(total - (discount or Decimal("0")), Decimal("0"))
    elif "starts_at" in payload:
        duration = int((appt.ends_at - appt.starts_at).total_seconds() // 60)
        starts = _aware(payload["starts_at"])
        appt.starts_at = starts
        appt.ends_at = starts + timedelta(minutes=duration)

    for field in ("client_id", "master_id", "room_id", "notes", "status", "cancel_reason"):
        if field in payload:
            setattr(appt, field, payload[field])

    if "discount_amount" in payload and service_ids is None:
        appt.discount_amount = payload["discount_amount"]
        items_total = sum((i.price * i.quantity for i in appt.items), Decimal("0"))
        appt.total_amount = max(items_total - appt.discount_amount, Decimal("0"))

    if data.status == AppointmentStatus.CANCELLED and not data.cancel_reason:
        appt.cancel_reason = appt.cancel_reason or "Отменено"

    check_conflicts(db, tenant_id, appt.master_id, appt.starts_at, appt.ends_at, appt.room_id, appt.id)

    if data.status == AppointmentStatus.COMPLETED:
        auto_consume_stock(db, appt)

    db.commit()
    return get_appointment(db, appt.id, tenant_id)


def auto_consume_stock(db: Session, appt: Appointment) -> None:
    for item in appt.items:
        consumables = db.query(ServiceConsumable).filter(ServiceConsumable.service_id == item.service_id).all()
        for c in consumables:
            product = db.get(Product, c.product_id)
            if not product or product.tenant_id != appt.tenant_id:
                continue
            qty = c.qty * item.quantity
            product.stock_qty = (product.stock_qty or Decimal("0")) - qty
            db.add(
                StockMovement(
                    tenant_id=appt.tenant_id,
                    product_id=product.id,
                    movement_type=StockMovementType.AUTO,
                    qty=qty,
                    note=f"Автосписание по записи #{appt.id}",
                    appointment_id=appt.id,
                )
            )


def list_appointments(
    db: Session,
    tenant_id: int,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    master_id: int | None = None,
    client_id: int | None = None,
    status: AppointmentStatus | None = None,
) -> list[Appointment]:
    q = (
        db.query(Appointment)
        .options(
            joinedload(Appointment.client),
            joinedload(Appointment.master).joinedload(StaffProfile.user),
            joinedload(Appointment.items).joinedload(AppointmentItem.service),
        )
        .filter(Appointment.tenant_id == tenant_id)
    )
    if date_from:
        q = q.filter(Appointment.starts_at >= _aware(date_from))
    if date_to:
        q = q.filter(Appointment.starts_at < _aware(date_to))
    if master_id:
        q = q.filter(Appointment.master_id == master_id)
    if client_id:
        q = q.filter(Appointment.client_id == client_id)
    if status:
        q = q.filter(Appointment.status == status)
    return q.order_by(Appointment.starts_at.asc()).all()
