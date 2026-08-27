from datetime import date, datetime, time
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.core.rbac import (
    AppointmentStatus,
    PaymentMethod,
    PaymentStatus,
    PlanCode,
    StockMovementType,
    SubscriptionStatus,
    UserRole,
)


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# Auth
class TokenOut(BaseModel):
    access_token: str
    refresh_token: str | None = None
    token_type: str = "bearer"
    tenant_id: int | None = None
    tenant_slug: str | None = None
    role: UserRole | None = None


class RefreshRequest(BaseModel):
    refresh_token: str


class UserOut(ORMModel):
    id: int
    email: EmailStr
    phone: Optional[str] = None
    full_name: str
    role: UserRole
    is_active: bool
    tenant_id: Optional[int] = None
    tenant_slug: Optional[str] = None
    branch_id: Optional[int] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    tenant_slug: Optional[str] = None


class SignupRequest(BaseModel):
    salon_name: str = Field(min_length=2, max_length=160)
    slug: str = Field(min_length=3, max_length=80)
    owner_email: EmailStr
    owner_password: str = Field(min_length=6)
    owner_name: str = Field(min_length=2, max_length=160)
    city: Optional[str] = None


class SignupResponse(BaseModel):
    tenant_id: int
    tenant_slug: str
    salon_name: str
    access_token: str
    refresh_token: str


class PlanOut(ORMModel):
    id: int
    code: PlanCode
    name: str
    price_monthly: Decimal
    max_masters: Optional[int] = None
    max_branches: Optional[int] = None
    max_clients: Optional[int] = None
    sms_enabled: bool
    api_enabled: bool


class SubscriptionOut(ORMModel):
    id: int
    status: SubscriptionStatus
    trial_ends_at: Optional[datetime] = None
    plan: PlanOut


class BillingUsageOut(BaseModel):
    masters: int
    branches: int
    clients: int
    plan: PlanOut


class UpgradePlanRequest(BaseModel):
    plan_code: PlanCode


class TenantOut(ORMModel):
    id: int
    name: str
    slug: str
    is_active: bool
    is_suspended: bool
    primary_color: str
    currency_symbol: str


class PlatformTenantOut(TenantOut):
    plan_name: str | None = None
    subscription_status: SubscriptionStatus | None = None
    mrr: Decimal = Decimal("0")
    users_count: int = 0


class PlatformStatsOut(BaseModel):
    tenants_total: int
    tenants_active: int
    mrr: Decimal
    currency_symbol: str = "₸"


# Clients
class ClientCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    phone: str = Field(min_length=7, max_length=32)
    email: Optional[EmailStr] = None
    birth_date: Optional[date] = None
    tags: Optional[str] = None
    notes: Optional[str] = None
    allergies: Optional[str] = None
    branch_id: Optional[int] = None


class ClientUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    birth_date: Optional[date] = None
    tags: Optional[str] = None
    notes: Optional[str] = None
    allergies: Optional[str] = None
    is_active: Optional[bool] = None


class ClientOut(ORMModel):
    id: int
    full_name: str
    phone: str
    email: Optional[str] = None
    birth_date: Optional[date] = None
    tags: Optional[str] = None
    notes: Optional[str] = None
    allergies: Optional[str] = None
    is_active: bool
    branch_id: Optional[int] = None
    ltv: Decimal = Decimal("0")
    visit_count: int = 0


# Services
class CategoryCreate(BaseModel):
    name: str
    sort_order: int = 0


class CategoryOut(ORMModel):
    id: int
    name: str
    sort_order: int
    is_active: bool


class ServiceCreate(BaseModel):
    category_id: int
    name: str
    duration_minutes: int = 60
    price: Decimal
    cost_price: Decimal = Decimal("0")
    description: Optional[str] = None
    is_package: bool = False


class ServiceUpdate(BaseModel):
    category_id: Optional[int] = None
    name: Optional[str] = None
    duration_minutes: Optional[int] = None
    price: Optional[Decimal] = None
    cost_price: Optional[Decimal] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None
    is_package: Optional[bool] = None


class ServiceOut(ORMModel):
    id: int
    category_id: int
    name: str
    duration_minutes: int
    price: Decimal
    cost_price: Decimal
    description: Optional[str] = None
    is_active: bool
    is_package: bool


# Staff
class StaffScheduleIn(BaseModel):
    weekday: int
    start_time: time
    end_time: time
    is_day_off: bool = False


class StaffCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    phone: Optional[str] = None
    specialization: Optional[str] = None
    commission_percent: Decimal = Decimal("40")
    color: str = "#C45C76"
    service_ids: list[int] = []
    schedules: list[StaffScheduleIn] = []
    branch_id: Optional[int] = None


class StaffOut(ORMModel):
    id: int
    user_id: int
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    specialization: Optional[str] = None
    commission_percent: Decimal
    color: str
    is_bookable: bool
    service_ids: list[int] = []


# Appointments
class AppointmentItemIn(BaseModel):
    service_id: int
    quantity: int = 1


class AppointmentCreate(BaseModel):
    client_id: int
    master_id: int
    starts_at: datetime
    service_ids: list[int]
    room_id: Optional[int] = None
    notes: Optional[str] = None
    discount_amount: Decimal = Decimal("0")
    branch_id: Optional[int] = 1


class AppointmentUpdate(BaseModel):
    client_id: Optional[int] = None
    master_id: Optional[int] = None
    starts_at: Optional[datetime] = None
    service_ids: Optional[list[int]] = None
    room_id: Optional[int] = None
    notes: Optional[str] = None
    status: Optional[AppointmentStatus] = None
    cancel_reason: Optional[str] = None
    discount_amount: Optional[Decimal] = None


class AppointmentItemOut(ORMModel):
    id: int
    service_id: int
    price: Decimal
    duration_minutes: int
    quantity: int
    service_name: Optional[str] = None


class AppointmentOut(ORMModel):
    id: int
    branch_id: int
    client_id: int
    master_id: int
    room_id: Optional[int] = None
    starts_at: datetime
    ends_at: datetime
    status: AppointmentStatus
    notes: Optional[str] = None
    cancel_reason: Optional[str] = None
    total_amount: Decimal
    discount_amount: Decimal
    client_name: Optional[str] = None
    master_name: Optional[str] = None
    items: list[AppointmentItemOut] = []


# Payments
class PaymentCreate(BaseModel):
    appointment_id: Optional[int] = None
    client_id: int
    amount: Decimal
    method: PaymentMethod
    note: Optional[str] = None


class PaymentOut(ORMModel):
    id: int
    appointment_id: Optional[int] = None
    client_id: int
    amount: Decimal
    method: PaymentMethod
    status: PaymentStatus
    note: Optional[str] = None
    created_at: datetime


# Inventory
class ProductCreate(BaseModel):
    name: str
    sku: Optional[str] = None
    unit: str = "шт"
    price: Decimal = Decimal("0")
    cost_price: Decimal = Decimal("0")
    stock_qty: Decimal = Decimal("0")
    min_stock: Decimal = Decimal("0")
    branch_id: Optional[int] = 1


class ProductOut(ORMModel):
    id: int
    name: str
    sku: Optional[str] = None
    unit: str
    price: Decimal
    cost_price: Decimal
    stock_qty: Decimal
    min_stock: Decimal
    is_active: bool
    low_stock: bool = False


class StockMovementCreate(BaseModel):
    product_id: int
    movement_type: StockMovementType
    qty: Decimal
    note: Optional[str] = None


# Reports / Dashboard
class DashboardOut(BaseModel):
    today_appointments: int
    today_revenue: Decimal
    week_revenue: Decimal
    month_revenue: Decimal
    active_clients: int
    occupancy_percent: float
    currency: str = "KZT"
    currency_symbol: str = "₸"


class RevenueByItem(BaseModel):
    name: str
    amount: Decimal
    count: int


class ReportSummary(BaseModel):
    period_from: date
    period_to: date
    revenue: Decimal
    appointments_total: int
    completed: int
    cancelled: int
    no_show: int
    avg_check: Decimal
    repeat_clients: int
    by_master: list[RevenueByItem]
    by_service: list[RevenueByItem]
    by_category: list[RevenueByItem]
    currency_symbol: str = "₸"


class SettingsOut(ORMModel):
    salon_name: str
    logo_url: Optional[str] = None
    primary_color: str
    currency: str
    currency_symbol: str
    timezone: str
    reminder_hours_before: int
    sms_enabled: bool
    email_enabled: bool
    telegram_enabled: bool
    notification_template: str


class SettingsUpdate(BaseModel):
    salon_name: Optional[str] = None
    logo_url: Optional[str] = None
    primary_color: Optional[str] = None
    currency: Optional[str] = None
    currency_symbol: Optional[str] = None
    timezone: Optional[str] = None
    reminder_hours_before: Optional[int] = None
    sms_enabled: Optional[bool] = None
    email_enabled: Optional[bool] = None
    telegram_enabled: Optional[bool] = None
    notification_template: Optional[str] = None


class Paginated(BaseModel):
    items: list
    total: int
    page: int
    page_size: int
