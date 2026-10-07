"""initial schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-01-01
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("name", sa.String(120)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_users_email", "users", ["email"])

    op.create_table(
        "user_preferences",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("category", sa.String(40), nullable=False),
        sa.Column("prefs_json", sa.Text, server_default="{}"),
    )
    op.create_index("ix_user_preferences_user", "user_preferences", ["user_id"])
    op.create_index("ix_user_preferences_category", "user_preferences", ["category"])

    op.create_table(
        "product_categories",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("slug", sa.String(40), nullable=False, unique=True),
        sa.Column("display_name", sa.String(60), nullable=False),
    )
    op.create_index("ix_product_categories_slug", "product_categories", ["slug"])

    op.create_table(
        "products",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("category_id", sa.Integer, sa.ForeignKey("product_categories.id"), nullable=False),
        sa.Column("brand", sa.String(80), nullable=False),
        sa.Column("model", sa.String(160), nullable=False),
        sa.Column("price_inr", sa.Numeric(12, 2), nullable=False),
        sa.Column("image_url", sa.String(500)),
        sa.Column("release_year", sa.Integer),
        sa.Column("source", sa.String(120)),
        sa.Column("ingested_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("category_id", "brand", "model", name="uq_products_natural_key"),
    )
    op.create_index("ix_products_category", "products", ["category_id"])
    op.create_index("ix_products_brand", "products", ["brand"])
    op.create_index("ix_products_price", "products", ["price_inr"])

    op.create_table(
        "pc_components",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("product_id", sa.Integer, sa.ForeignKey("products.id", ondelete="CASCADE"), nullable=False),
        sa.Column("component_type", sa.String(24), nullable=False),
        sa.Column("tdp_w", sa.Integer),
        sa.Column("performance_score", sa.Numeric(5, 2)),
        sa.UniqueConstraint("product_id", "component_type", name="uq_pc_component_type"),
    )
    op.create_index("ix_pc_components_type", "pc_components", ["component_type"])

    op.create_table("cpus",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("pc_component_id", sa.Integer, sa.ForeignKey("pc_components.id", ondelete="CASCADE"), unique=True, nullable=False),
        sa.Column("socket", sa.String(20), nullable=False),
        sa.Column("cores", sa.Integer, nullable=False),
        sa.Column("threads", sa.Integer, nullable=False),
        sa.Column("base_clock_ghz", sa.Numeric(4, 2), nullable=False),
        sa.Column("boost_clock_ghz", sa.Numeric(4, 2), nullable=False),
        sa.Column("tdp_w", sa.Integer, nullable=False),
    )
    op.create_index("ix_cpus_socket", "cpus", ["socket"])

    op.create_table("gpus",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("pc_component_id", sa.Integer, sa.ForeignKey("pc_components.id", ondelete="CASCADE"), unique=True, nullable=False),
        sa.Column("vram_gb", sa.Integer, nullable=False),
        sa.Column("length_mm", sa.Integer, nullable=False),
        sa.Column("tdp_w", sa.Integer, nullable=False),
        sa.Column("recommended_psu_w", sa.Integer, nullable=False),
        sa.Column("perf_1080p", sa.Numeric(5, 2), nullable=False),
        sa.Column("perf_1440p", sa.Numeric(5, 2), nullable=False),
        sa.Column("perf_4k", sa.Numeric(5, 2), nullable=False),
    )

    op.create_table("motherboards",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("pc_component_id", sa.Integer, sa.ForeignKey("pc_components.id", ondelete="CASCADE"), unique=True, nullable=False),
        sa.Column("socket", sa.String(20), nullable=False),
        sa.Column("chipset", sa.String(40), nullable=False),
        sa.Column("form_factor", sa.String(20), nullable=False),
        sa.Column("ram_generation", sa.String(10), nullable=False),
        sa.Column("ram_slots", sa.Integer, nullable=False),
        sa.Column("max_ram_gb", sa.Integer, nullable=False),
    )
    op.create_index("ix_motherboards_socket_chipset", "motherboards", ["socket", "chipset"])

    op.create_table("ram_kits",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("pc_component_id", sa.Integer, sa.ForeignKey("pc_components.id", ondelete="CASCADE"), unique=True, nullable=False),
        sa.Column("generation", sa.String(10), nullable=False),
        sa.Column("capacity_gb", sa.Integer, nullable=False),
        sa.Column("speed_mhz", sa.Integer, nullable=False),
        sa.Column("modules", sa.Integer, nullable=False),
    )
    op.create_index("ix_ram_kits_generation", "ram_kits", ["generation"])

    op.create_table("storage_devices",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("pc_component_id", sa.Integer, sa.ForeignKey("pc_components.id", ondelete="CASCADE"), unique=True, nullable=False),
        sa.Column("interface", sa.String(20), nullable=False),
        sa.Column("capacity_gb", sa.Integer, nullable=False),
        sa.Column("read_mbps", sa.Integer),
        sa.Column("write_mbps", sa.Integer),
    )

    op.create_table("psus",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("pc_component_id", sa.Integer, sa.ForeignKey("pc_components.id", ondelete="CASCADE"), unique=True, nullable=False),
        sa.Column("wattage", sa.Integer, nullable=False),
        sa.Column("efficiency", sa.String(20), nullable=False),
        sa.Column("modular", sa.String(20), nullable=False),
        sa.Column("connectors_json", sa.Text),
    )

    op.create_table("cases",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("pc_component_id", sa.Integer, sa.ForeignKey("pc_components.id", ondelete="CASCADE"), unique=True, nullable=False),
        sa.Column("form_factor_support", sa.String(60), nullable=False),
        sa.Column("max_gpu_length_mm", sa.Integer, nullable=False),
        sa.Column("max_cooler_height_mm", sa.Integer, nullable=False),
    )

    op.create_table("coolers",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("pc_component_id", sa.Integer, sa.ForeignKey("pc_components.id", ondelete="CASCADE"), unique=True, nullable=False),
        sa.Column("type", sa.String(20), nullable=False),
        sa.Column("socket_support", sa.String(120), nullable=False),
        sa.Column("height_mm", sa.Integer),
        sa.Column("tdp_rating_w", sa.Integer, nullable=False),
    )

    op.create_table("smartphones",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("product_id", sa.Integer, sa.ForeignKey("products.id", ondelete="CASCADE"), unique=True, nullable=False),
        sa.Column("soc", sa.String(60), nullable=False),
        sa.Column("ram_gb", sa.Integer, nullable=False),
        sa.Column("storage_gb", sa.Integer, nullable=False),
        sa.Column("display_in", sa.Numeric(4, 2), nullable=False),
        sa.Column("resolution", sa.String(20), nullable=False),
        sa.Column("refresh_hz", sa.Integer, nullable=False),
        sa.Column("battery_mah", sa.Integer, nullable=False),
        sa.Column("charging_w", sa.Integer, nullable=False),
        sa.Column("rear_cam_mp", sa.Integer, nullable=False),
        sa.Column("front_cam_mp", sa.Integer, nullable=False),
        sa.Column("has_5g", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("os", sa.String(30), nullable=False),
        sa.Column("weight_g", sa.Integer, nullable=False),
        sa.Column("ip_rating", sa.String(20)),
        sa.Column("scores_json", sa.Text),
    )

    op.create_table("monitors",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("product_id", sa.Integer, sa.ForeignKey("products.id", ondelete="CASCADE"), unique=True, nullable=False),
        sa.Column("size_in", sa.Numeric(4, 1), nullable=False),
        sa.Column("resolution", sa.String(20), nullable=False),
        sa.Column("panel", sa.String(20), nullable=False),
        sa.Column("refresh_hz", sa.Integer, nullable=False),
        sa.Column("response_ms", sa.Numeric(4, 2), nullable=False),
        sa.Column("brightness_nits", sa.Integer, nullable=False),
        sa.Column("hdr", sa.String(40)),
        sa.Column("srgb_pct", sa.Numeric(5, 1)),
        sa.Column("dci_p3_pct", sa.Numeric(5, 1)),
        sa.Column("adaptive_sync", sa.String(40)),
        sa.Column("ports_json", sa.Text),
        sa.Column("scores_json", sa.Text),
    )
    op.create_index("ix_monitors_resolution", "monitors", ["resolution"])

    op.create_table("headphones",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("product_id", sa.Integer, sa.ForeignKey("products.id", ondelete="CASCADE"), unique=True, nullable=False),
        sa.Column("connection", sa.String(20), nullable=False),
        sa.Column("driver_mm", sa.Numeric(4, 1)),
        sa.Column("has_anc", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("battery_h", sa.Integer),
        sa.Column("codec", sa.String(80)),
        sa.Column("latency_ms", sa.Integer),
        sa.Column("mic_quality", sa.Integer),
        sa.Column("weight_g", sa.Integer),
        sa.Column("freq_response", sa.String(60)),
        sa.Column("scores_json", sa.Text),
    )

    op.create_table("speakers",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("product_id", sa.Integer, sa.ForeignKey("products.id", ondelete="CASCADE"), unique=True, nullable=False),
        sa.Column("type", sa.String(30), nullable=False),
        sa.Column("channels", sa.String(10)),
        sa.Column("output_w", sa.Integer),
        sa.Column("freq_response", sa.String(60)),
        sa.Column("bluetooth", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("wifi", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("aux", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("optical", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("hdmi_arc", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("has_subwoofer", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("room_size", sa.String(20)),
        sa.Column("scores_json", sa.Text),
    )

    op.create_table("tvs",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("product_id", sa.Integer, sa.ForeignKey("products.id", ondelete="CASCADE"), unique=True, nullable=False),
        sa.Column("size_in", sa.Numeric(4, 1), nullable=False),
        sa.Column("resolution", sa.String(20), nullable=False),
        sa.Column("panel", sa.String(20), nullable=False),
        sa.Column("refresh_hz", sa.Integer, nullable=False),
        sa.Column("brightness_nits", sa.Integer),
        sa.Column("hdr_formats", sa.String(80)),
        sa.Column("hdmi_2_1", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("vrr", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("allm", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("dolby_vision", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("dolby_atmos", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("smart_os", sa.String(30)),
        sa.Column("scores_json", sa.Text),
    )

    op.create_table("builds",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("category", sa.String(40), nullable=False),
        sa.Column("total_price_inr", sa.Numeric(12, 2)),
        sa.Column("notes", sa.Text),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_builds_user", "builds", ["user_id"])
    op.create_index("ix_builds_category", "builds", ["category"])

    op.create_table("build_components",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("build_id", sa.Integer, sa.ForeignKey("builds.id", ondelete="CASCADE"), nullable=False),
        sa.Column("component_type", sa.String(24), nullable=False),
        sa.Column("product_id", sa.Integer, sa.ForeignKey("products.id", ondelete="RESTRICT"), nullable=False),
    )
    op.create_index("ix_build_components_build", "build_components", ["build_id"])

    op.create_table("compatibility_rules",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("rule_key", sa.String(80), unique=True, nullable=False),
        sa.Column("component_a_type", sa.String(24), nullable=False),
        sa.Column("component_b_type", sa.String(24), nullable=False),
        sa.Column("rule_type", sa.String(12), nullable=False),
        sa.Column("expression", sa.Text, nullable=False),
        sa.Column("explanation_template", sa.Text, nullable=False),
        sa.Column("version", sa.Integer, nullable=False, server_default="1"),
    )
    op.create_index("ix_compat_rule_types", "compatibility_rules", ["component_a_type", "component_b_type"])

    op.create_table("benchmarks",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("cpu_id", sa.Integer, sa.ForeignKey("cpus.id", ondelete="CASCADE"), nullable=False),
        sa.Column("gpu_id", sa.Integer, sa.ForeignKey("gpus.id", ondelete="CASCADE"), nullable=False),
        sa.Column("resolution", sa.String(10), nullable=False),
        sa.Column("game", sa.String(80), nullable=False),
        sa.Column("fps", sa.Numeric(6, 2), nullable=False),
        sa.Column("source", sa.String(120)),
    )
    op.create_index("ix_benchmarks_cpu_gpu_res", "benchmarks", ["cpu_id", "gpu_id", "resolution"])

    op.create_table("saved_products",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("product_id", sa.Integer, sa.ForeignKey("products.id", ondelete="CASCADE"), nullable=False),
        sa.Column("saved_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("user_id", "product_id", name="uq_saved_user_product"),
    )
    op.create_index("ix_saved_products_user", "saved_products", ["user_id"])

    op.create_table("ingestion_rejects",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("source_file", sa.String(200), nullable=False),
        sa.Column("row_number", sa.Integer, nullable=False),
        sa.Column("raw_row", sa.Text, nullable=False),
        sa.Column("reason", sa.Text, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )


def downgrade() -> None:
    for t in [
        "ingestion_rejects", "saved_products", "benchmarks", "compatibility_rules",
        "build_components", "builds",
        "tvs", "speakers", "headphones", "monitors", "smartphones",
        "coolers", "cases", "psus", "storage_devices", "ram_kits",
        "motherboards", "gpus", "cpus",
        "pc_components", "products", "product_categories",
        "user_preferences", "users",
    ]:
        op.drop_table(t)
