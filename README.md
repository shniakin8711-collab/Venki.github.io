# Angel Beauty — SaaS CRM для салонов красоты

Multi-tenant CRM-платформа для салонов красоты (Казахстан). Валюта: **тенге (₸ / KZT)**.

> **Roadmap:** переход с single-tenant MVP на **SaaS** (несколько салонов, тарифы, изоляция данных).  
> Полное ТЗ для fullstack-разработки: **[PROMPT_SAAS.md](./PROMPT_SAAS.md)**

## Стек

- **Backend:** Python 3.12, FastAPI, SQLAlchemy 2, Alembic, PostgreSQL, JWT RBAC, APScheduler
- **Frontend:** React + TypeScript + Vite
- **Infra:** Docker Compose, GitHub Actions (Pages deploy)

## Быстрый старт (Docker)

```bash
docker compose up --build
```

- UI: http://localhost:5173
- API / docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

## GitHub Pages (demo UI)

- Repo: https://github.com/shniakin8711-collab/Venki.github.io
- Demo: https://shniakin8711-collab.github.io/Venki.github.io/

> Pages показывает только фронтенд. Для полной работы CRM нужен отдельный backend (Railway/Render/VPS).

## Демо-логины (MVP)

| Роль | Email | Пароль |
|------|-------|--------|
| Owner | owner@angelbeauty.kz | owner123 |
| Admin | admin@angelbeauty.kz | admin123 |
| Reception | reception@angelbeauty.kz | reception123 |
| Master | master1@angelbeauty.kz | master123 |

## SaaS (план)

- `Tenant` — каждый салон изолирован (`tenant_id`)
- Тарифы: Free / Pro / Business (₸)
- Signup + onboarding wizard
- Super Admin panel
- Billing (Stripe / Kaspi Pay)

## Env

- `DATABASE_URL` — PostgreSQL
- `SECRET_KEY` — JWT
- `CORS_ORIGINS` — frontend origin
- `VITE_API_URL` — URL API для SPA
