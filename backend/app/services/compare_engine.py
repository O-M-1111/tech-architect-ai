"""
Deterministic product comparison.

Same-category only. Per-metric min-max normalization scoped to the selected
set. Direction of "best" declared per metric in METRIC_CONFIGS.
"""
import logging
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import BadRequestError
from app.models import (
    CPU, Case, Cooler, GPU, Headphone, Keyboard, Laptop, Monitor, Motherboard,
    Mouse, PCComponent, PSU, Product, ProductCategory, RAMKit, Smartphone,
    Speaker, StorageDevice, TV,
)

logger = logging.getLogger(__name__)


SPEC_TABLE_BY_SLUG = {
    "smartphone": Smartphone,
    "monitor": Monitor,
    "headphone": Headphone,
    "speaker": Speaker,
    "tv": TV,
    "laptop": Laptop,
    "keyboard": Keyboard,
    "mouse": Mouse,
}

SPEC_TABLE_BY_PC_TYPE = {
    "cpu": CPU,
    "gpu": GPU,
    "motherboard": Motherboard,
    "ram": RAMKit,
    "storage": StorageDevice,
    "psu": PSU,
    "case": Case,
    "cooler": Cooler,
}


METRIC_CONFIGS: dict[str, list[dict[str, Any]]] = {
    "smartphone": [
        {"key": "price", "column": "price_inr", "label": "Price", "unit": "Rs", "higher_is_better": False, "source": "product"},
        {"key": "ram_gb", "column": "ram_gb", "label": "RAM", "unit": "GB", "higher_is_better": True},
        {"key": "storage_gb", "column": "storage_gb", "label": "Storage", "unit": "GB", "higher_is_better": True},
        {"key": "battery_mah", "column": "battery_mah", "label": "Battery", "unit": "mAh", "higher_is_better": True},
        {"key": "refresh_hz", "column": "refresh_hz", "label": "Refresh Rate", "unit": "Hz", "higher_is_better": True},
        {"key": "charging_w", "column": "charging_w", "label": "Charging", "unit": "W", "higher_is_better": True},
    ],
    "monitor": [
        {"key": "price", "column": "price_inr", "label": "Price", "unit": "Rs", "higher_is_better": False, "source": "product"},
        {"key": "size_in", "column": "size_in", "label": "Size", "unit": "in", "higher_is_better": True},
        {"key": "refresh_hz", "column": "refresh_hz", "label": "Refresh Rate", "unit": "Hz", "higher_is_better": True},
        {"key": "response_ms", "column": "response_ms", "label": "Response", "unit": "ms", "higher_is_better": False},
        {"key": "brightness_nits", "column": "brightness_nits", "label": "Brightness", "unit": "nits", "higher_is_better": True},
        {"key": "srgb_pct", "column": "srgb_pct", "label": "sRGB", "unit": "%", "higher_is_better": True},
        {"key": "dci_p3_pct", "column": "dci_p3_pct", "label": "DCI-P3", "unit": "%", "higher_is_better": True},
    ],
    "headphone": [
        {"key": "price", "column": "price_inr", "label": "Price", "unit": "Rs", "higher_is_better": False, "source": "product"},
        {"key": "driver_mm", "column": "driver_mm", "label": "Driver", "unit": "mm", "higher_is_better": True},
        {"key": "battery_h", "column": "battery_h", "label": "Battery", "unit": "h", "higher_is_better": True},
        {"key": "latency_ms", "column": "latency_ms", "label": "Latency", "unit": "ms", "higher_is_better": False},
        {"key": "mic_quality", "column": "mic_quality", "label": "Mic Quality", "unit": "/100", "higher_is_better": True},
        {"key": "weight_g", "column": "weight_g", "label": "Weight", "unit": "g", "higher_is_better": False},
    ],
    "speaker": [
        {"key": "price", "column": "price_inr", "label": "Price", "unit": "Rs", "higher_is_better": False, "source": "product"},
        {"key": "output_w", "column": "output_w", "label": "Output", "unit": "W", "higher_is_better": True},
    ],
    "tv": [
        {"key": "price", "column": "price_inr", "label": "Price", "unit": "Rs", "higher_is_better": False, "source": "product"},
        {"key": "size_in", "column": "size_in", "label": "Size", "unit": "in", "higher_is_better": True},
        {"key": "refresh_hz", "column": "refresh_hz", "label": "Refresh Rate", "unit": "Hz", "higher_is_better": True},
        {"key": "brightness_nits", "column": "brightness_nits", "label": "Brightness", "unit": "nits", "higher_is_better": True},
    ],
    "laptop": [
        {"key": "price", "column": "price_inr", "label": "Price", "unit": "Rs", "higher_is_better": False, "source": "product"},
        {"key": "ram_gb", "column": "ram_gb", "label": "RAM", "unit": "GB", "higher_is_better": True},
        {"key": "storage_gb", "column": "storage_gb", "label": "Storage", "unit": "GB", "higher_is_better": True},
        {"key": "refresh_hz", "column": "refresh_hz", "label": "Refresh Rate", "unit": "Hz", "higher_is_better": True},
        {"key": "battery_wh", "column": "battery_wh", "label": "Battery", "unit": "Wh", "higher_is_better": True},
        {"key": "weight_kg", "column": "weight_kg", "label": "Weight", "unit": "kg", "higher_is_better": False},
    ],
    "keyboard": [
        {"key": "price", "column": "price_inr", "label": "Price", "unit": "Rs", "higher_is_better": False, "source": "product"},
        {"key": "battery_h", "column": "battery_h", "label": "Battery", "unit": "h", "higher_is_better": True},
        {"key": "weight_g", "column": "weight_g", "label": "Weight", "unit": "g", "higher_is_better": False},
    ],
    "mouse": [
        {"key": "price", "column": "price_inr", "label": "Price", "unit": "Rs", "higher_is_better": False, "source": "product"},
        {"key": "max_dpi", "column": "max_dpi", "label": "Max DPI", "unit": "DPI", "higher_is_better": True},
        {"key": "polling_hz", "column": "polling_hz", "label": "Polling Rate", "unit": "Hz", "higher_is_better": True},
        {"key": "weight_g", "column": "weight_g", "label": "Weight", "unit": "g", "higher_is_better": False},
        {"key": "battery_h", "column": "battery_h", "label": "Battery", "unit": "h", "higher_is_better": True},
    ],
    "pc:cpu": [
        {"key": "price", "column": "price_inr", "label": "Price", "unit": "Rs", "higher_is_better": False, "source": "product"},
        {"key": "cores", "column": "cores", "label": "Cores", "unit": "", "higher_is_better": True},
        {"key": "threads", "column": "threads", "label": "Threads", "unit": "", "higher_is_better": True},
        {"key": "boost_clock_ghz", "column": "boost_clock_ghz", "label": "Boost Clock", "unit": "GHz", "higher_is_better": True},
        {"key": "tdp_w", "column": "tdp_w", "label": "TDP", "unit": "W", "higher_is_better": False},
    ],
    "pc:gpu": [
        {"key": "price", "column": "price_inr", "label": "Price", "unit": "Rs", "higher_is_better": False, "source": "product"},
        {"key": "vram_gb", "column": "vram_gb", "label": "VRAM", "unit": "GB", "higher_is_better": True},
        {"key": "perf_1080p", "column": "perf_1080p", "label": "1080p FPS", "unit": "FPS", "higher_is_better": True},
        {"key": "perf_1440p", "column": "perf_1440p", "label": "1440p FPS", "unit": "FPS", "higher_is_better": True},
        {"key": "perf_4k", "column": "perf_4k", "label": "4K FPS", "unit": "FPS", "higher_is_better": True},
        {"key": "tdp_w", "column": "tdp_w", "label": "TDP", "unit": "W", "higher_is_better": False},
    ],
    "pc:motherboard": [
        {"key": "price", "column": "price_inr", "label": "Price", "unit": "Rs", "higher_is_better": False, "source": "product"},
        {"key": "ram_slots", "column": "ram_slots", "label": "RAM Slots", "unit": "", "higher_is_better": True},
        {"key": "max_ram_gb", "column": "max_ram_gb", "label": "Max RAM", "unit": "GB", "higher_is_better": True},
    ],
    "pc:ram": [
        {"key": "price", "column": "price_inr", "label": "Price", "unit": "Rs", "higher_is_better": False, "source": "product"},
        {"key": "capacity_gb", "column": "capacity_gb", "label": "Capacity", "unit": "GB", "higher_is_better": True},
        {"key": "speed_mhz", "column": "speed_mhz", "label": "Speed", "unit": "MHz", "higher_is_better": True},
    ],
    "pc:storage": [
        {"key": "price", "column": "price_inr", "label": "Price", "unit": "Rs", "higher_is_better": False, "source": "product"},
        {"key": "capacity_gb", "column": "capacity_gb", "label": "Capacity", "unit": "GB", "higher_is_better": True},
        {"key": "read_mbps", "column": "read_mbps", "label": "Read", "unit": "MB/s", "higher_is_better": True},
        {"key": "write_mbps", "column": "write_mbps", "label": "Write", "unit": "MB/s", "higher_is_better": True},
    ],
    "pc:psu": [
        {"key": "price", "column": "price_inr", "label": "Price", "unit": "Rs", "higher_is_better": False, "source": "product"},
        {"key": "wattage", "column": "wattage", "label": "Wattage", "unit": "W", "higher_is_better": True},
    ],
    "pc:case": [
        {"key": "price", "column": "price_inr", "label": "Price", "unit": "Rs", "higher_is_better": False, "source": "product"},
        {"key": "max_gpu_length_mm", "column": "max_gpu_length_mm", "label": "Max GPU Length", "unit": "mm", "higher_is_better": True},
        {"key": "max_cooler_height_mm", "column": "max_cooler_height_mm", "label": "Max Cooler Height", "unit": "mm", "higher_is_better": True},
    ],
    "pc:cooler": [
        {"key": "price", "column": "price_inr", "label": "Price", "unit": "Rs", "higher_is_better": False, "source": "product"},
        {"key": "tdp_rating_w", "column": "tdp_rating_w", "label": "TDP Rating", "unit": "W", "higher_is_better": True},
        {"key": "height_mm", "column": "height_mm", "label": "Height", "unit": "mm", "higher_is_better": False},
    ],
}


def _to_float(v: Any) -> float | None:
    if v is None:
        return None
    if isinstance(v, bool):
        return 1.0 if v else 0.0
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _normalize(value: float, mn: float, mx: float, higher_is_better: bool) -> float:
    if mx <= mn:
        return 100.0
    pct = (value - mn) / (mx - mn)
    if not higher_is_better:
        pct = 1.0 - pct
    return round(pct * 100.0, 2)


def _load_product(db: Session, pid: int) -> Product:
    p = db.scalar(select(Product).where(Product.id == pid))
    if not p:
        raise BadRequestError(f"Product id {pid} not found")
    return p


def _load_spec(db: Session, product: Product, component_type: str | None) -> tuple[dict, str]:
    cat = db.scalar(select(ProductCategory).where(ProductCategory.id == product.category_id))
    if not cat:
        return {}, ""
    slug = cat.slug

    if slug == "pc":
        comp = db.scalar(select(PCComponent).where(PCComponent.product_id == product.id))
        if not comp:
            return {}, "pc:unknown"
        ctype = component_type or comp.component_type
        table = SPEC_TABLE_BY_PC_TYPE.get(ctype)
        if not table:
            return {}, f"pc:{ctype}"
        spec = db.scalar(select(table).where(table.pc_component_id == comp.id))
        if not spec:
            return {}, f"pc:{ctype}"
        spec_dict = {c.name: getattr(spec, c.name) for c in spec.__table__.columns}
        spec_dict["component_type"] = comp.component_type
        spec_dict["performance_score"] = float(comp.performance_score) if comp.performance_score is not None else None
        spec_dict["tdp_w"] = comp.tdp_w if comp.tdp_w is not None else spec_dict.get("tdp_w")
        return spec_dict, f"pc:{ctype}"

    table = SPEC_TABLE_BY_SLUG.get(slug)
    if not table:
        return {}, slug
    spec = db.scalar(select(table).where(table.product_id == product.id))
    if not spec:
        return {}, slug
    return {c.name: getattr(spec, c.name) for c in spec.__table__.columns}, slug


def _resolve_metric_value(cfg: dict[str, Any], product: Product, spec: dict) -> Any:
    if cfg.get("source") == "product":
        return getattr(product, cfg["column"], None)
    return spec.get(cfg["column"])


class CompareEngine:
    def compare(self, db: Session, product_ids: list[int], component_type: str | None = None) -> dict[str, Any]:
        if len(set(product_ids)) != len(product_ids):
            raise BadRequestError("Duplicate product ids in request")

        products = [_load_product(db, pid) for pid in product_ids]

        cats: dict[int, str] = {}
        cat_names: dict[int, str] = {}
        for p in products:
            c = db.scalar(select(ProductCategory).where(ProductCategory.id == p.category_id))
            if not c:
                raise BadRequestError(f"Product {p.id} has no category")
            cats[p.id] = c.slug
            cat_names[p.id] = c.display_name

        unique_cats = set(cats.values())
        if len(unique_cats) > 1:
            raise BadRequestError(
                "Products must be from the same category to be compared.",
                details=[{"categories": sorted(unique_cats)}],
            )
        slug = next(iter(unique_cats))

        specs: dict[int, dict] = {}
        effective_keys: set[str] = set()
        for p in products:
            spec_dict, eff_key = _load_spec(db, p, component_type)
            specs[p.id] = spec_dict
            effective_keys.add(eff_key)

        if len(effective_keys) > 1:
            raise BadRequestError(
                "PC components must be of the same component_type to compare.",
                details=[{"component_types": sorted(effective_keys)}],
            )
        effective_key = next(iter(effective_keys))

        configs = METRIC_CONFIGS.get(effective_key) or METRIC_CONFIGS.get(slug)
        if not configs:
            raise BadRequestError(f"No comparison metrics defined for '{effective_key}'.")

        rows: list[dict[str, Any]] = []
        per_product_sum: dict[int, float] = {p.id: 0.0 for p in products}
        per_product_count: dict[int, int] = {p.id: 0 for p in products}

        for cfg in configs:
            raws: dict[int, Any] = {
                p.id: _resolve_metric_value(cfg, p, specs[p.id]) for p in products
            }
            numeric: dict[int, float] = {}
            for pid, v in raws.items():
                f = _to_float(v)
                if f is not None:
                    numeric[pid] = f

            comparable = len(numeric) == len(products)
            values_out: list[dict[str, Any]] = []

            if not numeric:
                for p in products:
                    values_out.append({
                        "product_id": p.id, "raw": raws[p.id], "normalized": None,
                        "is_best": False, "is_worst": False, "delta_from_best": None,
                        "note": "metric missing for all products",
                    })
                rows.append({
                    "key": cfg["key"], "label": cfg["label"], "unit": cfg.get("unit"),
                    "higher_is_better": cfg["higher_is_better"],
                    "values": values_out, "bounds": None, "comparable": False,
                })
                continue

            mn = min(numeric.values())
            mx = max(numeric.values())
            higher_is_better = cfg["higher_is_better"]
            best_raw = mx if higher_is_better else mn

            for p in products:
                raw = raws[p.id]
                if p.id not in numeric:
                    values_out.append({
                        "product_id": p.id, "raw": raw, "normalized": None,
                        "is_best": False, "is_worst": False, "delta_from_best": None,
                        "note": "metric not present for this product",
                    })
                    continue

                val = numeric[p.id]
                norm = _normalize(val, mn, mx, higher_is_better)
                is_best = (val == best_raw)
                is_worst = (val == mn and higher_is_better) or (val == mx and not higher_is_better)
                delta = round(val - best_raw, 4)
                values_out.append({
                    "product_id": p.id, "raw": raw, "normalized": norm,
                    "is_best": bool(is_best), "is_worst": bool(is_worst) and not is_best,
                    "delta_from_best": delta, "note": None,
                })
                per_product_sum[p.id] += norm
                per_product_count[p.id] += 1

            rows.append({
                "key": cfg["key"], "label": cfg["label"], "unit": cfg.get("unit"),
                "higher_is_better": higher_is_better,
                "values": values_out,
                "bounds": {"min": mn, "max": mx},
                "comparable": comparable,
            })

        overall: list[dict[str, Any]] = []
        for p in products:
            n = per_product_count[p.id]
            score = round(per_product_sum[p.id] / n, 2) if n > 0 else 0.0
            overall.append({"product_id": p.id, "normalized_score": score, "is_best": False})
        if overall:
            best_score = max(o["normalized_score"] for o in overall)
            for o in overall:
                o["is_best"] = (o["normalized_score"] == best_score)

        compared_products = [
            {
                "product_id": p.id, "category_slug": slug, "category_name": cat_names[p.id],
                "brand": p.brand, "model": p.model, "price_inr": p.price_inr,
            }
            for p in products
        ]

        return {
            "category_slug": slug,
            "category_name": cat_names[products[0].id],
            "products": compared_products,
            "rows": rows,
            "overall": overall,
            "meta": {
                "effective_key": effective_key,
                "metrics_compared": len(rows),
                "normalization": "min-max across the selected set only",
                "note": "Scores are normalized to the min/max of the products you selected - they do not reflect a global or scientific scale.",
            },
        }


engine = CompareEngine()
