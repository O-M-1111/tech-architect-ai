"""add laptops, keyboards, mice

Revision ID: 0002_peripherals
Revises: 0001_initial
Create Date: 2026-11-21
"""
from alembic import op
import sqlalchemy as sa

revision = "0002_peripherals"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "laptops",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("product_id", sa.Integer, sa.ForeignKey("products.id", ondelete="CASCADE"), unique=True, nullable=False),
        sa.Column("cpu", sa.String(80), nullable=False),
        sa.Column("gpu", sa.String(80)),
        sa.Column("dedicated_gpu", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("ram_gb", sa.Integer, nullable=False),
        sa.Column("ram_type", sa.String(20), nullable=False),
        sa.Column("storage_gb", sa.Integer, nullable=False),
        sa.Column("display_in", sa.Numeric(4, 2), nullable=False),
        sa.Column("resolution", sa.String(20), nullable=False),
        sa.Column("refresh_hz", sa.Integer, nullable=False),
        sa.Column("panel", sa.String(20)),
        sa.Column("battery_wh", sa.Numeric(5, 1), nullable=False),
        sa.Column("weight_kg", sa.Numeric(4, 2), nullable=False),
        sa.Column("os", sa.String(30), nullable=False),
        sa.Column("scores_json", sa.Text),
    )
    op.create_table(
        "keyboards",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("product_id", sa.Integer, sa.ForeignKey("products.id", ondelete="CASCADE"), unique=True, nullable=False),
        sa.Column("type", sa.String(30), nullable=False),
        sa.Column("layout", sa.String(20), nullable=False),
        sa.Column("switches", sa.String(60)),
        sa.Column("hot_swappable", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("actuation_force_g", sa.Numeric(5, 1)),
        sa.Column("key_rollover", sa.String(20), nullable=False),
        sa.Column("connectivity", sa.String(40), nullable=False),
        sa.Column("rgb", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("wrist_rest", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("battery_h", sa.Integer),
        sa.Column("weight_g", sa.Integer),
        sa.Column("scores_json", sa.Text),
    )
    op.create_table(
        "mice",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("product_id", sa.Integer, sa.ForeignKey("products.id", ondelete="CASCADE"), unique=True, nullable=False),
        sa.Column("sensor", sa.String(60), nullable=False),
        sa.Column("max_dpi", sa.Integer, nullable=False),
        sa.Column("polling_hz", sa.Integer, nullable=False),
        sa.Column("shape", sa.String(30), nullable=False),
        sa.Column("buttons", sa.Integer, nullable=False),
        sa.Column("weight_g", sa.Integer, nullable=False),
        sa.Column("connectivity", sa.String(40), nullable=False),
        sa.Column("battery_h", sa.Integer),
        sa.Column("rgb", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("scores_json", sa.Text),
    )


def downgrade() -> None:
    for t in ["mice", "keyboards", "laptops"]:
        op.drop_table(t)
