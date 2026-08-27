from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_permission
from app.core.rbac import AppointmentStatus, PaymentStatus
from app.core.tenant import TenantContext, get_current_tenant
from app.models import Appointment, Client, Payment, User
from app.schemas import ClientCreate, ClientOut, ClientUpdate, Paginated
from app.services.billing import check_limit

router = APIRouter(prefix="/clients", tags=["clients"])


def _enrich(db: Session, client: Client) -> ClientOut:
    ltv = (
        db.query(func.coalesce(func.sum(Payment.amount), 0))
        .filter(Payment.client_id == client.id, Payment.status == PaymentStatus.PAID)
        .scalar()
    )
    visits = (
        db.query(func.count(Appointment.id))
        .filter(Appointment.client_id == client.id, Appointment.status == AppointmentStatus.COMPLETED)
        .scalar()
        or 0
    )
    data = ClientOut.model_validate(client)
    data.ltv = Decimal(str(ltv))
    data.visit_count = visits
    return data


@router.get("", response_model=Paginated)
def list_clients(
    q: str | None = None,
    tag: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("clients")),
):
    query = db.query(Client).filter(Client.tenant_id == ctx.tenant.id)
    if q:
        like = f"%{q}%"
        query = query.filter((Client.full_name.ilike(like)) | (Client.phone.ilike(like)))
    if tag:
        query = query.filter(Client.tags.ilike(f"%{tag}%"))
    total = query.count()
    rows = query.order_by(Client.full_name).offset((page - 1) * page_size).limit(page_size).all()
    return Paginated(items=[_enrich(db, c) for c in rows], total=total, page=page, page_size=page_size)


@router.post("", response_model=ClientOut)
def create_client(
    data: ClientCreate,
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("clients")),
):
    check_limit(db, ctx.tenant.id, "clients")
    if (
        db.query(Client)
        .filter(Client.tenant_id == ctx.tenant.id, Client.phone == data.phone)
        .first()
    ):
        raise HTTPException(status_code=400, detail="Клиент с таким телефоном уже есть")
    payload = data.model_dump()
    payload["tenant_id"] = ctx.tenant.id
    client = Client(**payload)
    db.add(client)
    db.commit()
    db.refresh(client)
    return _enrich(db, client)


@router.get("/{client_id}", response_model=ClientOut)
def get_client(
    client_id: int,
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("clients")),
):
    client = db.query(Client).filter(Client.id == client_id, Client.tenant_id == ctx.tenant.id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Клиент не найден")
    return _enrich(db, client)


@router.patch("/{client_id}", response_model=ClientOut)
def update_client(
    client_id: int,
    data: ClientUpdate,
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("clients")),
):
    client = db.query(Client).filter(Client.id == client_id, Client.tenant_id == ctx.tenant.id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Клиент не найден")
    payload = data.model_dump(exclude_unset=True)
    if "phone" in payload:
        exists = (
            db.query(Client)
            .filter(Client.tenant_id == ctx.tenant.id, Client.phone == payload["phone"], Client.id != client_id)
            .first()
        )
        if exists:
            raise HTTPException(status_code=400, detail="Клиент с таким телефоном уже есть")
    for k, v in payload.items():
        setattr(client, k, v)
    db.commit()
    db.refresh(client)
    return _enrich(db, client)
