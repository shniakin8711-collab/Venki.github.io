# Angel Beauty — SaaS CRM

Multi-tenant CRM для салонов красоты (Kazakhstan). Валюта: **₸ (KZT)**.

## Архитектура

- **Multi-tenancy:** shared DB + `tenant_id` на всех CRM-таблицах
- **SaaS:** Tenant, Plan, Subscription, Billing limits, Platform Admin
- **ER:** см. [docs/ARCHITECTURE_SAAS.md](./docs/ARCHITECTURE_SAAS.md)

## Запуск

```bash
docker compose down -v   # сброс БД при обновлении схемы
docker compose up --build
```

- UI: http://localhost:5173
- API: http://localhost:8000/docs

## Демо-аккаунты

| Роль | Email | Пароль | Slug |
|------|-------|--------|------|
| Platform Admin | platform@angelbeauty.kz | platform123 | — |
| Owner (Pro) | owner@angelbeauty.kz | owner123 | angel-beauty-almaty |
| Owner (Free) | demo@demo.kz | demo123 | demo-studio-astana |

## API

- Base: `/api/v1`
- Tenant header: `X-Tenant-Slug` (auto из JWT для обычных пользователей)
- Signup: `POST /api/v1/signup`
- Billing: `GET /api/v1/billing/usage`, `POST /api/v1/billing/upgrade`

## Тарифы

| Plan | Мастера | Филиалы | Клиенты | ₸/мес |
|------|---------|---------|---------|-------|
| Free | 2 | 1 | 100 | 0 |
| Pro | 10 | 3 | ∞ | 9 990 |
| Business | ∞ | ∞ | ∞ | 24 990 |

## Тесты

```bash
cd backend && pytest tests/ -q
```

## Frontend routes

- `/signup` — регистрация салона
- `/login` — вход
- `/t/{slug}/` — CRM tenant app
- `/platform` — super admin
