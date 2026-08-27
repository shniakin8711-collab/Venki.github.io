from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_permission
from app.models import Service, ServiceCategory, User
from app.schemas import CategoryCreate, CategoryOut, ServiceCreate, ServiceOut, ServiceUpdate

router = APIRouter(prefix="/services", tags=["services"])


@router.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db), _: User = Depends(require_permission("services"))):
    return db.query(ServiceCategory).order_by(ServiceCategory.sort_order, ServiceCategory.name).all()


@router.post("/categories", response_model=CategoryOut)
def create_category(
    data: CategoryCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("services")),
):
    cat = ServiceCategory(**data.model_dump())
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


@router.get("", response_model=list[ServiceOut])
def list_services(
    active_only: bool = True,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("services")),
):
    q = db.query(Service)
    if active_only:
        q = q.filter(Service.is_active.is_(True))
    return q.order_by(Service.name).all()


@router.post("", response_model=ServiceOut)
def create_service(
    data: ServiceCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("services")),
):
    if not db.get(ServiceCategory, data.category_id):
        raise HTTPException(status_code=400, detail="Категория не найдена")
    service = Service(**data.model_dump())
    db.add(service)
    db.commit()
    db.refresh(service)
    return service


@router.patch("/{service_id}", response_model=ServiceOut)
def update_service(
    service_id: int,
    data: ServiceUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission("services")),
):
    service = db.get(Service, service_id)
    if not service:
        raise HTTPException(status_code=404, detail="Услуга не найдена")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(service, k, v)
    db.commit()
    db.refresh(service)
    return service
