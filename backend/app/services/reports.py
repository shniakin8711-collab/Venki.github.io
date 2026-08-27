from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.rbac import AppointmentStatus, PaymentStatus
from app.models import Appointment, AppointmentItem, Client, Payment, Service, ServiceCategory, StaffProfile, User
from app.schemas import DashboardOut, ReportSummary, RevenueByItem


def _day_bounds(d: date) -> tuple[datetime, datetime]:
    start = datetime(d.year, d.month, d.day, tzinfo=timezone.utc)
    end = start + timedelta(days=1)
    return start, end


def revenue_between(db: Session, tenant_id: int, start: datetime, end: datetime) -> Decimal:
    val = (
        db.query(func.coalesce(func.sum(Payment.amount), 0))
        .filter(
            Payment.tenant_id == tenant_id,
            Payment.status == PaymentStatus.PAID,
            Payment.created_at >= start,
            Payment.created_at < end,
        )
        .scalar()
    )
    return Decimal(str(val))


def dashboard(db: Session, tenant_id: int) -> DashboardOut:
    today = datetime.now(timezone.utc).date()
    start, end = _day_bounds(today)
    week_start = start - timedelta(days=start.weekday())
    month_start = datetime(today.year, today.month, 1, tzinfo=timezone.utc)

    today_appts = (
        db.query(func.count(Appointment.id))
        .filter(
            Appointment.tenant_id == tenant_id,
            Appointment.starts_at >= start,
            Appointment.starts_at < end,
        )
        .filter(Appointment.status.notin_([AppointmentStatus.CANCELLED]))
        .scalar()
        or 0
    )

    # Occupancy: completed+active minutes today / (masters * 8h)
    masters = (
        db.query(func.count(StaffProfile.id))
        .filter(StaffProfile.tenant_id == tenant_id, StaffProfile.is_bookable.is_(True))
        .scalar()
        or 1
    )
    booked_minutes = (
        db.query(
            func.coalesce(
                func.sum(func.extract("epoch", Appointment.ends_at - Appointment.starts_at) / 60),
                0,
            )
        )
        .filter(
            Appointment.tenant_id == tenant_id,
            Appointment.starts_at >= start,
            Appointment.starts_at < end,
            Appointment.status.notin_([AppointmentStatus.CANCELLED, AppointmentStatus.NO_SHOW]),
        )
        .scalar()
        or 0
    )
    capacity = masters * 8 * 60
    occupancy = round(float(booked_minutes) / capacity * 100, 1) if capacity else 0

    return DashboardOut(
        today_appointments=today_appts,
        today_revenue=revenue_between(db, tenant_id, start, end),
        week_revenue=revenue_between(db, tenant_id, week_start, end),
        month_revenue=revenue_between(db, tenant_id, month_start, end),
        active_clients=db.query(func.count(Client.id))
        .filter(Client.tenant_id == tenant_id, Client.is_active.is_(True))
        .scalar()
        or 0,
        occupancy_percent=min(occupancy, 100.0),
    )


def report_summary(db: Session, tenant_id: int, period_from: date, period_to: date) -> ReportSummary:
    start = datetime(period_from.year, period_from.month, period_from.day, tzinfo=timezone.utc)
    end = datetime(period_to.year, period_to.month, period_to.day, tzinfo=timezone.utc) + timedelta(days=1)

    appts = (
        db.query(Appointment)
        .filter(Appointment.tenant_id == tenant_id, Appointment.starts_at >= start, Appointment.starts_at < end)
        .all()
    )
    completed = [a for a in appts if a.status == AppointmentStatus.COMPLETED]
    cancelled = [a for a in appts if a.status == AppointmentStatus.CANCELLED]
    no_show = [a for a in appts if a.status == AppointmentStatus.NO_SHOW]
    revenue = revenue_between(db, tenant_id, start, end)
    avg_check = (revenue / len(completed)) if completed else Decimal("0")

    # repeat clients: >1 completed ever intersecting period clients
    client_counts = (
        db.query(Appointment.client_id, func.count(Appointment.id))
        .filter(Appointment.tenant_id == tenant_id, Appointment.status == AppointmentStatus.COMPLETED)
        .group_by(Appointment.client_id)
        .having(func.count(Appointment.id) > 1)
        .all()
    )
    period_client_ids = {a.client_id for a in completed}
    repeat = sum(1 for cid, _ in client_counts if cid in period_client_ids)

    by_master_rows = (
        db.query(User.full_name, func.coalesce(func.sum(Appointment.total_amount), 0), func.count(Appointment.id))
        .join(StaffProfile, StaffProfile.user_id == User.id)
        .join(Appointment, Appointment.master_id == StaffProfile.id)
        .filter(
            Appointment.tenant_id == tenant_id,
            Appointment.starts_at >= start,
            Appointment.starts_at < end,
            Appointment.status == AppointmentStatus.COMPLETED,
        )
        .group_by(User.full_name)
        .all()
    )
    by_service_rows = (
        db.query(Service.name, func.coalesce(func.sum(AppointmentItem.price), 0), func.count(AppointmentItem.id))
        .join(AppointmentItem, AppointmentItem.service_id == Service.id)
        .join(Appointment, Appointment.id == AppointmentItem.appointment_id)
        .filter(
            Appointment.tenant_id == tenant_id,
            Appointment.starts_at >= start,
            Appointment.starts_at < end,
            Appointment.status == AppointmentStatus.COMPLETED,
        )
        .group_by(Service.name)
        .all()
    )
    by_category_rows = (
        db.query(
            ServiceCategory.name,
            func.coalesce(func.sum(AppointmentItem.price), 0),
            func.count(AppointmentItem.id),
        )
        .join(Service, Service.category_id == ServiceCategory.id)
        .join(AppointmentItem, AppointmentItem.service_id == Service.id)
        .join(Appointment, Appointment.id == AppointmentItem.appointment_id)
        .filter(
            Appointment.tenant_id == tenant_id,
            Appointment.starts_at >= start,
            Appointment.starts_at < end,
            Appointment.status == AppointmentStatus.COMPLETED,
        )
        .group_by(ServiceCategory.name)
        .all()
    )

    return ReportSummary(
        period_from=period_from,
        period_to=period_to,
        revenue=revenue,
        appointments_total=len(appts),
        completed=len(completed),
        cancelled=len(cancelled),
        no_show=len(no_show),
        avg_check=avg_check.quantize(Decimal("0.01")),
        repeat_clients=repeat,
        by_master=[RevenueByItem(name=n, amount=Decimal(str(a)), count=c) for n, a, c in by_master_rows],
        by_service=[RevenueByItem(name=n, amount=Decimal(str(a)), count=c) for n, a, c in by_service_rows],
        by_category=[RevenueByItem(name=n, amount=Decimal(str(a)), count=c) for n, a, c in by_category_rows],
    )
