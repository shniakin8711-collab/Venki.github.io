from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_permission
from app.models import User
from app.schemas import DashboardOut
from app.services import reports as report_svc

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard", response_model=DashboardOut)
def dashboard_home(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("appointments")),
):
    return report_svc.dashboard(db)
