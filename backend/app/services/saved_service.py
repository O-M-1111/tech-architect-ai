from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import AppError, NotFoundError
from app.models import Product, ProductCategory, SavedProduct, User
from app.schemas.saved import SavedListResponse, SavedProductOut


class AlreadySavedError(AppError):
    code = "ALREADY_SAVED"
    http_status = 409


def list_saved(db: Session, user: User) -> SavedListResponse:
    rows = db.execute(
        select(SavedProduct, Product, ProductCategory)
        .join(Product, SavedProduct.product_id == Product.id)
        .join(ProductCategory, Product.category_id == ProductCategory.id)
        .where(SavedProduct.user_id == user.id)
        .order_by(SavedProduct.saved_at.desc())
    ).all()

    items = [
        SavedProductOut(
            id=sp.id,
            product_id=p.id,
            brand=p.brand,
            model=p.model,
            category_slug=cat.slug,
            price_inr=p.price_inr,
            saved_at=sp.saved_at,
        )
        for sp, p, cat in rows
    ]
    return SavedListResponse(items=items, total=len(items))


def add_saved(db: Session, user: User, product_id: int) -> SavedProductOut:
    product = db.scalar(select(Product).where(Product.id == product_id))
    if not product:
        raise NotFoundError(f"Product {product_id} not found")

    existing = db.scalar(
        select(SavedProduct).where(
            SavedProduct.user_id == user.id,
            SavedProduct.product_id == product_id,
        )
    )
    if existing:
        raise AlreadySavedError("Product is already in your saved list.")

    row = SavedProduct(user_id=user.id, product_id=product_id)
    db.add(row)
    db.commit()
    db.refresh(row)

    category = db.scalar(select(ProductCategory).where(ProductCategory.id == product.category_id))
    return SavedProductOut(
        id=row.id,
        product_id=product.id,
        brand=product.brand,
        model=product.model,
        category_slug=category.slug if category else "unknown",
        price_inr=product.price_inr,
        saved_at=row.saved_at,
    )


def remove_saved(db: Session, user: User, product_id: int) -> None:
    row = db.scalar(
        select(SavedProduct).where(
            SavedProduct.user_id == user.id,
            SavedProduct.product_id == product_id,
        )
    )
    if not row:
        raise NotFoundError("Saved product not found")
    db.delete(row)
    db.commit()
