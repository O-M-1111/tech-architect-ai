def title_brand(value: str) -> str:
    s = value.strip()
    upper = {"AMD", "NVIDIA", "ASUS", "MSI", "LG", "JBL", "TCL", "HP", "Dell"}
    if s.upper() in upper:
        return s.upper()
    return s[:1].upper() + s[1:]


def to_float(value) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(str(value).replace(",", "").replace("\u20b9", "").strip())
    except ValueError:
        return None


def to_int(value) -> int | None:
    f = to_float(value)
    return int(f) if f is not None else None
