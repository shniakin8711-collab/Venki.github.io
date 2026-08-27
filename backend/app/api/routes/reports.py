from datetime import date, timedelta
from io import BytesIO

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from openpyxl import Workbook
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_permission
from app.core.tenant import TenantContext, get_current_tenant
from app.models import User
from app.schemas import ReportSummary
from app.services import reports as report_svc

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/dashboard", response_model=ReportSummary)
def dashboard_alias():
    from fastapi import HTTPException

    raise HTTPException(status_code=301, detail="Use /dashboard")


@router.get("/summary", response_model=ReportSummary)
def summary(
    period_from: date | None = None,
    period_to: date | None = None,
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("reports")),
):
    today = date.today()
    period_to = period_to or today
    period_from = period_from or (period_to - timedelta(days=30))
    return report_svc.report_summary(db, ctx.tenant.id, period_from, period_to)


@router.get("/export.xlsx")
def export_xlsx(
    period_from: date | None = None,
    period_to: date | None = None,
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("reports")),
):
    today = date.today()
    period_to = period_to or today
    period_from = period_from or (period_to - timedelta(days=30))
    data = report_svc.report_summary(db, ctx.tenant.id, period_from, period_to)
    wb = Workbook()
    ws = wb.active
    ws.title = "Сводка"
    ws.append(["Период", f"{data.period_from} — {data.period_to}"])
    ws.append(["Выручка, ₸", float(data.revenue)])
    ws.append(["Записей", data.appointments_total])
    ws.append(["Завершено", data.completed])
    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=angel_beauty_report.xlsx"},
    )
