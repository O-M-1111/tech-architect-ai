"""
Deterministic PC bottleneck analyzer.

Not ML. Not LLM. Not a scientific benchmark. The verdict is a heuristic:

    1. GPU:CPU ratio vs a per-workload expected ratio
    2. RAM capacity vs a per-workload minimum
    3. Storage class (NVMe / SATA / HDD)

Precedence when multiple checks flag:
    Memory Limited > CPU/GPU Limited > Storage Limited > Balanced

The response always includes a `notes` array that repeats this disclaimer
and lists the exact expected ratio used.
"""
from typing import Any

from sqlalchemy.orm import Session

from app.services.pc_loader import LoadedPart, load_build_parts


WORKLOAD_PROFILES: dict[str, dict[str, Any]] = {
    "gaming":        {"expected_ratio": 1.2, "min_ram_gb": 16, "resolution_sensitive": True},
    "streaming":     {"expected_ratio": 1.0, "min_ram_gb": 16, "resolution_sensitive": True},
    "ai/ml":         {"expected_ratio": 1.4, "min_ram_gb": 32, "resolution_sensitive": False},
    "video editing": {"expected_ratio": 1.0, "min_ram_gb": 32, "resolution_sensitive": False},
    "programming":   {"expected_ratio": 0.6, "min_ram_gb": 16, "resolution_sensitive": False},
    "office":        {"expected_ratio": 0.4, "min_ram_gb": 8,  "resolution_sensitive": False},
    "general":       {"expected_ratio": 1.0, "min_ram_gb": 16, "resolution_sensitive": False},
}
DEFAULT_PROFILE_KEY = "general"

BALANCED_TOLERANCE = 0.25
MAJOR_TOLERANCE = 0.50

RESOLUTION_KEYS = {
    "1080p": "perf_1080p",
    "1440p": "perf_1440p",
    "4k":    "perf_4k",
}

HDD_INTERFACES = {"hdd", "sata-hdd", "hard drive", "mechanical"}
SATA_INTERFACES = {"sata", "sata-ssd", "sata iii"}


def _cpu_score(part: LoadedPart) -> float:
    cores = float(part.spec.get("cores") or 4)
    threads = float(part.spec.get("threads") or 4)
    boost = float(part.spec.get("boost_clock_ghz") or 4.0)
    return max(0.0, min(100.0, 30.0 + cores * 3.5 + threads * 1.0 + (boost - 4.0) * 5.0))


def _gpu_score(part: LoadedPart, resolution: str) -> float:
    key = RESOLUTION_KEYS.get(resolution.strip().lower(), "perf_1440p")
    raw = float(part.spec.get(key) or 0.0)
    return max(0.0, min(100.0, raw))


def _ram_score(part: LoadedPart) -> float:
    cap = float(part.spec.get("capacity_gb") or 16)
    speed = float(part.spec.get("speed_mhz") or 4800)
    return max(0.0, min(100.0, 30.0 + cap * 0.6 + (speed - 4000) / 60.0))


def _storage_score(part: LoadedPart) -> float:
    read = float(part.spec.get("read_mbps") or 500)
    return max(0.0, min(100.0, 40.0 + read / 100.0))


def _is_hdd(part: LoadedPart) -> bool:
    iface = str(part.spec.get("interface") or "").lower()
    return iface in HDD_INTERFACES


def _is_sata_ssd(part: LoadedPart) -> bool:
    iface = str(part.spec.get("interface") or "").lower()
    return iface in SATA_INTERFACES


def _pick_profile(primary_usage: list[str]) -> tuple[str, dict[str, Any]]:
    for u in primary_usage:
        key = u.strip().lower()
        if key in WORKLOAD_PROFILES:
            return key, WORKLOAD_PROFILES[key]
    return DEFAULT_PROFILE_KEY, WORKLOAD_PROFILES[DEFAULT_PROFILE_KEY]


def _cpu_gpu_verdict(
    gpu_score: float,
    cpu_score: float,
    expected_ratio: float,
) -> tuple[str, str, float, float]:
    if cpu_score <= 0:
        return "Potential Bottleneck", "minor", 0.0, 0.0

    actual = gpu_score / cpu_score
    deviation = (actual - expected_ratio) / expected_ratio

    if abs(deviation) <= BALANCED_TOLERANCE:
        return "Balanced", "none", actual, deviation * 100.0
    if abs(deviation) <= MAJOR_TOLERANCE:
        return "Potential Bottleneck", "minor", actual, deviation * 100.0
    if deviation > 0:
        return "CPU Limited", "major", actual, deviation * 100.0
    return "GPU Limited", "major", actual, deviation * 100.0


class BottleneckEngine:
    def analyze(
        self,
        db: Session,
        component_ids: list[int],
        resolution: str,
        primary_usage: list[str],
    ) -> dict[str, Any]:
        parts = load_build_parts(db, component_ids)

        workload_key, profile = _pick_profile(primary_usage)
        expected_ratio = float(profile["expected_ratio"])
        min_ram_gb = int(profile["min_ram_gb"])

        notes: list[str] = [
            "Verdict is a deterministic heuristic, not a scientific benchmark.",
            f"Expected GPU:CPU ratio for workload '{workload_key}' is {expected_ratio:.2f} "
            f"(hand-authored, +/-{int(BALANCED_TOLERANCE * 100)}% treated as Balanced).",
        ]

        factors: list[dict[str, Any]] = []
        cpu = parts.get("cpu")
        gpu = parts.get("gpu")
        ram = parts.get("ram")
        storage = parts.get("storage")

        cpu_score = _cpu_score(cpu) if cpu else None
        gpu_score = _gpu_score(gpu, resolution) if gpu else None
        ram_score = _ram_score(ram) if ram else None
        storage_score = _storage_score(storage) if storage else None

        if cpu:
            factors.append({
                "key": "cpu",
                "label": f"CPU - {cpu.brand} {cpu.model}",
                "score": round(cpu_score, 2),
                "reason": (
                    f"{cpu.spec.get('cores')}C/{cpu.spec.get('threads')}T "
                    f"@ {cpu.spec.get('boost_clock_ghz')}GHz boost"
                ),
            })
        if gpu:
            factors.append({
                "key": "gpu",
                "label": f"GPU - {gpu.brand} {gpu.model}",
                "score": round(gpu_score, 2),
                "reason": (
                    f"{int(gpu.spec.get(RESOLUTION_KEYS.get(resolution.lower(), 'perf_1440p')) or 0)} "
                    f"FPS class at {resolution.upper()}"
                ),
            })
        if ram:
            factors.append({
                "key": "ram",
                "label": f"Memory - {ram.brand} {ram.model}",
                "score": round(ram_score, 2),
                "reason": (
                    f"{ram.spec.get('capacity_gb')}GB @ {ram.spec.get('speed_mhz')}MHz "
                    f"(workload needs >= {min_ram_gb}GB)"
                ),
            })
        if storage:
            factors.append({
                "key": "storage",
                "label": f"Storage - {storage.brand} {storage.model}",
                "score": round(storage_score, 2),
                "reason": (
                    f"{storage.spec.get('interface')} "
                    f"({storage.spec.get('read_mbps') or '?'} MB/s read)"
                ),
            })

        if not cpu or not gpu:
            missing = [k for k, p in (("cpu", cpu), ("gpu", gpu)) if p is None]
            notes.append(
                f"Build is missing {missing}; a full bottleneck verdict cannot be given."
            )
            return {
                "verdict": "Potential Bottleneck",
                "severity": "minor",
                "summary": (
                    f"Insufficient data: build is missing {', '.join(missing)}. "
                    "Provide both a CPU and GPU to receive a full verdict."
                ),
                "resolution": resolution,
                "workload": workload_key,
                "gpu_score": round(gpu_score, 2) if gpu_score is not None else None,
                "cpu_score": round(cpu_score, 2) if cpu_score is not None else None,
                "gpu_cpu_ratio": None,
                "expected_ratio": expected_ratio,
                "deviation_pct": None,
                "factors": factors,
                "notes": notes,
            }

        ram_cap = int(ram.spec.get("capacity_gb") or 0) if ram else 0
        ram_below_min = ram_cap < min_ram_gb

        storage_is_hdd = _is_hdd(storage) if storage else False
        storage_is_sata = _is_sata_ssd(storage) if storage else False

        cpu_gpu_verdict, cpu_gpu_severity, actual_ratio, deviation_pct = _cpu_gpu_verdict(
            gpu_score=gpu_score,
            cpu_score=cpu_score,
            expected_ratio=expected_ratio,
        )

        if ram_below_min:
            verdict = "Memory Limited"
            severity = "major"
            summary = (
                f"Your {ram_cap}GB RAM is below the recommended {min_ram_gb}GB "
                f"minimum for '{workload_key}'. Upgrade RAM before other components."
            )
        elif cpu_gpu_verdict in {"CPU Limited", "GPU Limited"}:
            verdict = cpu_gpu_verdict
            severity = cpu_gpu_severity
            if verdict == "CPU Limited":
                summary = (
                    f"GPU score {gpu_score:.0f} vs CPU score {cpu_score:.0f} "
                    f"(ratio {actual_ratio:.2f}, expected {expected_ratio:.2f}). "
                    "The GPU will run below its potential in CPU-heavy workloads. "
                    "Consider a stronger CPU."
                )
            else:
                summary = (
                    f"GPU score {gpu_score:.0f} vs CPU score {cpu_score:.0f} "
                    f"(ratio {actual_ratio:.2f}, expected {expected_ratio:.2f}). "
                    "The CPU will be underutilized; you could get similar performance "
                    "with a lower-tier CPU or upgrade the GPU."
                )
        elif cpu_gpu_verdict == "Potential Bottleneck":
            verdict = "Potential Bottleneck"
            severity = "minor"
            direction = "CPU" if actual_ratio > expected_ratio else "GPU"
            summary = (
                f"Slight {direction} imbalance detected "
                f"(ratio {actual_ratio:.2f}, expected {expected_ratio:.2f}). "
                "Likely noticeable only in edge-case workloads."
            )
        elif storage_is_hdd:
            verdict = "Storage Limited"
            severity = "major"
            summary = (
                "Mechanical HDD detected. Game loads, boot times, and asset streaming "
                "will be significantly slower than on an NVMe SSD."
            )
        elif storage_is_sata:
            verdict = "Storage Limited"
            severity = "minor"
            summary = (
                "SATA SSD detected. Adequate, but an NVMe SSD would meaningfully "
                "improve load times and streaming."
            )
        else:
            verdict = "Balanced"
            severity = "none"
            summary = (
                f"CPU and GPU are well matched for '{workload_key}' at {resolution.upper()} "
                f"(ratio {actual_ratio:.2f}, expected {expected_ratio:.2f})."
            )

        if ram and not ram_below_min and workload_key in {"ai/ml", "video editing"} and ram_cap < 64:
            notes.append(
                f"AI/ML and video editing benefit from 64GB+ RAM; current {ram_cap}GB "
                "meets the minimum but is not generous."
            )

        return {
            "verdict": verdict,
            "severity": severity,
            "summary": summary,
            "resolution": resolution,
            "workload": workload_key,
            "gpu_score": round(gpu_score, 2),
            "cpu_score": round(cpu_score, 2),
            "gpu_cpu_ratio": round(actual_ratio, 3),
            "expected_ratio": expected_ratio,
            "deviation_pct": round(deviation_pct, 2),
            "factors": factors,
            "notes": notes,
        }


engine = BottleneckEngine()
