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
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode())
        except Exception:
            return e.code, {"raw": "<non-json>"}
    except Exception as e:
        return None, {"error": str(e)}


def main() -> int:
    ok = True

    status, body = post("/optimization/optimize", {
        "budget": 100000,
        "primary_usage": ["Gaming", "Streaming"],
        "resolution": "1440p",
        "ram_gb": 32,
        "storage_gb": 1000,
        "modes": ["balanced", "value", "performance", "min_cost"],
    })
    print(f"=== Rs 1,00,000 gaming+streaming ===")
    print(f"HTTP {status}")
    for b in body.get("data", {}).get("builds", []):
        print(f"  [{b['mode']:12s}] {b['name']}  total=Rs {b['total_price_inr']}  perf={b['performance_score']}  compat={b['compatibility_status']}")
        for c in b["components"]:
            print(f"      {c['component_type']:12s} {c['brand']} {c['model']}  Rs {c['price_inr']}")
    ok &= status == 200

    status, body = post("/optimization/optimize", {
        "budget": 5000, "primary_usage": ["Gaming"], "resolution": "1440p",
    })
    print(f"\n=== Rs 5,000 impossible ===")
    builds = body.get("data", {}).get("builds", [])
    print(f"HTTP {status}  builds={len(builds)}  reason={body.get('data', {}).get('meta', {}).get('reason')}")
    ok &= status == 200 and len(builds) == 0

    print()
    print("All checks passed." if ok else "Some checks FAILED.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
