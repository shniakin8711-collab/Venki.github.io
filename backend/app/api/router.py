from fastapi import APIRouter

from app.api.routes import (
    appointments,
    auth,
    clients,
    dashboard,
    inventory,
    payments,
    reports,
    services,
    settings,
    staff,
)

api_router = APIRouter(prefix="/api")
api_router.include_router(auth.router)
api_router.include_router(clients.router)
api_router.include_router(services.router)
api_router.include_router(staff.router)
api_router.include_router(appointments.router)
api_router.include_router(payments.router)
api_router.include_router(inventory.router)
api_router.include_router(reports.router)
api_router.include_router(settings.router)
api_router.include_router(dashboard.router)
