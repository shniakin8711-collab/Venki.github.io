# Angel Beauty SaaS — ER Diagram

```mermaid
erDiagram
    Tenant ||--o{ Subscription : has
    Plan ||--o{ Subscription : defines
    Tenant ||--o{ Branch : has
    Tenant ||--o{ User : employs
    Tenant ||--o{ Client : owns
    Tenant ||--o{ ServiceCategory : owns
    Tenant ||--o{ Product : owns
    Tenant ||--o{ Invitation : sends
    Tenant ||--o{ AuditLog : logs
    Tenant ||--|| SalonSettings : configures

    Branch ||--o{ Room : contains
    Branch ||--o{ Appointment : hosts
    User ||--o| StaffProfile : may_have
    StaffProfile ||--o{ Appointment : performs
    Client ||--o{ Appointment : books
    Client ||--o{ Payment : pays
    ServiceCategory ||--o{ Service : groups
    Service ||--o{ AppointmentItem : line_item
    Appointment ||--o{ AppointmentItem : contains
    Appointment ||--o{ Payment : settled_by
    Product ||--o{ StockMovement : tracks

    Tenant {
        int id PK
        string name
        string slug UK
        string logo_url
        string primary_color
        string timezone
        string currency
        bool is_active
        bool is_suspended
    }

    Plan {
        int id PK
        string code UK
        string name
        decimal price_monthly
        int max_masters
        int max_branches
        int max_clients
        bool sms_enabled
        bool api_enabled
    }

    Subscription {
        int id PK
        int tenant_id FK
        int plan_id FK
        string status
        datetime trial_ends_at
        datetime period_end
    }

    User {
        int id PK
        int tenant_id FK
        string email
        string role
    }
```

## Migration plan (single-tenant → SaaS)

1. Add platform tables: `plans`, `tenants`, `subscriptions`, `invitations`, `audit_logs`, `refresh_tokens`
2. Add `tenant_id` FK to: `branches`, `users`, `clients`, `service_categories`, `services`, `products`, `appointments`, `payments`, `salon_settings`, `promo_codes`
3. Change uniqueness: `(tenant_id, email)` on users, `(tenant_id, phone)` on clients, `(tenant_id, slug)` already on tenants
4. Seed default plans (free/pro/business)
5. Migrate existing data → default tenant `angel-beauty-almaty` (dev seed only)
6. Enforce tenant filter in all repositories/services
7. Add billing limit checks before create master/branch/client

## Tenant resolution order

1. JWT claim `tenant_id`
2. Header `X-Tenant-Slug`
3. URL path `/t/{slug}/...` (frontend)

Platform Super Admin may impersonate via `X-Tenant-Slug` (logged in `audit_logs`).
