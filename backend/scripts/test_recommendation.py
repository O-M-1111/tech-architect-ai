"""
Phase 11 verification.

Prereq:
    - Server running (uvicorn app.main:app --reload --port 8000)
    - DB seeded

Usage (from backend/):
    python scripts/test_recommendation.py
"""
import json
import sys
import urllib.error
import urllib.request

BASE = "http://localhost:8000/api"


def post(path: str, payload: dict):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(
        BASE + path, data=data,
        headers={"Content-Type": "application/json"}, method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode())
        except Exception:
            return e.code, {"raw": "<non-json>"}
    except Exception as e:
        return None, {"error": str(e)}


def show(title: str, status, body: dict, max_rows: int = 3) -> bool:
    print(f"\n=== {title} ===")
    print(f"HTTP {status}")
    data = body.get("data", {})
    results = data.get("results", [])
    if not results:
        print("(no results)")
    for r in results[:max_rows]:
        print(f"  #{r['rank']}  {r['brand']} {r['model']}  Rs {r['price_inr']}  score={r['score']}")
        for c in r["score_breakdown"][:3]:
            print(f"      - {c['label']}: raw={c['raw']} w={c['weight']} => {c['weighted']}")
        print(f"      Why: {r['why']}")
    print(f"  meta: {data.get('meta')}")
    return status == 200 and len(results) > 0


def main() -> int:
    ok = True

    tests = [
        ("/recommendation/smartphone",
         {"budget_max": 30000, "primary_usage": ["Gaming", "Camera"], "limit": 4}),
        ("/recommendation/monitor",
         {"budget_max": 30000, "primary_usage": ["Gaming"], "min_specs": {"min_refresh_hz": 144}, "limit": 4}),
        ("/recommendation/headphone",
         {"budget_max": 10000, "primary_usage": ["Gaming"], "limit": 4}),
        ("/recommendation/speaker",
         {"budget_max": 25000, "primary_usage": ["Music"], "limit": 4}),
        ("/recommendation/tv",
         {"budget_max": 150000, "primary_usage": ["Movies"], "min_specs": {"min_refresh_hz": 120}, "limit": 4}),
        ("/recommendation/pc",
         {"budget_max": 80000, "primary_usage": ["Gaming"],
          "min_specs": {"component_type": "gpu", "resolution": "1440p"}, "limit": 4}),
        ("/recommendation/pc",
         {"budget_max": 40000, "primary_usage": ["Programming"],
          "min_specs": {"component_type": "cpu"}, "limit": 4}),
    ]

    for path, payload in tests:
        status, body = post(path, payload)
        ok &= show(f"POST {path}", status, body)

    print("\n=== Error paths ===")
    status, body = post("/recommendation/nonsense", {"limit": 4})
    print(f"  POST /recommendation/nonsense -> {status}  code={body.get('error', {}).get('code')}")
    ok &= status == 404

    status, body = post("/recommendation/pc", {"limit": 4})
    print(f"  POST /recommendation/pc (no component_type) -> {status}  code={body.get('error', {}).get('code')}")
    ok &= status == 400

    print()
    print("All checks passed." if ok else "Some checks FAILED.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
