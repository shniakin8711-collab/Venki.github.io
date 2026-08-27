from datetime import date, timedelta

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from io import BytesIO
from openpyxl import Workbook
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_permission
from app.core.tenant import TenantContext, get_current_tenant
from app.models import User
from app.schemas import DashboardOut, ReportSummary
from app.services import reports as report_svc

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard", response_model=DashboardOut)
def dashboard_home(
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("appointments")),
):
    return report_svc.dashboard(db, ctx.tenant.id)
