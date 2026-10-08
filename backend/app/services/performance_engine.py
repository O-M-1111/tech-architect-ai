"""
Deterministic performance scoring for a PC build.

Not ML. Uses the same composite formula as the optimizer so numbers agree
between engines.
"""
from typing import Any

from sqlalchemy.orm import Session

from app.services.optimization_engine import (
    DEFAULT_PERF_WEIGHTS,
    USAGE_PERF_WEIGHTS,
)
from app.services.pc_loader import LoadedPart, load_build_parts


LABELS = {
    "gpu": "GPU",
    "cpu": "CPU",
    "ram": "Memory",
    "storage": "Storage",
}


def tier_for(score: float) -> str:
    if score >= 90:
        return "Excellent"
    if score >= 80:
        return "Very Good"
    if score >= 70:
        return "Good"
    if score >= 60:
        return "Fair"
    return "Entry"


def _gpu_score(part: LoadedPart, resolution: str) -> tuple[float, str]:
    key = {
        "1080p": "perf_1080p",
        "1440p": "perf_1440p",
        "4k": "perf_4k",
    }.get(resolution.strip().lower(), "perf_1440p")
    fps = float(part.spec.get(key) or 0.0)
    return fps, f"{int(fps)} FPS class at {resolution.upper()}"


def _cpu_score(part: LoadedPart) -> tuple[float, str]:
    cores = float(part.spec.get("cores") or 4)
    threads = float(part.spec.get("threads") or 4)
    boost = float(part.spec.get("boost_clock_ghz") or 4.0)
    score = max(0.0, min(100.0, 30.0 + cores * 3.5 + threads * 1.0 + (boost - 4.0) * 5.0))
    return score, f"{int(cores)}C/{int(threads)}T @ {boost}GHz boost"


def _ram_score(part: LoadedPart) -> tuple[float, str]:
    cap = float(part.spec.get("capacity_gb") or 16)
    speed = float(part.spec.get("speed_mhz") or 4800)
    score = max(0.0, min(100.0, 30.0 + cap * 0.6 + (speed - 4000) / 60.0))
    return score, f"{int(cap)}GB @ {int(speed)}MHz"


def _storage_score(part: LoadedPart) -> tuple[float, str]:
    read = float(part.spec.get("read_mbps") or 500)
    score = max(0.0, min(100.0, 40.0 + read / 100.0))
    return score, f"{int(read)} MB/s sequential read"


def _weights_for(usages: list[str]) -> dict[str, float]:
    if not usages:
        return DEFAULT_PERF_WEIGHTS
    merged = {"gpu": 0.0, "cpu": 0.0, "ram": 0.0, "storage": 0.0}
    hits = 0
    for u in usages:
        w = USAGE_PERF_WEIGHTS.get(u.strip().lower())
        if w:
            for k, v in w.items():
                merged[k] += v
            hits += 1
    if hits == 0:
        return DEFAULT_PERF_WEIGHTS
    return {k: v / hits for k, v in merged.items()}


class PerformanceEngine:
    def estimate(
        self,
        db: Session,
        component_ids: list[int],
        resolution: str,
        primary_usage: list[str],
    ) -> dict[str, Any]:
        parts = load_build_parts(db, component_ids)

        missing = [k for k in ("gpu", "cpu", "ram", "storage") if k not in parts]
        if missing:
            return {
                "performance_score": 0.0,
                "tier": "Entry",
                "method": "heuristic",
                "resolution": resolution,
                "contributions": [],
                "note": f"Build is missing required components: {missing}",
            }

        weights = _weights_for(primary_usage)
        scores: dict[str, tuple[float, str]] = {
            "gpu": _gpu_score(parts["gpu"], resolution),
            "cpu": _cpu_score(parts["cpu"]),
            "ram": _ram_score(parts["ram"]),
            "storage": _storage_score(parts["storage"]),
        }

        contributions = []
        total = 0.0
        for key, w in weights.items():
            raw, reason = scores.get(key, (60.0, "Neutral"))
            weighted = round(raw * w, 2)
            total += weighted
            contributions.append({
                "key": key,
                "label": LABELS.get(key, key.upper()),
                "weight": round(w, 4),
                "raw": round(raw, 2),
                "weighted": weighted,
                "reason": reason,
            })
        contributions.sort(key=lambda c: c["weighted"], reverse=True)

        return {
            "performance_score": round(total, 2),
            "tier": tier_for(total),
            "method": "heuristic",
            "resolution": resolution,
            "contributions": contributions,
        }


engine = PerformanceEngine()
