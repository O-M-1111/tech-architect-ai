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
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode())
        except Exception:
            return e.code, {"raw": "<non-json>"}
    except Exception as e:
        return None, {"error": str(e)}


def show(label: str, status, body: dict):
    data = body.get("data", {})
    print(f"\n=== {label} ===")
    print(f"HTTP {status}")
    print(f"  mode={data.get('mode')}")
    print(f"  budget=Rs {data.get('total_budget')}  spent=Rs {data.get('total_spent')}  remaining=Rs {data.get('remaining_budget')}")
    print(f"  included={data.get('included_categories')}")
    for a in data.get("allocation", []):
        print(f"    {a['category']:10s} allocated=Rs {a['allocated_inr']:>10}  spent=Rs {a['spent_inr']:>10}  ({a['note']})")
    if data.get("pc"):
        pc = data["pc"]
        print(f"  PC: {pc['name']}  Rs {pc['total_price_inr']}  perf={pc['performance_score']}  compat={pc['compatibility_status']}")
    for p in data.get("products", []):
        print(f"  {p['category']:10s} {p['brand']} {p['model']}  Rs {p['price_inr']}  score={p['score']}")
    for cc in data.get("cross_checks", []):
        print(f"  [{cc['status']:7s}] {cc['rule']}: {cc['message']}")
    for s in data.get("optimization_suggestions", []):
        print(f"  suggestion: {s['category']} {s['action']} +Rs {s['suggested_extra_budget']} - {s['reason']}")
    print(f"  meta.topup: {data.get('meta', {}).get('topup')}")
    print(f"  meta.unsupported: {data.get('meta', {}).get('unsupported_categories')}")
    return status == 200, data


def main() -> int:
    ok = True

    status, body = post("/setup/build", {
        "budget": 200000,
        "primary_usage": ["Gaming", "Streaming"],
        "resolution": "1440p",
        "ram_gb": 32,
        "storage_gb": 1000,
        "mode": "balanced",
    })
    passed, data = show("Full gaming setup Rs 2,00,000", status, body)
    ok &= passed
    ok &= float(data.get("total_spent", 0)) <= 200000
    ok &= data.get("pc") is not None

    status, body = post("/setup/build", {
        "budget": 200000,
        "primary_usage": ["Gaming", "Streaming"],
        "resolution": "1440p",
        "ram_gb": 32,
        "storage_gb": 1000,
        "mode": "balanced",
        "optimize_with_remaining": True,
    })
    passed, data2 = show("Same + optimize_with_remaining=true", status, body)
    ok &= passed
    ok &= data2.get("meta", {}).get("topup", {}).get("attempted") is True

    status, body = post("/setup/build", {
        "budget": 80000,
        "primary_usage": ["Gaming"],
        "resolution": "1080p",
        "mode": "minimum",
    })
    passed, data = show("Minimum mode Rs 80,000", status, body)
    ok &= passed
    ok &= set(data.get("included_categories", [])) == {"pc", "monitor"}

    status, body = post("/setup/build", {
        "budget": 250000,
        "primary_usage": ["AI/ML"],
        "resolution": "1440p",
        "ram_gb": 64,
        "storage_gb": 2000,
    })
    passed, data = show("AI/ML setup Rs 2,50,000", status, body)
    ok &= passed

    status, body = post("/setup/build", {
        "budget": 150000,
        "primary_usage": ["Programming"],
        "resolution": "1440p",
        "exclude": ["speaker", "tv"],
    })
    passed, data = show("Programming, excluded speaker+tv", status, body)
    ok &= passed
    ok &= "speaker" not in data.get("included_categories", [])
    ok &= "tv" not in data.get("included_categories", [])

    status, body = post("/setup/build", {"budget": -1})
    print(f"\n=== Negative budget ===  HTTP {status}  code={body.get('error', {}).get('code')}")
    ok &= status == 422

    status, body = post("/setup/build", {
        "budget": 5000, "primary_usage": ["Gaming"], "resolution": "1440p",
    })
    print(f"\n=== Tiny budget (Rs 5,000) ===")
    print(f"HTTP {status}  total_spent=Rs {body.get('data', {}).get('total_spent')}")
    ok &= status == 200

    print()
    print("All checks passed." if ok else "Some checks FAILED.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
