from sqlalchemy import ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Keyboard(Base):
    __tablename__ = "keyboards"

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), unique=True, index=True
    )
    type: Mapped[str] = mapped_column(String(30))
    layout: Mapped[str] = mapped_column(String(20))
    switches: Mapped[str | None] = mapped_column(String(60))
    hot_swappable: Mapped[bool]
    actuation_force_g: Mapped[float | None] = mapped_column(Numeric(5, 1))
    key_rollover: Mapped[str] = mapped_column(String(20))
    connectivity: Mapped[str] = mapped_column(String(40))
    rgb: Mapped[bool]
    wrist_rest: Mapped[bool]
    battery_h: Mapped[int | None]
    weight_g: Mapped[int | None]
    scores_json: Mapped[str | None] = mapped_column(Text)
