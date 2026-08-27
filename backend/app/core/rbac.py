from enum import StrEnum


class UserRole(StrEnum):
    OWNER = "owner"
    ADMIN = "admin"
    RECEPTIONIST = "receptionist"
    MASTER = "master"
    CLIENT = "client"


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


# Role → allowed route prefixes / actions helpers
ROLE_PERMISSIONS: dict[UserRole, set[str]] = {
    UserRole.OWNER: {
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
