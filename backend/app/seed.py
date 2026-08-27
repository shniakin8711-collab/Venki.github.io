"""Seed demo salon Angel Beauty (idempotent)."""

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
    UserRole,
)
from app.core.security import hash_password
from app.models import (
    Appointment,
    AppointmentItem,
    Branch,
    Client,
    Payment,
    Product,
    Room,
    SalonSettings,
    Service,
    ServiceCategory,
    ServiceConsumable,
    StaffProfile,
    StaffSchedule,
    StaffService,
    User,
)

FIRST = [
    "Айгерим", "Алина", "Дарья", "Елена", "Жанна", "Камила", "Мария", "Назерке",
    "Ольга", "Сауле", "Татьяна", "Улболсын", "Фатима", "Халида", "Шынар",
    "Асель", "Ботагоз", "Гульнара", "Диана", "Зарина", "Индира", "Лейла",
    "Меруерт", "Нургуль", "Перизат",
]
LAST = [
    "Ахметова", "Бекова", "Васильева", "Дуйсенова", "Ермекова", "Жумабаева",
    "Иванова", "Каримова", "Ли", "Мухамедова", "Нурланова", "Оспанова",
    "Петрова", "Рахимова", "Смагулова", "Токтарова", "Утешева", "Фёдорова",
]


def seed(db: Session) -> None:
    if db.query(SalonSettings).first():
        print("Seed skipped: data already present")
        return

    branch = Branch(
        name="Angel Beauty — Алматы",
        address="пр. Абая 150, Алматы",
        phone="+77001234567",
        timezone="Asia/Almaty",
        currency="KZT",
        work_start=time(9, 0),
        work_end=time(21, 0),
    )
    db.add(branch)
    db.flush()

    db.add(
        SalonSettings(
            salon_name="Angel Beauty",
            primary_color="#C45C76",
            currency="KZT",
            currency_symbol="₸",
            timezone="Asia/Almaty",
        )
    )

    owner = User(
        email="owner@angelbeauty.kz",
        phone="+77001110001",
        full_name="Айгуль Нурланова",
        hashed_password=hash_password("owner123"),
        role=UserRole.OWNER,
        branch_id=branch.id,
    )
    admin = User(
        email="admin@angelbeauty.kz",
        phone="+77001110002",
        full_name="Администратор Салона",
        hashed_password=hash_password("admin123"),
        role=UserRole.ADMIN,
        branch_id=branch.id,
    )
    receptionist = User(
        email="reception@angelbeauty.kz",
        phone="+77001110003",
        full_name="Ресепшн Ангел",
        hashed_password=hash_password("reception123"),
        role=UserRole.RECEPTIONIST,
        branch_id=branch.id,
    )
    db.add_all([owner, admin, receptionist])
    db.flush()

    rooms = [Room(branch_id=branch.id, name=n) for n in ("Кабинет 1", "Кабинет 2", "Маникюр-зона", "Косметология")]
    db.add_all(rooms)
    db.flush()

    categories_data = [
        ("Стрижки", 1),
        ("Окрашивание", 2),
        ("Маникюр / Педикюр", 3),
        ("Косметология", 4),
        ("Укладки и уход", 5),
    ]
    categories: list[ServiceCategory] = []
    for name, order in categories_data:
        cat = ServiceCategory(name=name, sort_order=order)
        db.add(cat)
        categories.append(cat)
    db.flush()

    services_spec = [
        (0, "Женская стрижка", 60, 8000, 1500),
        (0, "Мужская стрижка", 40, 5000, 800),
        (0, "Стрижка чёлки", 20, 2500, 300),
        (0, "Детская стрижка", 30, 4000, 500),
        (1, "Окрашивание в один тон", 120, 18000, 6000),
        (1, "Мелирование", 150, 22000, 7000),
        (1, "Балаяж", 180, 35000, 10000),
        (1, "Тонирование", 90, 12000, 4000),
        (1, "Окрашивание корней", 90, 14000, 4500),
        (2, "Маникюр классический", 60, 6000, 1200),
        (2, "Маникюр с покрытием", 90, 9000, 2000),
        (2, "Педикюр", 90, 10000, 2200),
        (2, "Снятие покрытия", 20, 2000, 200),
        (2, "Наращивание ногтей", 150, 18000, 5000),
        (3, "Чистка лица", 75, 15000, 3500),
        (3, "Уход за лицом", 60, 12000, 3000),
        (3, "Массаж лица", 45, 8000, 1000),
        (3, "Пилинги", 50, 16000, 4000),
        (4, "Укладка", 45, 7000, 1000),
        (4, "Вечерняя причёска", 90, 15000, 2000),
        (4, "Кератиновый уход", 150, 40000, 12000),
        (4, "Восстанавливающая маска", 40, 6000, 1500),
        (4, "Пакет: стрижка + укладка", 100, 14000, 2500),
    ]
    services: list[Service] = []
    for cat_idx, name, dur, price, cost in services_spec:
        s = Service(
            category_id=categories[cat_idx].id,
            name=name,
            duration_minutes=dur,
            price=Decimal(price),
            cost_price=Decimal(cost),
            is_package="Пакет" in name,
        )
        db.add(s)
        services.append(s)
    db.flush()

    masters_data = [
        ("master1@angelbeauty.kz", "Айжан Серикова", "Стилист-колорист", "#C45C76", [0, 1, 2, 3, 4, 5, 6, 7, 8, 18, 19, 20]),
        ("master2@angelbeauty.kz", "Дана Касымова", "Парикмахер", "#5B8C5A", [0, 1, 2, 3, 18, 19, 21, 22]),
        ("master3@angelbeauty.kz", "Мадина Омарова", "Nail-мастер", "#D4A373", [9, 10, 11, 12, 13]),
        ("master4@angelbeauty.kz", "Еркежан Алиева", "Nail-мастер", "#E07A5F", [9, 10, 11, 12]),
        ("master5@angelbeauty.kz", "Сабина Ким", "Косметолог", "#7B6B8A", [14, 15, 16, 17]),
        ("master6@angelbeauty.kz", "Аружан Бекова", "Стилист", "#3D5A80", [0, 1, 4, 5, 18, 19, 20, 22]),
    ]
    staff_list: list[StaffProfile] = []
    staff_service_map: dict[int, list[int]] = {}
    for i, (email, name, spec, color, svc_idx) in enumerate(masters_data):
        u = User(
            email=email,
            phone=f"+770022200{i+10}",
            full_name=name,
            hashed_password=hash_password("master123"),
            role=UserRole.MASTER,
            branch_id=branch.id,
        )
        db.add(u)
        db.flush()
        st = StaffProfile(
            user_id=u.id,
            specialization=spec,
            commission_percent=Decimal("40.00"),
            color=color,
        )
        db.add(st)
        db.flush()
        for weekday in range(7):
            db.add(
                StaffSchedule(
                    staff_id=st.id,
                    weekday=weekday,
                    start_time=time(10, 0) if weekday < 6 else time(11, 0),
                    end_time=time(20, 0) if weekday < 6 else time(18, 0),
                    is_day_off=(weekday == 0 and i % 2 == 0),
                )
            )
        linked: list[int] = []
        for idx in svc_idx:
            db.add(StaffService(staff_id=st.id, service_id=services[idx].id))
            linked.append(services[idx].id)
        staff_service_map[st.id] = linked
        staff_list.append(st)
    db.flush()

    products = [
        Product(name="Краска для волос 60мл", sku="DYE-60", unit="шт", price=Decimal("4500"), cost_price=Decimal("2800"), stock_qty=Decimal("40"), min_stock=Decimal("10"), branch_id=branch.id),
        Product(name="Окислитель 1000мл", sku="OX-1L", unit="шт", price=Decimal("3500"), cost_price=Decimal("2000"), stock_qty=Decimal("25"), min_stock=Decimal("5"), branch_id=branch.id),
        Product(name="Гель-лак", sku="GEL-01", unit="шт", price=Decimal("2500"), cost_price=Decimal("1200"), stock_qty=Decimal("60"), min_stock=Decimal("15"), branch_id=branch.id),
        Product(name="Шампунь проф.", sku="SH-PRO", unit="шт", price=Decimal("8000"), cost_price=Decimal("4500"), stock_qty=Decimal("18"), min_stock=Decimal("5"), branch_id=branch.id),
        Product(name="Маска для волос", sku="MSK-01", unit="шт", price=Decimal("7000"), cost_price=Decimal("3800"), stock_qty=Decimal("12"), min_stock=Decimal("4"), branch_id=branch.id),
        Product(name="Салфетки пачка", sku="NAP-01", unit="уп", price=Decimal("800"), cost_price=Decimal("400"), stock_qty=Decimal("30"), min_stock=Decimal("8"), branch_id=branch.id),
    ]
    db.add_all(products)
    db.flush()
    db.add(ServiceConsumable(service_id=services[4].id, product_id=products[0].id, qty=Decimal("1")))
    db.add(ServiceConsumable(service_id=services[4].id, product_id=products[1].id, qty=Decimal("0.1")))
    db.add(ServiceConsumable(service_id=services[10].id, product_id=products[2].id, qty=Decimal("0.2")))

    clients: list[Client] = []
    used_phones: set[str] = set()
    for i in range(50):
        phone = f"+7701{1000000 + i}"
        while phone in used_phones:
            phone = f"+7701{random.randint(1000000, 9999999)}"
        used_phones.add(phone)
        tags = random.choice([None, "VIP", "постоянный", "новый", "акция", "VIP,постоянный"])
        c = Client(
            full_name=f"{random.choice(FIRST)} {random.choice(LAST)}",
            phone=phone,
            email=f"client{i+1}@mail.kz" if i % 3 == 0 else None,
            birth_date=date(1985 + (i % 20), (i % 12) + 1, (i % 27) + 1),
            tags=tags,
            notes="Предпочитает вечерние слоты" if i % 5 == 0 else None,
            allergies="Чувствительность к аммиаку" if i % 11 == 0 else None,
            branch_id=branch.id,
        )
        db.add(c)
        clients.append(c)
    db.flush()

    rng = random.Random(42)
    today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    statuses_cycle = [
        AppointmentStatus.COMPLETED,
        AppointmentStatus.CONFIRMED,
        AppointmentStatus.NEW,
        AppointmentStatus.ARRIVED,
        AppointmentStatus.CANCELLED,
        AppointmentStatus.NO_SHOW,
        AppointmentStatus.IN_PROGRESS,
    ]

    for day_offset in range(-3, 14):
        day = today + timedelta(days=day_offset)
        for _ in range(rng.randint(4, 9)):
            master = rng.choice(staff_list)
            client = rng.choice(clients)
            svc_links = staff_service_map.get(master.id, [])
            if not svc_links:
                continue
            service = db.get(Service, rng.choice(svc_links))
            if not service:
                continue
            hour = rng.randint(10, 18)
            minute = rng.choice([0, 30])
            starts = day.replace(hour=hour, minute=minute)
            ends = starts + timedelta(minutes=service.duration_minutes)
            # skip obvious overlaps loosely
            status = (
                AppointmentStatus.COMPLETED
                if day_offset < 0
                else rng.choice(statuses_cycle[:4] if day_offset == 0 else statuses_cycle[:3])
            )
            if day_offset < -1 and rng.random() < 0.1:
                status = AppointmentStatus.NO_SHOW
            if day_offset < 0 and rng.random() < 0.08:
                status = AppointmentStatus.CANCELLED
            appt = Appointment(
                branch_id=branch.id,
                client_id=client.id,
                master_id=master.id,
                room_id=rng.choice(rooms).id,
                starts_at=starts,
                ends_at=ends,
                status=status,
                total_amount=service.price,
                discount_amount=Decimal("0"),
                cancel_reason="Клиент отменил" if status == AppointmentStatus.CANCELLED else None,
            )
            db.add(appt)
            db.flush()
            db.add(
                AppointmentItem(
                    appointment_id=appt.id,
                    service_id=service.id,
                    price=service.price,
                    duration_minutes=service.duration_minutes,
                    quantity=1,
                )
            )
            if status == AppointmentStatus.COMPLETED:
                db.add(
                    Payment(
                        appointment_id=appt.id,
                        client_id=client.id,
                        amount=service.price,
                        method=rng.choice(list(PaymentMethod)),
                        status=PaymentStatus.PAID,
                        cashier_id=admin.id,
                    )
                )

    db.commit()
    print("Seed OK: Angel Beauty demo data loaded (KZT)")


def main() -> None:
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()


if __name__ == "__main__":
    main()
