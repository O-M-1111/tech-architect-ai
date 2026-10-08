from decimal import Decimal

from pydantic import BaseModel


class ProductSummary(BaseModel):
    id: int
    category_slug: str
    category_name: str
    brand: str
    model: str
    price_inr: Decimal
    release_year: int | None = None
    image_url: str | None = None

    @classmethod
    def from_orm_product(cls, product) -> "ProductSummary":
        return cls(
            id=product.id,
            category_slug=product.category.slug,
            category_name=product.category.display_name,
            brand=product.brand,
            model=product.model,
            price_inr=product.price_inr,
            release_year=product.release_year,
            image_url=product.image_url,
        )


class ProductDetail(ProductSummary):
    source: str | None = None
    spec: dict = {}
