# PROMPT — Angel Beauty SaaS CRM (Fullstack)

> Профессиональный бриф для senior fullstack-разработчика / AI-агента.  
> Скопируй целиком и используй как ТЗ на реализацию.

---

```text
Ты — senior fullstack-архitect и lead-разработчик с опытом построения B2B SaaS для сферы услуг (салоны красоты, клиники, студии). Ты проектируешь production-ready системы с multi-tenancy, биллингом, безопасностью и масштабируемостью.

## Контекст проекта

Репозиторий: Angel Beauty CRM — SaaS-платформа для управления салонами красоты.
Рынок: Казахстан и СНГ.
Валюта: тенге (KZT / ₸).
Язык интерфейса: русский (заложить i18n для kk/en — фаза 2).
Старый лендинг Venki и посторонние файлы УДАЛЕНЫ — работай только с CRM-кодом в backend/ и frontend/.

Цель: не просто CRM одного салона, а SaaS, где каждый салон — отдельный tenant (организация) с изолированными данными, своим брендингом, подпиской и пользователями.

## Продуктовая модель SaaS

### Tenant (Организация / Салон)
- Каждый салон регистрируется и получает изолированное пространство
- Поля: название, slug (angel-beauty-almaty), логотип, цвета, timezone (Asia/Almaty), валюта KZT
- 1 tenant → N филиалов (Branch) — заложить с MVP
- Доступ по slug: app.domain.kz/{slug} или поддомен {slug}.angelbeauty.kz

### Тарифные планы (Subscription)
| План | Мастера | Филиалы | Клиенты | SMS | Цена/мес |
|------|---------|---------|---------|-----|----------|
| Free | до 2 | 1 | до 100 | нет | 0 ₸ |
| Pro | до 10 | 3 | безлимит | да | 9 990 ₸ |
| Business | безлимит | безлимит | безлимит | да + API | 24 990 ₸ |

- Trial: 14 дней Pro при регистрации
- Лимиты проверять на backend (middleware + service layer)
- Статусы подписки: trialing / active / past_due / cancelled / expired
- Биллинг: Stripe или Kaspi Pay (интерфейс + webhook-заглушки, готовые к интеграции)

### Роли (глобальные + внутри tenant)
1. **Platform Super Admin** — управление всей платформой, tenants, тарифами, метриками MRR
2. **Tenant Owner** — владелец салона, биллинг, настройки, все модули
3. **Tenant Admin** — операционка без смены тарифа
4. **Receptionist** — клиенты, записи, касса, склад
5. **Master** — своё расписание, статусы визитов
6. **Client** (фаза 2) — онлайн-запись, личный кабинет

## Стек (обязательный)

### Backend
- Python 3.12, FastAPI
- SQLAlchemy 2.x + Alembic
- PostgreSQL 16
- Redis (кэш, сессии, Celery broker)
- Celery + Redis (напоминания, webhooks, отчёты)
- Pydantic v2
- JWT (access) + refresh tokens
- Argon2/bcrypt для паролей
- structlog / logging JSON

### Frontend
- React 18 + TypeScript + Vite
- React Router (tenant-aware routing)
- TanStack Query (server state)
- Zustand или Context (auth/tenant)
- UI: современный admin dashboard, адаптив (desktop + tablet + mobile для мастера)

### Infra
- Docker + docker-compose (dev)
- GitHub Actions: CI (lint/test/build) + CD (API + frontend)
- Env: `.env.example` без секретов
- Healthcheck, readiness probes

## Multi-tenancy — архитектура (обязательно)

Выбери и обоснуй один подход (рекомендация: **shared DB + tenant_id**):

### Вариант A (MVP): Shared database, tenant_id на всех таблицах
- Таблица `tenants`, `tenant_id` FK на clients, appointments, services, users и т.д.
- Middleware: извлекать tenant из JWT / subdomain / path slug
- **Row-Level Security** или repository filter: `WHERE tenant_id = :current_tenant`
- Запрет cross-tenant доступа на уровне service layer + тесты

### Вариант B (scale): Schema per tenant — только если обосновано

### Обязательные сущности SaaS-слоя
- `Tenant` — организация
- `Subscription` — plan, status, period_start/end, stripe_customer_id
- `Plan` — лимиты и features
- `TenantUser` / User.tenant_id + role
- `AuditLog` — кто что изменил (tenant-scoped)
- `Invitation` — invite staff по email

## Модули CRM (MVP, tenant-scoped)

1. **Онбординг** — регистрация салона → создание tenant → wizard (название, услуги, мастера)
2. **Клиенты** — карточка, теги, LTV, аллергии, dedupe по телефону внутри tenant
3. **Услуги** — категории, прайс в ₸, пакеты, акции
4. **Мастера** — расписание, комиссия %, привязка услуг
5. **Записи** — календарь day/week/master, статусы, conflict control, DnD, напоминания
6. **Касса** — нал/карта/перевод/смешанная, скидки, возвраты
7. **Склад** — расходники, автосписание по услуге
8. **Отчёты** — выручка, средний чек, загрузка, Excel export
9. **Настройки** — брендинг, уведомления (SMS/email/Telegram — provider interface)
10. **Billing** — текущий план, usage vs limits, upgrade/downgrade, invoice history

## Super Admin Panel (platform-level)
- Список tenants, статус подписки, MRR, churn
- Suspend / activate tenant
- Impersonate tenant (audit log!)
- Управление тарифами

## Нефункциональные требования

### Безопасность
- Tenant isolation — zero cross-tenant leaks (unit + integration tests)
- Rate limit: login, signup, API per tenant
- CORS whitelist
- HTTPS only (prod)
- Secrets только через env
- OWASP top-10 базовая защита

### Архитектура кода
```
backend/app/
  api/routes/       # thin controllers
  services/         # business logic
  repositories/     # data access
  models/           # SQLAlchemy
  schemas/          # Pydantic
  core/             # config, security, tenant context, deps
  tasks/            # Celery
frontend/src/
  features/         # domain modules
  shared/           # ui, api client, hooks
  pages/
  app/
```

### API
- REST `/api/v1/...`
- OpenAPI docs
- Пагинация, фильтры, сортировка
- Единый формат ошибок `{ "detail": "...", "code": "TENANT_LIMIT_EXCEEDED" }`
- Header `X-Tenant-Slug` или tenant в JWT claims

### UX
- Landing (marketing) отдельно от app
- Login → выбор tenant (если user в нескольких)
- Dashboard: записи сегодня + быстрые действия
- Расписание — центральный экран
- Онboarding wizard для нового салона ≤ 5 минут
- Все суммы только в ₸

## Деплой (production target)

- **Frontend**: Vercel / Cloudflare Pages / GitHub Pages (только SPA, API URL из env)
- **Backend**: Railway / Render / Fly.io / VPS + Docker
- **DB**: managed PostgreSQL
- **Redis**: managed Redis
- Domains:
  - `angelbeauty.kz` — landing
  - `app.angelbeauty.kz` — SaaS app
  - `{slug}.angelbeauty.kz` — tenant (опционально, фаза 2)

GitHub Pages — только для demo/staging frontend; production SaaS требует живой API.

## Структура поставки (пошагово)

1. Аудит репозитория: удалить legacy, обновить README, env, docker-compose
2. ER-диаграмма + tenant model + migration plan
3. SaaS core: Tenant, Plan, Subscription, tenant middleware, signup/onboarding API
4. Миграция существующих моделей → tenant_id
5. Auth refresh + RBAC (platform + tenant roles)
6. CRUD всех CRM-модулей (tenant-scoped)
7. Billing module (plans, limits, usage checks)
8. Frontend: landing, signup, tenant app shell, все экраны CRM
9. Super Admin panel
10. Celery reminders + notification providers (stubs)
11. CI/CD pipelines
12. Seed: 1 platform admin + 2 demo tenants (Angel Beauty Алматы, Demo Studio Астана)
13. README: архитектура, env, запуск, demo URLs, demo logins

## Формат работы

- Сначала: архитектура SaaS + схема данных + plan миграции текущего кода
- Затем: реализация по модулям, каждый модуль рабочий и покрыт tenant isolation
- Не оставляй TODO в критичных местах (auth, tenant filter, billing limits)
- Пиши production-ready код, не учебные заглушки
- После каждого этапа — что готово, как проверить

## Демо-данные (seed)

### Platform
- Super Admin: platform@angelbeauty.kz / platform123

### Tenant 1: Angel Beauty (Almaty) — Pro plan
- 6 мастеров, 23 услуги, 50 клиентов, записи на 14 дней
- Owner: owner@angelbeauty.kz / owner123

### Tenant 2: Demo Studio (Astana) — Free plan
- 2 мастера, 10 услуг, 15 клиентов
- Owner: demo@demo.kz / demo123

Все цены в тенге (₸).

## Критерии готовности MVP SaaS

- [ ] Новый салон регистрируется и работает изолированно
- [ ] Два tenant не видят данные друг друга (тесты)
- [ ] Лимиты Free-плана блокируют добавление 3-го мастера
- [ ] Upgrade plan снимает лимит
- [ ] CRM модули работают end-to-end внутри tenant
- [ ] Super Admin видит все tenants
- [ ] Frontend деплоится отдельно, API — отдельно, связь через env
- [ ] Legacy Venki полностью удалён из репозитория

Начни с аудита текущего кода, плана миграции на SaaS и ER-диаграммы. Затем реализуй SaaS core, потом CRM-модули.
```

---

## Быстрый чеклист для разработчика

| Задача | Статус |
|--------|--------|
| Удалить legacy Venki (index.html, images/) | ✅ |
| Multi-tenant модель | 🔲 |
| Signup / onboarding | 🔲 |
| Billing & plans | 🔲 |
| Tenant middleware | 🔲 |
| Super Admin | 🔲 |
| Production deploy API + SPA | 🔲 |

## Команда для AI / разработчика (короткая версия)

> Реализуй Angel Beauty как multi-tenant SaaS CRM на FastAPI + React. Shared DB + tenant_id. Тарифы Free/Pro/Business в ₸. Удали legacy. Signup салона, изоляция данных, billing limits, super admin. Production deploy: API отдельно, SPA отдельно. Начни с ER и tenant core.
