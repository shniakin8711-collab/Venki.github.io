import logging
from datetime import datetime, timedelta, timezone

from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session, joinedload

from app.core.database import SessionLocal
from app.core.rbac import AppointmentStatus
from app.models import Appointment, SalonSettings

logger = logging.getLogger("angel.reminders")
scheduler = BackgroundScheduler(timezone="Asia/Almaty")


def send_reminder_stub(appointment: Appointment, settings: SalonSettings) -> None:
    """Интерфейс провайдера уведомлений (SMS/Email/Telegram — заглушка)."""
    template = settings.notification_template or "Напоминание о записи"
    text = template.format(
        client_name=appointment.client.full_name if appointment.client else "",
        datetime=appointment.starts_at.strftime("%d.%m.%Y %H:%M"),
    )
    channels = []
    if settings.email_enabled:
        channels.append("email")
    if settings.sms_enabled:
        channels.append("sms")
    if settings.telegram_enabled:
        channels.append("telegram")
    logger.info("REMINDER [%s] to %s: %s", ",".join(channels) or "log", appointment.client_id, text)


def process_reminders() -> None:
    db: Session = SessionLocal()
    try:
        settings = db.query(SalonSettings).first()
        hours = settings.reminder_hours_before if settings else 24
        now = datetime.now(timezone.utc)
        window_end = now + timedelta(hours=hours)
        appts = (
            db.query(Appointment)
            .options(joinedload(Appointment.client))
            .filter(
                Appointment.reminder_sent.is_(False),
                Appointment.status.in_([AppointmentStatus.NEW, AppointmentStatus.CONFIRMED]),
                Appointment.starts_at >= now,
                Appointment.starts_at <= window_end,
            )
            .all()
        )
        for appt in appts:
            if settings:
                send_reminder_stub(appt, settings)
            appt.reminder_sent = True
        db.commit()
    finally:
        db.close()


def start_scheduler() -> None:
    if not scheduler.running:
        scheduler.add_job(process_reminders, "interval", minutes=15, id="reminders", replace_existing=True)
        scheduler.start()
        logger.info("Reminder scheduler started")
