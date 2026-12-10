from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.core.errors import NotFoundError
from app.models import (
    CPU, Case, Cooler, GPU, Headphone, Keyboard, Laptop, Monitor, Motherboard,
    Mouse, PCComponent, PSU, Product, ProductCategory, RAMKit, Smartphone,
    Speaker, StorageDevice, TV,
)


SPEC_TABLE_BY_COMPONENT_TYPE = {
    "cpu": CPU,
    "gpu": GPU,
    "motherboard": Motherboard,
    "ram": RAMKit,
    "storage": StorageDevice,
    "psu": PSU,
    "case": Case,
    "cooler": Cooler,
}

SPEC_TABLE_BY_CATEGORY_SLUG = {
    "smartphone": Smartphone,
    "monitor": Monitor,
    "headphone": Headphone,
    "speaker": Speaker,
    "tv": TV,
    "laptop": Laptop,
    "keyboard": Keyboard,
    "mouse": Mouse,
}


def list_categories(db: Session) -> list[ProductCategory]:
    return list(
        db.scalars(select(ProductCategory).order_by(ProductCategory.display_name))
    )


def list_products(
    db: Session,
    *,
    category_slug: str | None,
    brand: str | None,
    search: str | None = None,
    price_min: Decimal | None,
    price_max: Decimal | None,
    limit: int,
    offset: int,
) -> tuple[list[Product], int]:
    stmt = select(Product).options(joinedload(Product.category))
    count_stmt = select(func.count(Product.id))

    if category_slug:
        stmt = stmt.join(ProductCategory, Product.category_id == ProductCategory.id).where(
            ProductCategory.slug == category_slug
        )
        count_stmt = count_stmt.join(
            ProductCategory, Product.category_id == ProductCategory.id
        ).where(ProductCategory.slug == category_slug)

    if brand:
        stmt = stmt.where(Product.brand == brand)
        count_stmt = count_stmt.where(Product.brand == brand)

    if search:
        escaped = search.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        pattern = f"%{escaped}%"
        cond = Product.brand.ilike(pattern, escape="\\") | Product.model.ilike(pattern, escape="\\")
        stmt = stmt.where(cond)
        count_stmt = count_stmt.where(cond)

    if price_min is not None:
        stmt = stmt.where(Product.price_inr >= price_min)
        count_stmt = count_stmt.where(Product.price_inr >= price_min)

    if price_max is not None:
        stmt = stmt.where(Product.price_inr <= price_max)
        count_stmt = count_stmt.where(Product.price_inr <= price_max)

    total = int(db.scalar(count_stmt) or 0)
    stmt = stmt.order_by(Product.brand, Product.model).limit(limit).offset(offset)
    rows = list(db.scalars(stmt).unique())
    return rows, total


def get_product(db: Session, product_id: int) -> Product:
    product = db.scalar(
        select(Product)
        .options(joinedload(Product.category))
        .where(Product.id == product_id)
    )
    if not product:
        raise NotFoundError(f"Product {product_id} not found")
    return product


def load_spec(db: Session, product: Product) -> dict:
    slug = product.category.slug

    if slug == "pc":
        comp = db.scalar(select(PCComponent).where(PCComponent.product_id == product.id))
        if not comp:
            return {}
        return _load_pc_component_spec(db, comp)

    table = SPEC_TABLE_BY_CATEGORY_SLUG.get(slug)
    if not table:
        return {}
    spec = db.scalar(select(table).where(table.product_id == product.id))
    if not spec:
        return {}
    return _row_to_dict(spec)


def list_pc_components(
    db: Session,
    *,
    component_type: str | None,
    brand: str | None,
    limit: int,
    offset: int,
) -> tuple[list[tuple[PCComponent, Product]], int]:
    stmt = (
        select(PCComponent, Product)
        .join(Product, PCComponent.product_id == Product.id)
    )
    count_stmt = (
        select(func.count(PCComponent.id))
        .join(Product, PCComponent.product_id == Product.id)
    )

    if component_type:
        stmt = stmt.where(PCComponent.component_type == component_type)
        count_stmt = count_stmt.where(PCComponent.component_type == component_type)
    if brand:
        stmt = stmt.where(Product.brand == brand)
        count_stmt = count_stmt.where(Product.brand == brand)

    total = int(db.scalar(count_stmt) or 0)
    stmt = stmt.order_by(Product.brand, Product.model).limit(limit).offset(offset)
    rows = [tuple(r) for r in db.execute(stmt).all()]
    return rows, total


def get_pc_component(db: Session, component_id: int) -> tuple[PCComponent, Product]:
    row = db.execute(
        select(PCComponent, Product)
        .join(Product, PCComponent.product_id == Product.id)
        .where(PCComponent.id == component_id)
    ).first()
    if not row:
        raise NotFoundError(f"PC component {component_id} not found")
    return tuple(row)


def load_pc_component_spec(db: Session, comp: PCComponent) -> dict:
    return _load_pc_component_spec(db, comp)


def _load_pc_component_spec(db: Session, comp: PCComponent) -> dict:
    table = SPEC_TABLE_BY_COMPONENT_TYPE.get(comp.component_type)
    if not table:
        return {"component_type": comp.component_type}
    spec = db.scalar(select(table).where(table.pc_component_id == comp.id))
    if not spec:
        return {"component_type": comp.component_type}
    return {"component_type": comp.component_type, **_row_to_dict(spec)}


def _row_to_dict(obj) -> dict:
    return {col.name: getattr(obj, col.name) for col in obj.__table__.columns}
