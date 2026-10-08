"""
Phase 10 smoke test.

Prereq:
    - Server running (uvicorn app.main:app --reload --port 8000)
    - DB seeded

Usage (from backend/):
    python scripts/smoke_test.py
"""
import json
import sys
import urllib.error
import urllib.request

BASE = "http://localhost:8000/api"


def get(path: str):
    try:
        with urllib.request.urlopen(BASE + path, timeout=5) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode())
        except Exception:
            return e.code, {"raw": "<non-json>"}
    except Exception as e:
        return None, {"error": str(e)}


def check(label: str, ok: bool) -> bool:
    print(("OK   " if ok else "FAIL ") + label)
    return ok


def main() -> int:
    all_ok = True

    status, body = get("/health")
    all_ok &= check(
        f"GET /health -> {status}",
        status == 200 and body.get("data", {}).get("database") == "ok",
    )

    status, body = get("/categories")
    cats = body.get("data", []) if status == 200 else []
    all_ok &= check(
        f"GET /categories -> {status} ({len(cats)} items)",
        status == 200 and len(cats) >= 6,
    )

    status, body = get("/products?limit=5")
    products = body.get("data", []) if status == 200 else []
    all_ok &= check(
        f"GET /products?limit=5 -> {status} ({len(products)} items)",
        status == 200 and 0 < len(products) <= 5,
    )

    status, body = get("/products?category=smartphone")
    phones = body.get("data", []) if status == 200 else []
    all_ok &= check(
        f"GET /products?category=smartphone -> {status} ({len(phones)} items)",
        status == 200 and len(phones) > 0 and all(p["category_slug"] == "smartphone" for p in phones),
    )

    if products:
        pid = products[0]["id"]
        status, body = get(f"/products/{pid}")
        has_spec = "spec" in body.get("data", {})
        all_ok &= check(
            f"GET /products/{pid} -> {status} (spec present: {has_spec})",
            status == 200 and has_spec,
        )

    status, body = get("/products/999999")
    all_ok &= check(
        f"GET /products/999999 -> {status} (NOT_FOUND envelope)",
        status == 404 and body.get("error", {}).get("code") == "NOT_FOUND",
    )

    status, body = get("/pc-components?component_type=cpu")
    cpus = body.get("data", []) if status == 200 else []
    all_ok &= check(
        f"GET /pc-components?component_type=cpu -> {status} ({len(cpus)} items)",
        status == 200 and len(cpus) > 0 and all(c["component_type"] == "cpu" for c in cpus),
    )

    if cpus:
        cid = cpus[0]["id"]
        status, body = get(f"/pc-components/{cid}")
        all_ok &= check(
            f"GET /pc-components/{cid} -> {status} (spec present)",
            status == 200 and "spec" in body.get("data", {}),
        )

    status, body = get("/products?price_min=abc")
    all_ok &= check(
        f"GET /products?price_min=abc -> {status} (VALIDATION_ERROR)",
        status == 422 and body.get("error", {}).get("code") == "VALIDATION_ERROR",
    )

    print()
    print("All checks passed." if all_ok else "Some checks FAILED.")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
