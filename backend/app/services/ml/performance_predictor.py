"""
Gated ML performance predictor.

Refuses to train unless the benchmark dataset passes explicit gates:
    1. min_samples     >= 100 benchmark rows
    2. real_source     at least one source other than 'illustrative'
    3. min_resolutions >= 2 distinct resolutions

On the current seed data (8 rows, all source='illustrative'), no model is
trained and no metrics are reported. This is intentional. Metrics are
computed only from a real train/test split once the gates pass.
"""
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sqlalchemy import distinct, func, select
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.models import Benchmark, CPU, GPU

logger = logging.getLogger(__name__)

ARTIFACT_DIR = Path(__file__).resolve().parents[3] / "artifacts"
ARTIFACT_PATH = ARTIFACT_DIR / "performance_rf.joblib"
METRICS_PATH = ARTIFACT_DIR / "performance_rf_metrics.json"

MIN_SAMPLES = 100
MIN_RESOLUTIONS = 2
ILLUSTRATIVE = "illustrative"

FEATURE_COLS = [
    "cpu_cores", "cpu_threads", "cpu_boost_ghz", "cpu_tdp",
    "gpu_vram_gb", "gpu_perf_1080p", "gpu_perf_1440p", "gpu_perf_4k", "gpu_tdp",
    "ram_gb", "ram_speed_mhz", "storage_read_mbps",
]


def _require_sklearn():
    try:
        import joblib
        import numpy as np
        import pandas as pd
        from sklearn.ensemble import RandomForestRegressor
        from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
        from sklearn.model_selection import KFold, cross_val_score, train_test_split
    except ImportError as exc:
        raise AppError(
            "ML dependencies are not installed. Run `pip install -r requirements.txt`.",
            code="ML_DEPS_MISSING",
        ) from exc
    return {
        "joblib": joblib, "np": np, "pd": pd,
        "RF": RandomForestRegressor,
        "mae": mean_absolute_error,
        "mse": mean_squared_error,
        "r2": r2_score,
        "KFold": KFold,
        "cv": cross_val_score,
        "split": train_test_split,
    }


class PerformancePredictor:
    def __init__(self) -> None:
        self.artifact_path = ARTIFACT_PATH
        self.metrics_path = METRICS_PATH

    # ------------------------------------------------------------ status

    def status(self, db: Session) -> dict[str, Any]:
        total = int(db.scalar(select(func.count(Benchmark.id))) or 0)
        sources = list(db.scalars(select(distinct(Benchmark.source)).where(Benchmark.source.is_not(None))))
        resolutions = list(db.scalars(select(distinct(Benchmark.resolution))))

        real_sources = [s for s in sources if s and s.strip().lower() != ILLUSTRATIVE]

        gates = {
            "min_samples": {
                "required": f">= {MIN_SAMPLES} benchmark rows",
                "actual": total,
                "passed": total >= MIN_SAMPLES,
            },
            "real_source": {
                "required": "at least 1 non-illustrative source",
                "actual": real_sources or sources,
                "passed": len(real_sources) > 0,
            },
            "min_resolutions": {
                "required": f">= {MIN_RESOLUTIONS} distinct resolutions",
                "actual": resolutions,
                "passed": len(resolutions) >= MIN_RESOLUTIONS,
            },
        }
        ready = all(g["passed"] for g in gates.values())

        failing = [name for name, g in gates.items() if not g["passed"]]
        if ready:
            reason = "Benchmark dataset passes all gates."
        else:
            reason = (
                "ML training is disabled on the current dataset. "
                f"Failing gate(s): {', '.join(failing)}. "
                "This is intentional - no model is trained or reported until "
                "real permitted benchmark data is loaded."
            )

        model_present = self.artifact_path.exists()
        model_metrics = self._load_metrics() if model_present else None

        return {
            "ready": ready,
            "reason": reason,
            "samples": total,
            "distinct_sources": sources,
            "distinct_resolutions": resolutions,
            "gates": gates,
            "model_path": str(self.artifact_path),
            "model_present": model_present,
            "model_metrics": model_metrics,
        }

    # ------------------------------------------------------------- train

    def train(self, db: Session) -> dict[str, Any]:
        status = self.status(db)
        if not status["ready"]:
            return {
                "trained": False,
                "reason": status["reason"],
                "samples_used": 0,
                "feature_importances": None,
                "metrics": None,
                "model_path": status["model_path"],
                "gates": status["gates"],
            }

        sk = _require_sklearn()
        df = self._build_dataframe(db, sk["pd"])
        if df.empty or len(df) < MIN_SAMPLES:
            return {
                "trained": False,
                "reason": "Insufficient joined rows after feature extraction.",
                "samples_used": int(len(df)),
                "feature_importances": None,
                "metrics": None,
                "model_path": status["model_path"],
                "gates": status["gates"],
            }

        X = df[FEATURE_COLS].astype(float).values
        y = df["fps"].astype(float).values

        X_train, X_test, y_train, y_test = sk["split"](X, y, test_size=0.2, random_state=42)

        model = sk["RF"](n_estimators=300, random_state=42, n_jobs=-1)
        model.fit(X_train, y_train)
        preds = model.predict(X_test)

        mae = float(sk["mae"](y_test, preds))
        rmse = float(sk["mse"](y_test, preds) ** 0.5)
        r2 = float(sk["r2"](y_test, preds))

        cv = sk["cv"](
            model, X, y,
            cv=sk["KFold"](n_splits=5, shuffle=True, random_state=42),
            scoring="r2",
        )
        cv_mean = float(cv.mean())
        cv_std = float(cv.std())

        importances = {
            name: float(imp) for name, imp in zip(FEATURE_COLS, model.feature_importances_)
        }

        self.artifact_path.parent.mkdir(parents=True, exist_ok=True)
        sk["joblib"].dump(model, self.artifact_path)

        metrics = {
            "mae": round(mae, 4),
            "rmse": round(rmse, 4),
            "r2": round(r2, 4),
            "cv_r2_mean": round(cv_mean, 4),
            "cv_r2_std": round(cv_std, 4),
            "n_train": int(len(X_train)),
            "n_test": int(len(X_test)),
            "n_total": int(len(X)),
            "features": FEATURE_COLS,
            "trained_at": datetime.now(timezone.utc).isoformat(),
        }
        self.metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

        return {
            "trained": True,
            "reason": "Model trained and evaluated on a real train/test split.",
            "samples_used": int(len(X)),
            "feature_importances": {k: round(v, 4) for k, v in importances.items()},
            "metrics": metrics,
            "model_path": str(self.artifact_path),
            "gates": status["gates"],
        }

    # ------------------------------------------------------------ predict

    def predict(
        self,
        db: Session,
        component_ids: list[int],
        resolution: str,
    ) -> dict[str, Any]:
        status = self.status(db)
        if not status["ready"]:
            return {
                "available": False,
                "reason": status["reason"],
                "predicted_fps": None,
                "resolution": resolution,
                "method": "ml_random_forest",
                "metrics_at_train_time": None,
            }
        if not self.artifact_path.exists():
            return {
                "available": False,
                "reason": "No trained model artifact present. Call /ml/train first.",
                "predicted_fps": None,
                "resolution": resolution,
                "method": "ml_random_forest",
                "metrics_at_train_time": None,
            }

        sk = _require_sklearn()
        model = sk["joblib"].load(self.artifact_path)
        features = self._features_for_build(db, component_ids, resolution)
        if features is None:
            return {
                "available": False,
                "reason": "Build is missing one or more required components for prediction.",
                "predicted_fps": None,
                "resolution": resolution,
                "method": "ml_random_forest",
                "metrics_at_train_time": self._load_metrics(),
            }
        x = sk["np"].array([[features[c] for c in FEATURE_COLS]])
        pred = float(model.predict(x)[0])
        return {
            "available": True,
            "reason": None,
            "predicted_fps": round(pred, 2),
            "resolution": resolution,
            "method": "ml_random_forest",
            "metrics_at_train_time": self._load_metrics(),
        }

    # ------------------------------------------------------------ internal

    def _load_metrics(self) -> dict[str, Any] | None:
        if not self.metrics_path.exists():
            return None
        try:
            return json.loads(self.metrics_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None

    def _build_dataframe(self, db: Session, pd):
        rows = db.execute(
            select(
                Benchmark.resolution, Benchmark.fps, Benchmark.source,
                CPU.cores, CPU.threads, CPU.boost_clock_ghz, CPU.tdp_w.label("cpu_tdp"),
                GPU.vram_gb, GPU.perf_1080p, GPU.perf_1440p, GPU.perf_4k, GPU.tdp_w.label("gpu_tdp"),
            )
            .join(CPU, Benchmark.cpu_id == CPU.id)
            .join(GPU, Benchmark.gpu_id == GPU.id)
        ).all()

        ram_gb = 32
        ram_speed_mhz = 6000
        storage_read_mbps = 7000

        records = []
        for r in rows:
            records.append({
                "resolution": r.resolution,
                "fps": float(r.fps),
                "source": r.source,
                "cpu_cores": float(r.cores),
                "cpu_threads": float(r.threads),
                "cpu_boost_ghz": float(r.boost_clock_ghz),
                "cpu_tdp": float(r.cpu_tdp or 0),
                "gpu_vram_gb": float(r.vram_gb),
                "gpu_perf_1080p": float(r.perf_1080p),
                "gpu_perf_1440p": float(r.perf_1440p),
                "gpu_perf_4k": float(r.perf_4k),
                "gpu_tdp": float(r.gpu_tdp or 0),
                "ram_gb": float(ram_gb),
                "ram_speed_mhz": float(ram_speed_mhz),
                "storage_read_mbps": float(storage_read_mbps),
            })
        return pd.DataFrame(records)

    def _features_for_build(
        self,
        db: Session,
        component_ids: list[int],
        resolution: str,
    ) -> dict[str, float] | None:
        from app.services.pc_loader import load_build_parts

        try:
            parts = load_build_parts(db, component_ids)
        except AppError:
            return None
        if not all(k in parts for k in ("cpu", "gpu", "ram", "storage")):
            return None

        cpu = parts["cpu"].spec
        gpu = parts["gpu"].spec
        ram = parts["ram"].spec
        storage = parts["storage"].spec

        return {
            "cpu_cores": float(cpu.get("cores") or 0),
            "cpu_threads": float(cpu.get("threads") or 0),
            "cpu_boost_ghz": float(cpu.get("boost_clock_ghz") or 0),
            "cpu_tdp": float(parts["cpu"].tdp_w or 0),
            "gpu_vram_gb": float(gpu.get("vram_gb") or 0),
            "gpu_perf_1080p": float(gpu.get("perf_1080p") or 0),
            "gpu_perf_1440p": float(gpu.get("perf_1440p") or 0),
            "gpu_perf_4k": float(gpu.get("perf_4k") or 0),
            "gpu_tdp": float(parts["gpu"].tdp_w or 0),
            "ram_gb": float(ram.get("capacity_gb") or 0),
            "ram_speed_mhz": float(ram.get("speed_mhz") or 0),
            "storage_read_mbps": float(storage.get("read_mbps") or 0),
        }


predictor = PerformancePredictor()
