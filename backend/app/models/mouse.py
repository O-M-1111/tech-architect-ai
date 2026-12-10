from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Mouse(Base):
    __tablename__ = "mice"

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), unique=True, index=True
    )
    sensor: Mapped[str] = mapped_column(String(60))
    max_dpi: Mapped[int]
    polling_hz: Mapped[int]
    shape: Mapped[str] = mapped_column(String(30))
    buttons: Mapped[int]
    weight_g: Mapped[int]
    connectivity: Mapped[str] = mapped_column(String(40))
    battery_h: Mapped[int | None]
    rgb: Mapped[bool]
    scores_json: Mapped[str | None] = mapped_column(Text)
