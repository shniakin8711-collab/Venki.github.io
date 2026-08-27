"""Seed SaaS demo: platform admin + 2 tenants."""

from __future__ import annotations

import random
from datetime import date, datetime, timedelta, time, timezone
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.rbac import (
    AppointmentStatus,
    PaymentMethod,
    PaymentStatus,
    PlanCode,
    SubscriptionStatus,
    UserRole,
)
from app.core.security import hash_password
from app.models import (
    Appointment,
    AppointmentItem,
    Branch,
    Client,
    Payment,
    Plan,
    Product,
    SalonSettings,
    Service,
    ServiceCategory,
    StaffProfile,
    StaffSchedule,
    StaffService,
    Subscription,
    Tenant,
    User,
)
from app.services.billing import seed_plans

FIRST = ["Айгерим", "Алина", "Дарья", "Мария", "Сауле", "Асель", "Лейла"]
LAST = ["Ахметова", "Иванова", "Каримова", "Петрова", "Смагулова"]


def _seed_tenant_crm(
    db: Session,
    tenant: Tenant,
    branch: Branch,
    owner: User,
    *,
    master_count: int,
    client_count: int,
    service_count: int,
) -> None:
    categories = []
    for i, name in enumerate(["Стрижки", "Маникюр", "Косметология", "Укладки"]):
        cat = ServiceCategory(tenant_id=tenant.id, name=name, sort_order=i + 1)
        db.add(cat)
        categories.append(cat)
    db.flush()

    services = []
    specs = [
        ("Женская стрижка", 0, 60, 8000),
        ("Мужская стрижка", 0, 40, 5000),
        ("Маникюр", 1, 60, 6000),
        ("Педикюр", 1, 90, 10000),
        ("Чистка лица", 2, 75, 15000),
        ("Укладка", 3, 45, 7000),
    ]
    for name, cat_i, dur, price in specs[:service_count]:
        s = Service(
            tenant_id=tenant.id,
            category_id=categories[cat_i].id,
            name=name,
            duration_minutes=dur,
            price=Decimal(price),
            cost_price=Decimal(price) // 4,
        )
        db.add(s)
        services.append(s)
    db.flush()

    staff_list: list[StaffProfile] = []
    for i in range(master_count):
        u = User(
            tenant_id=tenant.id,
            email=f"master{i+1}@{tenant.slug.replace('-', '')}.kz",
            full_name=f"Мастер {i+1} {tenant.name[:10]}",
            hashed_password=hash_password("master123"),
            role=UserRole.MASTER,
            branch_id=branch.id,
        )
        db.add(u)
        db.flush()
        st = StaffProfile(
            tenant_id=tenant.id,
            user_id=u.id,
            specialization="Стилист",
            color=["#C45C76", "#5B8C5A", "#D4A373"][i % 3],
        )
        db.add(st)
        db.flush()
        for weekday in range(6):
            db.add(StaffSchedule(staff_id=st.id, weekday=weekday, start_time=time(10, 0), end_time=time(20, 0)))
        for s in services[: min(3, len(services))]:
            db.add(StaffService(staff_id=st.id, service_id=s.id))
        staff_list.append(st)
    db.flush()

    clients = []
    for i in range(client_count):
        c = Client(
            tenant_id=tenant.id,
            full_name=f"{random.choice(FIRST)} {random.choice(LAST)}",
            phone=f"+7705{tenant.id:02d}{i:06d}",
            branch_id=branch.id,
        )
        db.add(c)
        clients.append(c)
    db.flush()

    product = Product(
        tenant_id=tenant.id,
        name="Гель-лак",
        sku=f"GEL-{tenant.id}",
        price=Decimal("2500"),
        stock_qty=Decimal("20"),
        min_stock=Decimal("5"),
        branch_id=branch.id,
    )
    db.add(product)
    db.flush()

    today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    rng = random.Random(tenant.id)
    for day_offset in range(0, 14):
        day = today + timedelta(days=day_offset)
        for _ in range(rng.randint(2, 5)):
            master = rng.choice(staff_list)
            client = rng.choice(clients)
            service = rng.choice(services)
            starts = day.replace(hour=rng.randint(10, 17), minute=0)
            appt = Appointment(
                tenant_id=tenant.id,
                branch_id=branch.id,
                client_id=client.id,
                master_id=master.id,
                starts_at=starts,
                ends_at=starts + timedelta(minutes=service.duration_minutes),
                status=AppointmentStatus.CONFIRMED if day_offset > 0 else AppointmentStatus.NEW,
                total_amount=service.price,
            )
            db.add(appt)
            db.flush()
            db.add(
                AppointmentItem(
                    appointment_id=appt.id,
                    service_id=service.id,
                    price=service.price,
                    duration_minutes=service.duration_minutes,
                )
            )
            if day_offset < 0:
                db.add(
                    Payment(
                        tenant_id=tenant.id,
                        appointment_id=appt.id,
                        client_id=client.id,
                        amount=service.price,
                        method=PaymentMethod.CARD,
                        status=PaymentStatus.PAID,
                        cashier_id=owner.id,
                    )
                )


def seed(db: Session) -> None:
    if db.query(Tenant).first():
        print("Seed skipped")
        return

    seed_plans(db)
    free = db.query(Plan).filter(Plan.code == PlanCode.FREE).first()
    pro = db.query(Plan).filter(Plan.code == PlanCode.PRO).first()
    now = datetime.now(timezone.utc)

    # Platform admin
    db.add(
        User(
            tenant_id=None,
            email="platform@angelbeauty.kz",
            full_name="Platform Admin",
            hashed_password=hash_password("platform123"),
            role=UserRole.PLATFORM_SUPER_ADMIN,
        )
    )

    # Tenant 1 — Angel Beauty Pro
    t1 = Tenant(name="Angel Beauty", slug="angel-beauty-almaty")
    db.add(t1)
    db.flush()
    db.add(Subscription(tenant_id=t1.id, plan_id=pro.id, status=SubscriptionStatus.ACTIVE, current_period_start=now))
    b1 = Branch(tenant_id=t1.id, name="Angel Beauty — Алматы", address="пр. Абая 150")
    db.add(b1)
    db.flush()
    owner1 = User(
        tenant_id=t1.id,
        email="owner@angelbeauty.kz",
        full_name="Айгуль Нурланова",
        hashed_password=hash_password("owner123"),
        role=UserRole.OWNER,
        branch_id=b1.id,
    )
    db.add(owner1)
    db.add(SalonSettings(tenant_id=t1.id, salon_name="Angel Beauty"))
    db.flush()
    _seed_tenant_crm(db, t1, b1, owner1, master_count=6, client_count=50, service_count=6)

    # Tenant 2 — Demo Studio Free
    t2 = Tenant(name="Demo Studio", slug="demo-studio-astana")
    db.add(t2)
    db.flush()
    db.add(Subscription(tenant_id=t2.id, plan_id=free.id, status=SubscriptionStatus.ACTIVE, current_period_start=now))
    b2 = Branch(tenant_id=t2.id, name="Demo Studio — Астана")
    db.add(b2)
    db.flush()
    owner2 = User(
        tenant_id=t2.id,
        email="demo@demo.kz",
        full_name="Demo Owner",
        hashed_password=hash_password("demo123"),
        role=UserRole.OWNER,
        branch_id=b2.id,
    )
    db.add(owner2)
    db.add(SalonSettings(tenant_id=t2.id, salon_name="Demo Studio"))
    db.flush()
    _seed_tenant_crm(db, t2, b2, owner2, master_count=2, client_count=15, service_count=4)

    db.commit()
    print("SaaS seed OK: platform + 2 tenants")


def main() -> None:
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()


if __name__ == "__main__":
    main()
