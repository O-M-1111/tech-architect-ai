from sqlalchemy import ForeignKey, Index, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class PCComponent(Base):
    __tablename__ = "pc_components"
    __table_args__ = (
        UniqueConstraint("product_id", "component_type", name="uq_pc_component_type"),
        Index("ix_pc_components_type", "component_type"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), index=True
    )
    component_type: Mapped[str] = mapped_column(String(24), index=True)
    tdp_w: Mapped[int | None]
    performance_score: Mapped[float | None] = mapped_column(Numeric(5, 2))
