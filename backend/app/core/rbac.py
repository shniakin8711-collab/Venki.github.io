from enum import StrEnum


class UserRole(StrEnum):
    PLATFORM_SUPER_ADMIN = "platform_super_admin"
    OWNER = "owner"
    ADMIN = "admin"
    RECEPTIONIST = "receptionist"
    MASTER = "master"
    CLIENT = "client"


class SubscriptionStatus(StrEnum):
    TRIALING = "trialing"
    ACTIVE = "active"
    PAST_DUE = "past_due"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


class PlanCode(StrEnum):
    FREE = "free"
    PRO = "pro"
    BUSINESS = "business"


class AppointmentStatus(StrEnum):
    NEW = "new"
    CONFIRMED = "confirmed"
    ARRIVED = "arrived"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"


class PaymentMethod(StrEnum):
    CASH = "cash"
    CARD = "card"
    TRANSFER = "transfer"
    MIXED = "mixed"


class PaymentStatus(StrEnum):
    PENDING = "pending"
    PARTIAL = "partial"
    PAID = "paid"
    REFUNDED = "refunded"


class StockMovementType(StrEnum):
    IN = "in"
    OUT = "out"
    ADJUST = "adjust"
    AUTO = "auto"


ROLE_PERMISSIONS: dict[UserRole, set[str]] = {
    UserRole.PLATFORM_SUPER_ADMIN: {
        "platform",
        "tenants",
        "billing",
        "clients",
        "services",
        "staff",
        "appointments",
        "payments",
        "inventory",
        "reports",
        "settings",
        "users",
    },
    UserRole.OWNER: {
        "billing",
        "clients",
        "services",
        "staff",
        "appointments",
        "payments",
        "inventory",
        "reports",
        "settings",
        "users",
    },
    UserRole.ADMIN: {
        "clients",
        "services",
        "staff",
        "appointments",
        "payments",
        "inventory",
        "reports",
        "settings",
    },
    UserRole.RECEPTIONIST: {
        "clients",
        "services",
        "staff",
        "appointments",
        "payments",
        "inventory",
        "reports",
    },
    UserRole.MASTER: {
        "clients",
        "services",
        "staff",
        "appointments",
    },
    UserRole.CLIENT: {
        "appointments",
    },
}

TENANT_SCOPED_ROLES = {
    UserRole.OWNER,
    UserRole.ADMIN,
    UserRole.RECEPTIONIST,
    UserRole.MASTER,
    UserRole.CLIENT,
}
