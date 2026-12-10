from sqlalchemy import ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Laptop(Base):
    __tablename__ = "laptops"

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), unique=True, index=True
    )
    cpu: Mapped[str] = mapped_column(String(80))
    gpu: Mapped[str | None] = mapped_column(String(80))
    dedicated_gpu: Mapped[bool]
    ram_gb: Mapped[int]
    ram_type: Mapped[str] = mapped_column(String(20))
    storage_gb: Mapped[int]
    display_in: Mapped[float] = mapped_column(Numeric(4, 2))
    resolution: Mapped[str] = mapped_column(String(20))
    refresh_hz: Mapped[int]
    panel: Mapped[str | None] = mapped_column(String(20))
    battery_wh: Mapped[float] = mapped_column(Numeric(5, 1))
    weight_kg: Mapped[float] = mapped_column(Numeric(4, 2))
    os: Mapped[str] = mapped_column(String(30))
    scores_json: Mapped[str | None] = mapped_column(Text)
