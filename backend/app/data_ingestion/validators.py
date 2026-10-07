from typing import Iterable


class ValidationError(Exception):
    pass


def require_fields(row: dict, required: Iterable[str]) -> None:
    for field in required:
        if field not in row or row[field] in (None, ""):
            raise ValidationError(f"missing required field: {field}")


def require_positive(row: dict, fields: Iterable[str]) -> None:
    for field in fields:
        value = row.get(field)
        if value is not None and value < 0:
            raise ValidationError(f"field {field} must be >= 0 (got {value})")


def require_enum(row: dict, field: str, allowed: Iterable[str]) -> None:
    if field in row and row[field] is not None and row[field] not in set(allowed):
        raise ValidationError(f"field {field}={row[field]} not in {sorted(set(allowed))}")
