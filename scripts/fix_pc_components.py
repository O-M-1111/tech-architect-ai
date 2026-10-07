"""
Regenerate data/raw/pc_components.csv with correct column alignment.

Uses Python's csv module so quoting and commas in fields
(like "AM5, AM4, LGA1700") are handled automatically.
"""
import csv
import os

HEADER = [
    "component_type", "brand", "model", "price_inr", "tdp_w", "performance_score",
    "socket", "cores", "threads", "base_clock_ghz", "boost_clock_ghz",
    "vram_gb", "length_mm", "recommended_psu_w", "perf_1080p", "perf_1440p", "perf_4k",
    "chipset", "form_factor", "ram_generation", "ram_slots", "max_ram_gb",
    "generation", "capacity_gb", "speed_mhz", "modules",
    "interface", "read_mbps", "write_mbps",
    "wattage", "efficiency", "modular", "connectors_json",
    "form_factor_support", "max_gpu_length_mm", "max_cooler_height_mm",
    "type", "socket_support", "height_mm", "tdp_rating_w", "source",
]


def row(**kwargs):
    return [str(kwargs.get(k, "")) for k in HEADER]


ROWS = [
    # CPUs
    row(component_type="cpu", brand="AMD", model="Ryzen 5 7600X",
        price_inr=20490, tdp_w=105, performance_score=88, socket="AM5",
        cores=6, threads=12, base_clock_ghz=4.7, boost_clock_ghz=5.3, source="seed"),
    row(component_type="cpu", brand="AMD", model="Ryzen 7 7800X3D",
        price_inr=36990, tdp_w=120, performance_score=95, socket="AM5",
        cores=8, threads=16, base_clock_ghz=4.2, boost_clock_ghz=5.0, source="seed"),
    row(component_type="cpu", brand="Intel", model="Core i5-13600K",
        price_inr=26990, tdp_w=125, performance_score=89, socket="LGA1700",
        cores=14, threads=20, base_clock_ghz=3.5, boost_clock_ghz=5.1, source="seed"),

    # GPUs
    row(component_type="gpu", brand="NVIDIA", model="RTX 4060 Ti",
        price_inr=35999, tdp_w=160, performance_score=84, vram_gb=8,
        length_mm=244, recommended_psu_w=550,
        perf_1080p=86, perf_1440p=68, perf_4k=42, source="seed"),
    row(component_type="gpu", brand="NVIDIA", model="RTX 4070",
        price_inr=54999, tdp_w=200, performance_score=91, vram_gb=12,
        length_mm=244, recommended_psu_w=650,
        perf_1080p=94, perf_1440p=80, perf_4k=55, source="seed"),
    row(component_type="gpu", brand="NVIDIA", model="RTX 4070 Ti",
        price_inr=79999, tdp_w=285, performance_score=94, vram_gb=12,
        length_mm=305, recommended_psu_w=750,
        perf_1080p=98, perf_1440p=88, perf_4k=68, source="seed"),

    # Motherboards
    row(component_type="motherboard", brand="MSI", model="B650M Gaming Plus WiFi",
        price_inr=15990, socket="AM5", chipset="B650", form_factor="M-ATX",
        ram_generation="DDR5", ram_slots=4, max_ram_gb=128, source="seed"),
    row(component_type="motherboard", brand="ASUS", model="PRIME Z790-P",
        price_inr=22990, socket="LGA1700", chipset="Z790", form_factor="ATX",
        ram_generation="DDR5", ram_slots=4, max_ram_gb=128, source="seed"),

    # RAM
    row(component_type="ram", brand="Corsair", model="Vengeance 32GB DDR5-6000",
        price_inr=8899, generation="DDR5", capacity_gb=32, speed_mhz=6000,
        modules=2, source="seed"),
    row(component_type="ram", brand="Corsair", model="Vengeance 16GB DDR5-5600",
        price_inr=5499, generation="DDR5", capacity_gb=16, speed_mhz=5600,
        modules=2, source="seed"),

    # Storage
    row(component_type="storage", brand="WD", model="Black SN850X 1TB",
        price_inr=8999, interface="NVMe", capacity_gb=1000,
        read_mbps=7300, write_mbps=6300, source="seed"),
    row(component_type="storage", brand="WD", model="Blue SN580 1TB",
        price_inr=5499, interface="NVMe", capacity_gb=1000,
        read_mbps=4150, write_mbps=4150, source="seed"),

    # PSUs
    row(component_type="psu", brand="DeepCool", model="PF650 650W",
        price_inr=5150, wattage=650, efficiency="80+ Bronze", modular="Semi",
        connectors_json='{"24pin":1,"8pin_cpu":1,"pcie_8pin":2}', source="seed"),
    row(component_type="psu", brand="Corsair", model="RM750e 750W",
        price_inr=8499, wattage=750, efficiency="80+ Gold", modular="Full",
        connectors_json='{"24pin":1,"8pin_cpu":2,"pcie_8pin":4}', source="seed"),

    # Cases
    row(component_type="case", brand="Ant Esports", model="ICE-320",
        price_inr=4200, form_factor_support="ATX/M-ATX/Mini-ITX",
        max_gpu_length_mm=330, max_cooler_height_mm=160, source="seed"),
    row(component_type="case", brand="Corsair", model="4000D Airflow",
        price_inr=7999, form_factor_support="ATX/M-ATX/Mini-ITX",
        max_gpu_length_mm=360, max_cooler_height_mm=170, source="seed"),

    # Coolers
    row(component_type="cooler", brand="DeepCool", model="AK400",
        price_inr=2160, tdp_w=0, performance_score=80, type="air",
        socket_support="AM5, AM4, LGA1700",
        height_mm=155, tdp_rating_w=220, source="seed"),
    row(component_type="cooler", brand="NZXT", model="Kraken 240",
        price_inr=11999, tdp_w=0, performance_score=88, type="aio",
        socket_support="AM5, AM4, LGA1700",
        tdp_rating_w=280, source="seed"),
]


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    target = os.path.join(here, "..", "data", "raw", "pc_components.csv")
    target = os.path.normpath(target)

    with open(target, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
        w.writerow(HEADER)
        for r in ROWS:
            w.writerow(r)

    print(f"Wrote {len(ROWS)} rows + header to {target}")
    # Sanity check: every row should have len(HEADER) fields
    bad = [i + 2 for i, r in enumerate(ROWS) if len(r) != len(HEADER)]
    if bad:
        print(f"WARNING: rows with wrong field count: {bad}")
    else:
        print(f"OK: every row has exactly {len(HEADER)} fields")


if __name__ == "__main__":
    main()