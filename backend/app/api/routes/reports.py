from datetime import date, timedelta
from io import BytesIO

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from openpyxl import Workbook
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_permission
from app.models import User
from app.schemas import DashboardOut, ReportSummary
from app.services import reports as report_svc

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/dashboard", response_model=DashboardOut)
def dashboard(db: Session = Depends(get_db), _: User = Depends(require_permission("reports"))):
    # receptionists may not have reports — allow appointments viewers via owner/admin path
    return report_svc.dashboard(db)


@router.get("/summary", response_model=ReportSummary)
def summary(
    period_from: date | None = None,
    period_to: date | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("reports")),
):
    today = date.today()
    period_to = period_to or today
    period_from = period_from or (period_to - timedelta(days=30))
    return report_svc.report_summary(db, period_from, period_to)


@router.get("/export.xlsx")
def export_xlsx(
    period_from: date | None = None,
    period_to: date | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("reports")),
):
    today = date.today()
    period_to = period_to or today
    period_from = period_from or (period_to - timedelta(days=30))
    data = report_svc.report_summary(db, period_from, period_to)
    wb = Workbook()
    ws = wb.active
    ws.title = "Сводка"
    ws.append(["Период", f"{data.period_from} — {data.period_to}"])
    ws.append(["Выручка, ₸", float(data.revenue)])
    ws.append(["Записей", data.appointments_total])
    ws.append(["Завершено", data.completed])
    ws.append(["Отменено", data.cancelled])
    ws.append(["No-show", data.no_show])
    ws.append(["Средний чек, ₸", float(data.avg_check)])
    ws2 = wb.create_sheet("По мастерам")
    ws2.append(["Мастер", "Сумма ₸", "Кол-во"])
    for row in data.by_master:
        ws2.append([row.name, float(row.amount), row.count])
    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=angel_beauty_report.xlsx"},
    )
