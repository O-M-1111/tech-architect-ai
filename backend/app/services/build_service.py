import json
import logging
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.errors import BadRequestError, NotFoundError
from app.models import (
    Build, BuildComponent, PCComponent, Product, ProductCategory, User,
)
from app.schemas.builds import (
    BuildComponentOut, BuildCreateRequest, BuildDetail, BuildSummary,
)
from app.services.compatibility_engine import engine as compat_engine

logger = logging.getLogger(__name__)


def _load_product(db: Session, product_id: int) -> Product:
    p = db.scalar(select(Product).where(Product.id == product_id))
    if not p:
        raise BadRequestError(
            f"Product {product_id} not found",
            details=[{"unresolved_product_ids": [product_id]}],
        )
    return p


def _resolve_component_type(db: Session, product: Product) -> str:
    cat = db.scalar(select(ProductCategory).where(ProductCategory.id == product.category_id))
    if cat and cat.slug == "pc":
        comp = db.scalar(select(PCComponent).where(PCComponent.product_id == product.id))
        if comp:
            return comp.component_type
    return (cat.slug if cat else "unknown")


def _serialize_detail(db: Session, build: Build) -> BuildDetail:
    components: list[BuildComponentOut] = []
    for bc in build.components:
        product = db.scalar(select(Product).where(Product.id == bc.product_id))
        if not product:
            continue
        components.append(BuildComponentOut(
            component_type=bc.component_type,
            product_id=product.id,
            brand=product.brand,
            model=product.model,
            price_inr=product.price_inr,
        ))

    snapshot = None
    if build.notes and build.notes.startswith("COMPAT_SNAPSHOT:"):
        try:
            snapshot = json.loads(build.notes.split(":", 1)[1])
        except (ValueError, IndexError):
            snapshot = None

    return BuildDetail(
        id=build.id,
        name=build.name,
        category=build.category,
        total_price_inr=build.total_price_inr,
        notes=(build.notes.split(":", 1)[0] if build.notes and build.notes.startswith("COMPAT_SNAPSHOT:") else build.notes),
        created_at=build.created_at,
        components=components,
        compatibility_snapshot=snapshot,
    )


def list_builds(db: Session, user: User) -> list[BuildSummary]:
    rows = db.scalars(
        select(Build)
        .options(selectinload(Build.components))
        .where(Build.user_id == user.id)
        .order_by(Build.created_at.desc())
    ).all()

    out: list[BuildSummary] = []
    for b in rows:
        out.append(BuildSummary(
            id=b.id,
            name=b.name,
            category=b.category,
            total_price_inr=b.total_price_inr,
            component_count=len(b.components),
            created_at=b.created_at,
        ))
    return out


def get_build(db: Session, user: User, build_id: int) -> BuildDetail:
    build = db.scalar(
        select(Build)
        .options(selectinload(Build.components))
        .where(Build.id == build_id, Build.user_id == user.id)
    )
    if not build:
        raise NotFoundError(f"Build {build_id} not found")
    return _serialize_detail(db, build)


def create_build(db: Session, user: User, payload: BuildCreateRequest) -> BuildDetail:
    products = [_load_product(db, pid) for pid in payload.component_ids]

    types: list[tuple[int, str, Decimal]] = []
    is_pc = False
    for pid, p in zip(payload.component_ids, products):
        ctype = _resolve_component_type(db, p)
        if ctype in {"cpu", "gpu", "motherboard", "ram", "storage", "psu", "case", "cooler"}:
            is_pc = True
        types.append((pid, ctype, Decimal(p.price_inr)))

    total = sum((t[2] for t in types), Decimal("0"))

    notes_value = payload.notes
    if is_pc:
        try:
            pc_ids: list[int] = []
            for pid in payload.component_ids:
                comp = db.scalar(select(PCComponent).where(PCComponent.product_id == pid))
                if comp:
                    pc_ids.append(comp.id)
            if pc_ids:
                report = compat_engine.check(db, pc_ids)
                snapshot = {
                    "overall_status": report.overall_status,
                    "summary": report.summary,
                    "results": [
                        {"rule_key": r.rule_key, "status": r.status, "message": r.message}
                        for r in report.results
                    ],
                }
                notes_value = "COMPAT_SNAPSHOT:" + json.dumps(snapshot)
        except Exception as exc:
            logger.warning("compat snapshot failed: %s", exc)

    build = Build(
        user_id=user.id,
        name=payload.name,
        category=payload.category,
        total_price_inr=total,
        notes=notes_value,
    )
    db.add(build)
    db.flush()

    for pid, ctype, _ in types:
        db.add(BuildComponent(build_id=build.id, component_type=ctype, product_id=pid))

    db.commit()
    db.refresh(build)
    build = db.scalar(
        select(Build).options(selectinload(Build.components)).where(Build.id == build.id)
    )
    return _serialize_detail(db, build)


def delete_build(db: Session, user: User, build_id: int) -> None:
    build = db.scalar(
        select(Build).where(Build.id == build_id, Build.user_id == user.id)
    )
    if not build:
        raise NotFoundError(f"Build {build_id} not found")
    db.delete(build)
    db.commit()
