from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_permission
from app.core.rbac import StockMovementType
from app.core.tenant import TenantContext, get_current_tenant
from app.models import Product, StockMovement, User
from app.schemas import ProductCreate, ProductOut, StockMovementCreate

router = APIRouter(prefix="/inventory", tags=["inventory"])


def _product_out(p: Product) -> ProductOut:
    return ProductOut(
        id=p.id,
        name=p.name,
        sku=p.sku,
        unit=p.unit,
        price=p.price,
        cost_price=p.cost_price,
        stock_qty=p.stock_qty,
        min_stock=p.min_stock,
        is_active=p.is_active,
        low_stock=p.stock_qty <= p.min_stock,
    )


@router.get("/products", response_model=list[ProductOut])
def list_products(
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("inventory")),
):
    products = db.query(Product).filter(Product.tenant_id == ctx.tenant.id).order_by(Product.name).all()
    return [_product_out(p) for p in products]


@router.post("/products", response_model=ProductOut)
def create_product(
    data: ProductCreate,
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    _: User = Depends(require_permission("inventory")),
):
    product = Product(tenant_id=ctx.tenant.id, **data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return _product_out(product)


@router.post("/movements")
def create_movement(
    data: StockMovementCreate,
    db: Session = Depends(get_db),
    ctx: TenantContext = Depends(get_current_tenant),
    user: User = Depends(require_permission("inventory")),
):
    product = (
        db.query(Product)
        .filter(Product.id == data.product_id, Product.tenant_id == ctx.tenant.id)
        .first()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")
    qty = abs(data.qty)
    if data.movement_type == StockMovementType.IN:
        product.stock_qty = (product.stock_qty or Decimal("0")) + qty
    elif data.movement_type in (StockMovementType.OUT, StockMovementType.AUTO):
        product.stock_qty = (product.stock_qty or Decimal("0")) - qty
    else:
        product.stock_qty = qty
    mv = StockMovement(
        tenant_id=ctx.tenant.id,
        product_id=product.id,
        movement_type=data.movement_type,
        qty=qty,
        note=data.note,
        user_id=user.id,
    )
    db.add(mv)
    db.commit()
    return {"ok": True, "stock_qty": product.stock_qty}
