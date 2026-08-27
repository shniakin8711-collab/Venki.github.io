from fastapi import APIRouter

from app.api.routes import (
    appointments,
    auth,
    billing,
    clients,
    dashboard,
    inventory,
    payments,
    platform,
    reports,
    services,
    settings,
    signup,
    staff,
)

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(signup.router)
api_router.include_router(auth.router)
api_router.include_router(platform.router)
api_router.include_router(billing.router)
api_router.include_router(clients.router)
api_router.include_router(services.router)
api_router.include_router(staff.router)
api_router.include_router(appointments.router)
api_router.include_router(payments.router)
api_router.include_router(inventory.router)
api_router.include_router(reports.router)
api_router.include_router(settings.router)
api_router.include_router(dashboard.router)

# Legacy alias
legacy_router = APIRouter(prefix="/api")
legacy_router.include_router(signup.router)
legacy_router.include_router(auth.router)
legacy_router.include_router(platform.router)
legacy_router.include_router(billing.router)
legacy_router.include_router(clients.router)
legacy_router.include_router(services.router)
legacy_router.include_router(staff.router)
legacy_router.include_router(appointments.router)
legacy_router.include_router(payments.router)
legacy_router.include_router(inventory.router)
legacy_router.include_router(reports.router)
legacy_router.include_router(settings.router)
legacy_router.include_router(dashboard.router)
