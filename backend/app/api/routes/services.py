from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_permission
from app.core.tenant import TenantContext, get_current_tenant
from app.models import Service, ServiceCategory, User
from app.schemas import CategoryCreate, CategoryOut, ServiceCreate, ServiceOut, ServiceUpdate

router = APIRouter(prefix="/services", tags=["services"])


@router.get("/categories", response_model=list[CategoryOut])
def list_categories(
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("services")),
):
    return (
        db.query(ServiceCategory)
        .filter(ServiceCategory.tenant_id == ctx.tenant.id)
        .order_by(ServiceCategory.sort_order, ServiceCategory.name)
        .all()
    )


@router.post("/categories", response_model=CategoryOut)
def create_category(
    data: CategoryCreate,
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("services")),
):
    cat = ServiceCategory(tenant_id=ctx.tenant.id, **data.model_dump())
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


@router.get("", response_model=list[ServiceOut])
def list_services(
    active_only: bool = True,
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("services")),
):
    q = db.query(Service).filter(Service.tenant_id == ctx.tenant.id)
    if active_only:
        q = q.filter(Service.is_active.is_(True))
    return q.order_by(Service.name).all()


@router.post("", response_model=ServiceOut)
def create_service(
    data: ServiceCreate,
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("services")),
):
    cat = (
        db.query(ServiceCategory)
        .filter(ServiceCategory.id == data.category_id, ServiceCategory.tenant_id == ctx.tenant.id)
        .first()
    )
    if not cat:
        raise HTTPException(status_code=400, detail="Категория не найдена")
    service = Service(tenant_id=ctx.tenant.id, **data.model_dump())
    db.add(service)
    db.commit()
    db.refresh(service)
    return service


@router.patch("/{service_id}", response_model=ServiceOut)
def update_service(
    service_id: int,
    data: ServiceUpdate,
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("services")),
):
    service = (
        db.query(Service)
        .filter(Service.id == service_id, Service.tenant_id == ctx.tenant.id)
        .first()
    )
    if not service:
        raise HTTPException(status_code=404, detail="Услуга не найдена")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(service, k, v)
    db.commit()
    db.refresh(service)
    return service
