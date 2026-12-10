"""
Seed the PC Architect AI database from data/raw/*.csv.

Usage (from backend/):
    python scripts/seed_db.py
"""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import select  # noqa: E402
from app.core.logging import setup_logging  # noqa: E402
from app.db.database import SessionLocal  # noqa: E402
from app.data_ingestion.pipeline import IngestionPipeline  # noqa: E402
from app.data_ingestion.normalizers import title_brand, to_float, to_int  # noqa: E402
from app.data_ingestion.validators import require_fields, require_positive  # noqa: E402
from app.models import (  # noqa: E402
    ProductCategory, Product, PCComponent,
    CPU, GPU, Motherboard, RAMKit, StorageDevice, PSU, Case, Cooler,
    Smartphone, Monitor, Headphone, Speaker, TV,
    Laptop, Keyboard, Mouse,
    CompatibilityRule, Benchmark,
)

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
REPORT = ROOT / "docs" / "data_quality_report.md"


CATEGORY_MAP = {
    "pc": "PC",
    "smartphone": "Smartphone",
    "monitor": "Monitor",
    "headphone": "Headphone",
    "speaker": "Speaker",
    "tv": "TV",
    "laptop": "Laptop",
    "keyboard": "Keyboard",
    "mouse": "Mouse",
}


def upsert_category(db, slug: str) -> ProductCategory:
    cat = db.scalar(select(ProductCategory).where(ProductCategory.slug == slug))
    if cat:
        return cat
    cat = ProductCategory(slug=slug, display_name=CATEGORY_MAP[slug])
    db.add(cat)
    db.flush()
    return cat


def upsert_product(db, category_id: int, brand: str, model: str, price: float, **kwargs) -> Product:
    p = db.scalar(
        select(Product).where(
            Product.category_id == category_id,
            Product.brand == brand,
            Product.model == model,
        )
    )
    if p:
        p.price_inr = price
        for k, v in kwargs.items():
            setattr(p, k, v)
        db.flush()
        return p
    p = Product(category_id=category_id, brand=brand, model=model, price_inr=price, **kwargs)
    db.add(p)
    db.flush()
    return p


def upsert_pc_component(db, product_id: int, component_type: str, **kwargs) -> PCComponent:
    c = db.scalar(
        select(PCComponent).where(
            PCComponent.product_id == product_id,
            PCComponent.component_type == component_type,
        )
    )
    if c:
        for k, v in kwargs.items():
            setattr(c, k, v)
        db.flush()
        return c
    c = PCComponent(product_id=product_id, component_type=component_type, **kwargs)
    db.add(c)
    db.flush()
    return c


def clean_basic(row: dict) -> dict:
    out = {k: (v.strip() if isinstance(v, str) else v) for k, v in row.items()}
    return out


def load_pc_components(db, pipeline: IngestionPipeline, path: Path) -> None:
    cat = upsert_category(db, "pc")

    SPEC_HANDLERS = {
        "cpu": _handle_cpu,
        "gpu": _handle_gpu,
        "motherboard": _handle_motherboard,
        "ram": _handle_ram,
        "storage": _handle_storage,
        "psu": _handle_psu,
        "case": _handle_case,
        "cooler": _handle_cooler,
    }

    def handler(row: dict) -> None:
        ctype = (row.get("component_type") or "").strip().lower()
        if ctype not in SPEC_HANDLERS:
            raise ValueError(f"unknown component_type={ctype!r}")
        require_fields(row, ["brand", "model", "price_inr"])
        price = to_float(row["price_inr"])
        if price is None:
            raise ValueError("price_inr not numeric")

        product = upsert_product(
            db, category_id=cat.id,
            brand=title_brand(row["brand"]), model=row["model"], price=price,
            source=row.get("source") or "seed",
        )
        comp = upsert_pc_component(
            db, product_id=product.id, component_type=ctype,
            tdp_w=to_int(row.get("tdp_w")),
            performance_score=to_float(row.get("performance_score")),
        )
        SPEC_HANDLERS[ctype](db, comp, row)

    pipeline.run_csv(path, handler, cleaner=clean_basic)


def _upsert_spec(db, model_cls, pc_component_id: int, values: dict):
    obj = db.scalar(select(model_cls).where(model_cls.pc_component_id == pc_component_id))
    if obj:
        for k, v in values.items():
            setattr(obj, k, v)
        db.flush()
        return obj
    obj = model_cls(pc_component_id=pc_component_id, **values)
    db.add(obj)
    db.flush()
    return obj


def _handle_cpu(db, comp, row):
    require_fields(row, ["socket", "cores", "threads", "base_clock_ghz", "boost_clock_ghz", "tdp_w"])
    _upsert_spec(db, CPU, comp.id, {
        "socket": row["socket"].upper(),
        "cores": to_int(row["cores"]),
        "threads": to_int(row["threads"]),
        "base_clock_ghz": to_float(row["base_clock_ghz"]),
        "boost_clock_ghz": to_float(row["boost_clock_ghz"]),
        "tdp_w": to_int(row["tdp_w"]),
    })


def _handle_gpu(db, comp, row):
    require_fields(row, ["vram_gb", "length_mm", "tdp_w", "recommended_psu_w", "perf_1080p", "perf_1440p", "perf_4k"])
    _upsert_spec(db, GPU, comp.id, {
        "vram_gb": to_int(row["vram_gb"]),
        "length_mm": to_int(row["length_mm"]),
        "tdp_w": to_int(row["tdp_w"]),
        "recommended_psu_w": to_int(row["recommended_psu_w"]),
        "perf_1080p": to_float(row["perf_1080p"]),
        "perf_1440p": to_float(row["perf_1440p"]),
        "perf_4k": to_float(row["perf_4k"]),
    })


def _handle_motherboard(db, comp, row):
    require_fields(row, ["socket", "chipset", "form_factor", "ram_generation", "ram_slots", "max_ram_gb"])
    _upsert_spec(db, Motherboard, comp.id, {
        "socket": row["socket"].upper(),
        "chipset": row["chipset"].upper(),
        "form_factor": row["form_factor"].upper(),
        "ram_generation": row["ram_generation"].upper(),
        "ram_slots": to_int(row["ram_slots"]),
        "max_ram_gb": to_int(row["max_ram_gb"]),
    })


def _handle_ram(db, comp, row):
    require_fields(row, ["generation", "capacity_gb", "speed_mhz", "modules"])
    _upsert_spec(db, RAMKit, comp.id, {
        "generation": row["generation"].upper(),
        "capacity_gb": to_int(row["capacity_gb"]),
        "speed_mhz": to_int(row["speed_mhz"]),
        "modules": to_int(row["modules"]),
    })


def _handle_storage(db, comp, row):
    require_fields(row, ["interface", "capacity_gb"])
    _upsert_spec(db, StorageDevice, comp.id, {
        "interface": row["interface"].upper(),
        "capacity_gb": to_int(row["capacity_gb"]),
        "read_mbps": to_int(row.get("read_mbps")),
        "write_mbps": to_int(row.get("write_mbps")),
    })


def _handle_psu(db, comp, row):
    require_fields(row, ["wattage", "efficiency", "modular"])
    _upsert_spec(db, PSU, comp.id, {
        "wattage": to_int(row["wattage"]),
        "efficiency": row["efficiency"],
        "modular": row["modular"],
        "connectors_json": row.get("connectors_json"),
    })


def _handle_case(db, comp, row):
    require_fields(row, ["form_factor_support", "max_gpu_length_mm", "max_cooler_height_mm"])
    _upsert_spec(db, Case, comp.id, {
        "form_factor_support": row["form_factor_support"],
        "max_gpu_length_mm": to_int(row["max_gpu_length_mm"]),
        "max_cooler_height_mm": to_int(row["max_cooler_height_mm"]),
    })


def _handle_cooler(db, comp, row):
    require_fields(row, ["type", "socket_support", "tdp_rating_w"])
    _upsert_spec(db, Cooler, comp.id, {
        "type": row["type"],
        "socket_support": row["socket_support"],
        "height_mm": to_int(row.get("height_mm")),
        "tdp_rating_w": to_int(row["tdp_rating_w"]),
    })


def _load_consumer(db, pipeline, path, slug, model_cls, mapper):
    cat = upsert_category(db, slug)

    def handler(row: dict) -> None:
        require_fields(row, ["brand", "model", "price_inr"])
        price = to_float(row["price_inr"])
        if price is None:
            raise ValueError("price_inr not numeric")
        product = upsert_product(
            db, category_id=cat.id,
            brand=title_brand(row["brand"]), model=row["model"], price=price,
            release_year=to_int(row.get("release_year")),
            source=row.get("source") or "seed",
        )
        obj = db.scalar(select(model_cls).where(model_cls.product_id == product.id))
        values = mapper(row)
        if obj:
            for k, v in values.items():
                setattr(obj, k, v)
            db.flush()
        else:
            db.add(model_cls(product_id=product.id, **values))
            db.flush()

    pipeline.run_csv(path, handler, cleaner=clean_basic)


def load_smartphones(db, pipeline, path):
    _load_consumer(db, pipeline, path, "smartphone", Smartphone, lambda r: {
        "soc": r["soc"], "ram_gb": to_int(r["ram_gb"]),
        "storage_gb": to_int(r["storage_gb"]),
        "display_in": to_float(r["display_in"]),
        "resolution": r["resolution"], "refresh_hz": to_int(r["refresh_hz"]),
        "battery_mah": to_int(r["battery_mah"]), "charging_w": to_int(r["charging_w"]),
        "rear_cam_mp": to_int(r["rear_cam_mp"]), "front_cam_mp": to_int(r["front_cam_mp"]),
        "has_5g": r.get("has_5g", "false").lower() == "true",
        "os": r["os"], "weight_g": to_int(r["weight_g"]),
        "ip_rating": r.get("ip_rating") or None,
        "scores_json": r.get("scores_json"),
    })


def load_monitors(db, pipeline, path):
    _load_consumer(db, pipeline, path, "monitor", Monitor, lambda r: {
        "size_in": to_float(r["size_in"]), "resolution": r["resolution"],
        "panel": r["panel"], "refresh_hz": to_int(r["refresh_hz"]),
        "response_ms": to_float(r["response_ms"]),
        "brightness_nits": to_int(r["brightness_nits"]),
        "hdr": r.get("hdr") or None,
        "srgb_pct": to_float(r.get("srgb_pct")),
        "dci_p3_pct": to_float(r.get("dci_p3_pct")),
        "adaptive_sync": r.get("adaptive_sync"),
        "ports_json": r.get("ports_json"),
        "scores_json": r.get("scores_json"),
    })


def load_headphones(db, pipeline, path):
    _load_consumer(db, pipeline, path, "headphone", Headphone, lambda r: {
        "connection": r["connection"],
        "driver_mm": to_float(r.get("driver_mm")),
        "has_anc": r.get("has_anc", "false").lower() == "true",
        "battery_h": to_int(r.get("battery_h")),
        "codec": r.get("codec"),
        "latency_ms": to_int(r.get("latency_ms")),
        "mic_quality": to_int(r.get("mic_quality")),
        "weight_g": to_int(r.get("weight_g")),
        "freq_response": r.get("freq_response"),
        "scores_json": r.get("scores_json"),
    })


def load_speakers(db, pipeline, path):
    _load_consumer(db, pipeline, path, "speaker", Speaker, lambda r: {
        "type": r["type"],
        "channels": r.get("channels"),
        "output_w": to_int(r.get("output_w")),
        "freq_response": r.get("freq_response"),
        "bluetooth": r.get("bluetooth", "false").lower() == "true",
        "wifi": r.get("wifi", "false").lower() == "true",
        "aux": r.get("aux", "false").lower() == "true",
        "optical": r.get("optical", "false").lower() == "true",
        "hdmi_arc": r.get("hdmi_arc", "false").lower() == "true",
        "has_subwoofer": r.get("has_subwoofer", "false").lower() == "true",
        "room_size": r.get("room_size"),
        "scores_json": r.get("scores_json"),
    })


def load_tvs(db, pipeline, path):
    _load_consumer(db, pipeline, path, "tv", TV, lambda r: {
        "size_in": to_float(r["size_in"]), "resolution": r["resolution"],
        "panel": r["panel"], "refresh_hz": to_int(r["refresh_hz"]),
        "brightness_nits": to_int(r.get("brightness_nits")),
        "hdr_formats": r.get("hdr_formats"),
        "hdmi_2_1": r.get("hdmi_2_1", "false").lower() == "true",
        "vrr": r.get("vrr", "false").lower() == "true",
        "allm": r.get("allm", "false").lower() == "true",
        "dolby_vision": r.get("dolby_vision", "false").lower() == "true",
        "dolby_atmos": r.get("dolby_atmos", "false").lower() == "true",
        "smart_os": r.get("smart_os"),
        "scores_json": r.get("scores_json"),
    })


def load_laptops(db, pipeline, path):
    _load_consumer(db, pipeline, path, "laptop", Laptop, lambda r: {
        "cpu": r["cpu"],
        "gpu": r.get("gpu") or None,
        "dedicated_gpu": r.get("dedicated_gpu", "false").lower() == "true",
        "ram_gb": to_int(r["ram_gb"]),
        "ram_type": r["ram_type"],
        "storage_gb": to_int(r["storage_gb"]),
        "display_in": to_float(r["display_in"]),
        "resolution": r["resolution"],
        "refresh_hz": to_int(r["refresh_hz"]),
        "panel": r.get("panel") or None,
        "battery_wh": to_float(r["battery_wh"]),
        "weight_kg": to_float(r["weight_kg"]),
        "os": r["os"],
        "scores_json": r.get("scores_json"),
    })


def load_keyboards(db, pipeline, path):
    _load_consumer(db, pipeline, path, "keyboard", Keyboard, lambda r: {
        "type": r["type"],
        "layout": r["layout"],
        "switches": r.get("switches") or None,
        "hot_swappable": r.get("hot_swappable", "false").lower() == "true",
        "actuation_force_g": to_float(r.get("actuation_force_g")),
        "key_rollover": r["key_rollover"],
        "connectivity": r["connectivity"],
        "rgb": r.get("rgb", "false").lower() == "true",
        "wrist_rest": r.get("wrist_rest", "false").lower() == "true",
        "battery_h": to_int(r.get("battery_h")),
        "weight_g": to_int(r.get("weight_g")),
        "scores_json": r.get("scores_json"),
    })


def load_mice(db, pipeline, path):
    _load_consumer(db, pipeline, path, "mouse", Mouse, lambda r: {
        "sensor": r["sensor"],
        "max_dpi": to_int(r["max_dpi"]),
        "polling_hz": to_int(r["polling_hz"]),
        "shape": r["shape"],
        "buttons": to_int(r["buttons"]),
        "weight_g": to_int(r["weight_g"]),
        "connectivity": r["connectivity"],
        "battery_h": to_int(r.get("battery_h")),
        "rgb": r.get("rgb", "false").lower() == "true",
        "scores_json": r.get("scores_json"),
    })


def load_compatibility_rules(db, pipeline, path):
    def handler(row):
        require_fields(row, ["rule_key", "component_a_type", "component_b_type", "rule_type", "expression", "explanation_template"])
        existing = db.scalar(select(CompatibilityRule).where(CompatibilityRule.rule_key == row["rule_key"]))
        if existing:
            existing.component_a_type = row["component_a_type"]
            existing.component_b_type = row["component_b_type"]
            existing.rule_type = row["rule_type"]
            existing.expression = row["expression"]
            existing.explanation_template = row["explanation_template"]
        else:
            db.add(CompatibilityRule(
                rule_key=row["rule_key"],
                component_a_type=row["component_a_type"],
                component_b_type=row["component_b_type"],
                rule_type=row["rule_type"],
                expression=row["expression"],
                explanation_template=row["explanation_template"],
            ))
        db.flush()

    pipeline.run_csv(path, handler, cleaner=clean_basic)


def load_benchmarks(db, pipeline, path):
    def handler(row):
        require_fields(row, ["cpu_brand", "cpu_model", "gpu_brand", "gpu_model", "resolution", "game", "fps"])
        cpu = db.scalar(
            select(CPU).join(PCComponent, CPU.pc_component_id == PCComponent.id)
            .join(Product, PCComponent.product_id == Product.id)
            .where(Product.brand == title_brand(row["cpu_brand"]), Product.model == row["cpu_model"])
        )
        gpu = db.scalar(
            select(GPU).join(PCComponent, GPU.pc_component_id == PCComponent.id)
            .join(Product, PCComponent.product_id == Product.id)
            .where(Product.brand == title_brand(row["gpu_brand"]), Product.model == row["gpu_model"])
        )
        if not cpu or not gpu:
            raise ValueError(f"unresolved benchmark refs cpu={row['cpu_model']} gpu={row['gpu_model']}")
        db.add(Benchmark(
            cpu_id=cpu.id, gpu_id=gpu.id,
            resolution=row["resolution"], game=row["game"],
            fps=to_float(row["fps"]), source=row.get("source"),
        ))
        db.flush()

    pipeline.run_csv(path, handler, cleaner=clean_basic)


def main() -> None:
    setup_logging()
    db = SessionLocal()

    runs = [
        ("pc_components.csv", lambda p: load_pc_components(db, p, RAW / "pc_components.csv")),
        ("smartphones.csv",   lambda p: load_smartphones(db, p, RAW / "smartphones.csv")),
        ("monitors.csv",      lambda p: load_monitors(db, p, RAW / "monitors.csv")),
        ("headphones.csv",    lambda p: load_headphones(db, p, RAW / "headphones.csv")),
        ("speakers.csv",      lambda p: load_speakers(db, p, RAW / "speakers.csv")),
        ("tvs.csv",           lambda p: load_tvs(db, p, RAW / "tvs.csv")),
        ("laptops.csv",       lambda p: load_laptops(db, p, RAW / "laptops.csv")),
        ("keyboards.csv",     lambda p: load_keyboards(db, p, RAW / "keyboards.csv")),
        ("mice.csv",          lambda p: load_mice(db, p, RAW / "mice.csv")),
        ("compatibility_rules.csv", lambda p: load_compatibility_rules(db, p, RAW / "compatibility_rules.csv")),
        ("benchmarks.csv",    lambda p: load_benchmarks(db, p, RAW / "benchmarks.csv")),
    ]

    report_lines = ["# Data Quality Report", ""]
    total_ok = total_rej = 0

    for name, runner in runs:
        path = RAW / name
        if not path.exists():
            report_lines.append(f"- {name} not found - skipped")
            continue
        pipeline = IngestionPipeline(db, name)
        try:
            runner(pipeline)
            db.commit()
        except Exception as exc:
            db.rollback()
            report_lines.append(f"- {name} FAILED: {exc}")
            continue

        s = pipeline.summary()
        total_ok += s["accepted"]
        total_rej += s["rejected"]
        report_lines.append(f"- `{name}` - accepted: **{s['accepted']}**, rejected: **{s['rejected']}**")
        for row, reason in s["reasons"]:
            report_lines.append(f"    - row {row}: {reason}")

    report_lines += ["", f"**Totals:** accepted={total_ok}, rejected={total_rej}", ""]
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(report_lines), encoding="utf-8")

    print(f"Seed complete. Accepted={total_ok}, Rejected={total_rej}")
    print(f"Report: {REPORT}")
    db.close()


if __name__ == "__main__":
    main()
