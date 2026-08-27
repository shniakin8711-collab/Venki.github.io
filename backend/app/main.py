from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router, legacy_router
from app.core.config import get_settings
from app.services.reminders import start_scheduler

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="SaaS CRM для салонов красоты Angel Beauty (валюта: ₸)",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)
app.include_router(legacy_router)


@app.on_event("startup")
def on_startup() -> None:
    start_scheduler()


@app.get("/health")
def health():
    return {"status": "ok", "salon": settings.salon_name, "currency": settings.currency}
