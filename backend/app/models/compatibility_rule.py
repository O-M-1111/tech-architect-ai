from sqlalchemy import Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class CompatibilityRule(Base):
    __tablename__ = "compatibility_rules"
    __table_args__ = (
        Index("ix_compat_rule_types", "component_a_type", "component_b_type"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    rule_key: Mapped[str] = mapped_column(String(80), unique=True)
    component_a_type: Mapped[str] = mapped_column(String(24))
    component_b_type: Mapped[str] = mapped_column(String(24))
    rule_type: Mapped[str] = mapped_column(String(12))
    expression: Mapped[str] = mapped_column(Text)
    explanation_template: Mapped[str] = mapped_column(Text)
    version: Mapped[int] = mapped_column(default=1)
