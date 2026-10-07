import re
from typing import Any


_WS = re.compile(r"\s+")


def strip_whitespace(value: Any) -> Any:
    if isinstance(value, str):
        return _WS.sub(" ", value).strip()
    return value


def to_bool(value: Any) -> bool | None:
    if value is None or value == "":
        return None
    if isinstance(value, bool):
        return value
    s = str(value).strip().lower()
    if s in {"true", "yes", "1", "y"}:
        return True
    if s in {"false", "no", "0", "n"}:
        return False
    return None
