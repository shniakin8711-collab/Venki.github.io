# Angel Beauty CRM

Веб-CRM для салона красоты **Angel Beauty** (Алматы). Валюта: **тенге (₸ / KZT)**.

## Стек

- **Backend:** Python 3.12, FastAPI, SQLAlchemy 2, Alembic, PostgreSQL, JWT RBAC, APScheduler
- **Frontend:** React + TypeScript + Vite
- **Infra:** Docker Compose

**Почему React SPA:** расписание — центральный сценарий с drag-and-drop переносом записей; SPA даёт удобный календарь без тяжёлых full-page reload.

## Быстрый старт (Docker)

```bash
docker compose up --build
```

- UI: http://localhost:5173  
- API / docs: http://localhost:8000/docs  
- Health: http://localhost:8000/health  

При старте API: `alembic upgrade head` → seed демо-данных.

## Демо-логины

| Роль | Email | Пароль |
|------|-------|--------|
| Owner | owner@angelbeauty.kz | owner123 |
| Admin | admin@angelbeauty.kz | admin123 |
| Reception | reception@angelbeauty.kz | reception123 |
| Master | master1@angelbeauty.kz | master123 |

## Локальный запуск без Docker (кратко)

1. Поднимите PostgreSQL и задайте `DATABASE_URL` в `backend/.env` (см. `.env.example`).
2. Backend:

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
python -m app.seed
uvicorn app.main:app --reload --port 8000
```

3. Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Модули MVP

- Клиенты (поиск, теги, LTV, запрет дублей телефона)
- Услуги / категории / пакеты
- Мастера, расписание, комиссии
- Записи + конфликт-контроль + статусы + DnD перенос
- Касса (нал/карта/перевод/смешанная, возвраты)
- Склад + автосписание расходников
- Отчёты (выручка, средний чек, Excel)
- Настройки салона, напоминания (заглушка провайдера)

## Архитектура API

`routers → services → models` · RBAC: owner / admin / receptionist / master

## Сущности (ER)

`Branch` → `User`, `Room`, `Appointment`  
`User` → `StaffProfile` → `StaffSchedule`, `StaffService`  
`Client` → `Appointment` → `AppointmentItem` → `Service` → `ServiceCategory`  
`Appointment` → `Payment`  
`Product` → `StockMovement`, `ServiceConsumable`

## Env

- `DATABASE_URL` — PostgreSQL
- `SECRET_KEY` — JWT
- `CORS_ORIGINS` — фронтенд origin
- `VITE_API_URL` — URL API для фронта
