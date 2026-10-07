from sqlalchemy import ForeignKey, Index, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Benchmark(Base):
    __tablename__ = "benchmarks"
    __table_args__ = (
        Index("ix_benchmarks_cpu_gpu_res", "cpu_id", "gpu_id", "resolution"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    cpu_id: Mapped[int] = mapped_column(ForeignKey("cpus.id", ondelete="CASCADE"))
    gpu_id: Mapped[int] = mapped_column(ForeignKey("gpus.id", ondelete="CASCADE"))
    resolution: Mapped[str] = mapped_column(String(10))
    game: Mapped[str] = mapped_column(String(80))
    fps: Mapped[float] = mapped_column(Numeric(6, 2))
    source: Mapped[str | None] = mapped_column(String(120))
