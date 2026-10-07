from sqlalchemy import ForeignKey, Index, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

# ---------- PC component spec tables ----------

class CPU(Base):
    __tablename__ = "cpus"
    id: Mapped[int] = mapped_column(primary_key=True)
    pc_component_id: Mapped[int] = mapped_column(
        ForeignKey("pc_components.id", ondelete="CASCADE"), unique=True, index=True
    )
    socket: Mapped[str] = mapped_column(String(20), index=True)
    cores: Mapped[int]
    threads: Mapped[int]
    base_clock_ghz: Mapped[float] = mapped_column(Numeric(4, 2))
    boost_clock_ghz: Mapped[float] = mapped_column(Numeric(4, 2))
    tdp_w: Mapped[int]


class GPU(Base):
    __tablename__ = "gpus"
    id: Mapped[int] = mapped_column(primary_key=True)
    pc_component_id: Mapped[int] = mapped_column(
        ForeignKey("pc_components.id", ondelete="CASCADE"), unique=True, index=True
    )
    vram_gb: Mapped[int]
    length_mm: Mapped[int]
    tdp_w: Mapped[int]
    recommended_psu_w: Mapped[int]
    perf_1080p: Mapped[float] = mapped_column(Numeric(5, 2))
    perf_1440p: Mapped[float] = mapped_column(Numeric(5, 2))
    perf_4k: Mapped[float] = mapped_column(Numeric(5, 2))


class Motherboard(Base):
    __tablename__ = "motherboards"
    id: Mapped[int] = mapped_column(primary_key=True)
    pc_component_id: Mapped[int] = mapped_column(
        ForeignKey("pc_components.id", ondelete="CASCADE"), unique=True, index=True
    )
    socket: Mapped[str] = mapped_column(String(20), index=True)
    chipset: Mapped[str] = mapped_column(String(40))
    form_factor: Mapped[str] = mapped_column(String(20))
    ram_generation: Mapped[str] = mapped_column(String(10))
    ram_slots: Mapped[int]
    max_ram_gb: Mapped[int]


class RAMKit(Base):
    __tablename__ = "ram_kits"
    id: Mapped[int] = mapped_column(primary_key=True)
    pc_component_id: Mapped[int] = mapped_column(
        ForeignKey("pc_components.id", ondelete="CASCADE"), unique=True, index=True
    )
    generation: Mapped[str] = mapped_column(String(10), index=True)
    capacity_gb: Mapped[int]
    speed_mhz: Mapped[int]
    modules: Mapped[int]


class StorageDevice(Base):
    __tablename__ = "storage_devices"
    id: Mapped[int] = mapped_column(primary_key=True)
    pc_component_id: Mapped[int] = mapped_column(
        ForeignKey("pc_components.id", ondelete="CASCADE"), unique=True, index=True
    )
    interface: Mapped[str] = mapped_column(String(20))
    capacity_gb: Mapped[int]
    read_mbps: Mapped[int | None]
    write_mbps: Mapped[int | None]


class PSU(Base):
    __tablename__ = "psus"
    id: Mapped[int] = mapped_column(primary_key=True)
    pc_component_id: Mapped[int] = mapped_column(
        ForeignKey("pc_components.id", ondelete="CASCADE"), unique=True, index=True
    )
    wattage: Mapped[int]
    efficiency: Mapped[str] = mapped_column(String(20))
    modular: Mapped[str] = mapped_column(String(20))
    connectors_json: Mapped[str | None] = mapped_column(Text)


class Case(Base):
    __tablename__ = "cases"
    id: Mapped[int] = mapped_column(primary_key=True)
    pc_component_id: Mapped[int] = mapped_column(
        ForeignKey("pc_components.id", ondelete="CASCADE"), unique=True, index=True
    )
    form_factor_support: Mapped[str] = mapped_column(String(60))
    max_gpu_length_mm: Mapped[int]
    max_cooler_height_mm: Mapped[int]


class Cooler(Base):
    __tablename__ = "coolers"
    id: Mapped[int] = mapped_column(primary_key=True)
    pc_component_id: Mapped[int] = mapped_column(
        ForeignKey("pc_components.id", ondelete="CASCADE"), unique=True, index=True
    )
    type: Mapped[str] = mapped_column(String(20))
    socket_support: Mapped[str] = mapped_column(String(120))
    height_mm: Mapped[int | None]
    tdp_rating_w: Mapped[int]


# ---------- Consumer electronics spec tables ----------

class Smartphone(Base):
    __tablename__ = "smartphones"
    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), unique=True, index=True
    )
    soc: Mapped[str] = mapped_column(String(60))
    ram_gb: Mapped[int]
    storage_gb: Mapped[int]
    display_in: Mapped[float] = mapped_column(Numeric(4, 2))
    resolution: Mapped[str] = mapped_column(String(20))
    refresh_hz: Mapped[int]
    battery_mah: Mapped[int]
    charging_w: Mapped[int]
    rear_cam_mp: Mapped[int]
    front_cam_mp: Mapped[int]
    has_5g: Mapped[bool]
    os: Mapped[str] = mapped_column(String(30))
    weight_g: Mapped[int]
    ip_rating: Mapped[str | None] = mapped_column(String(20))
    scores_json: Mapped[str | None] = mapped_column(Text)


class Monitor(Base):
    __tablename__ = "monitors"
    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), unique=True, index=True
    )
    size_in: Mapped[float] = mapped_column(Numeric(4, 1))
    resolution: Mapped[str] = mapped_column(String(20), index=True)
    panel: Mapped[str] = mapped_column(String(20))
    refresh_hz: Mapped[int]
    response_ms: Mapped[float] = mapped_column(Numeric(4, 2))
    brightness_nits: Mapped[int]
    hdr: Mapped[str | None] = mapped_column(String(40))
    srgb_pct: Mapped[float | None] = mapped_column(Numeric(5, 1))
    dci_p3_pct: Mapped[float | None] = mapped_column(Numeric(5, 1))
    adaptive_sync: Mapped[str | None] = mapped_column(String(40))
    ports_json: Mapped[str | None] = mapped_column(Text)
    scores_json: Mapped[str | None] = mapped_column(Text)


class Headphone(Base):
    __tablename__ = "headphones"
    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), unique=True, index=True
    )
    connection: Mapped[str] = mapped_column(String(20))
    driver_mm: Mapped[float | None] = mapped_column(Numeric(4, 1))
    has_anc: Mapped[bool]
    battery_h: Mapped[int | None]
    codec: Mapped[str | None] = mapped_column(String(80))
    latency_ms: Mapped[int | None]
    mic_quality: Mapped[int | None]
    weight_g: Mapped[int | None]
    freq_response: Mapped[str | None] = mapped_column(String(60))
    scores_json: Mapped[str | None] = mapped_column(Text)


class Speaker(Base):
    __tablename__ = "speakers"
    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), unique=True, index=True
    )
    type: Mapped[str] = mapped_column(String(30))
    channels: Mapped[str | None] = mapped_column(String(10))
    output_w: Mapped[int | None]
    freq_response: Mapped[str | None] = mapped_column(String(60))
    bluetooth: Mapped[bool]
    wifi: Mapped[bool]
    aux: Mapped[bool]
    optical: Mapped[bool]
    hdmi_arc: Mapped[bool]
    has_subwoofer: Mapped[bool]
    room_size: Mapped[str | None] = mapped_column(String(20))
    scores_json: Mapped[str | None] = mapped_column(Text)


class TV(Base):
    __tablename__ = "tvs"
    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), unique=True, index=True
    )
    size_in: Mapped[float] = mapped_column(Numeric(4, 1))
    resolution: Mapped[str] = mapped_column(String(20))
    panel: Mapped[str] = mapped_column(String(20))
    refresh_hz: Mapped[int]
    brightness_nits: Mapped[int | None]
    hdr_formats: Mapped[str | None] = mapped_column(String(80))
    hdmi_2_1: Mapped[bool]
    vrr: Mapped[bool]
    allm: Mapped[bool]
    dolby_vision: Mapped[bool]
    dolby_atmos: Mapped[bool]
    smart_os: Mapped[str | None] = mapped_column(String(30))
    scores_json: Mapped[str | None] = mapped_column(Text)
