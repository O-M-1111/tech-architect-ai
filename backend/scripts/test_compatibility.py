"""
Phase 12 verification.

Prereq:
    - Server running
    - DB seeded

Usage (from backend/):
    python scripts/test_compatibility.py
"""
import json
import sys
import urllib.error
import urllib.request

BASE = "http://localhost:8000/api"


def get(path: str):
    try:
        with urllib.request.urlopen(BASE + path, timeout=10) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode())
        except Exception:
            return e.code, {"raw": "<non-json>"}
    except Exception as e:
        return None, {"error": str(e)}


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


def find_id(kind: str, model_contains: str):
    status, body = get(f"/pc-components?component_type={kind}")
    if status != 200:
        return None
    for item in body.get("data", []):
        if model_contains.lower() in item["model"].lower():
            return item["id"]
    return None


def show(label: str, status, body: dict, expect_status=None) -> bool:
    data = body.get("data", {})
    overall = data.get("overall_status")
    summary = data.get("summary", {})
    print(f"\n=== {label} ===")
    print(f"HTTP {status}  overall={overall}  summary={summary}")
    for r in data.get("results", []):
        print(f"  [{r['status']:7s}] {r['rule_key']}: {r['message']}")
    meta = data.get("meta", {})
    print(f"  meta: resolved={meta.get('components_resolved')}  "
          f"applicable={meta.get('rules_applicable')}  fired={meta.get('rules_fired')}  "
          f"missing={meta.get('components_missing')}")
    if expect_status is not None:
        return status == 200 and overall == expect_status
    return status == 200


def main() -> int:
    ok = True

    status, body = get("/compatibility/rules")
    rules = body.get("data", []) if status == 200 else []
    print(f"=== GET /compatibility/rules -> {status} ({len(rules)} rules) ===")
    ok &= status == 200 and len(rules) >= 14

    cpu_am5 = find_id("cpu", "7600X")
    cpu_lga = find_id("cpu", "13600K")
    mobo_am5 = find_id("motherboard", "B650M")
    mobo_lga = find_id("motherboard", "Z790")
    ram_ddr5 = find_id("ram", "32GB")
    gpu_4060ti = find_id("gpu", "4060 Ti")
    gpu_4070ti = find_id("gpu", "4070 Ti")
    psu_650 = find_id("psu", "PF650")
    psu_750 = find_id("psu", "RM750e")
    case_small = find_id("case", "ICE-320")
    cooler_air = find_id("cooler", "AK400")

    print(f"\nResolved IDs:")
    for name, val in [
        ("cpu_am5", cpu_am5), ("cpu_lga", cpu_lga),
        ("mobo_am5", mobo_am5), ("mobo_lga", mobo_lga),
        ("ram_ddr5", ram_ddr5),
        ("gpu_4060ti", gpu_4060ti), ("gpu_4070ti", gpu_4070ti),
        ("psu_650", psu_650), ("psu_750", psu_750),
        ("case_small", case_small), ("cooler_air", cooler_air),
    ]:
        print(f"  {name}: {val}")
        ok &= val is not None

    if not all([cpu_am5, mobo_am5, ram_ddr5, gpu_4060ti, psu_650, case_small, cooler_air]):
        print("\nFAIL Could not resolve all seed IDs. Is the DB seeded?")
        return 1

    status, body = post("/compatibility/check", {
        "component_ids": [cpu_am5, mobo_am5, ram_ddr5, gpu_4060ti, psu_650, case_small, cooler_air]
    })
    ok &= show("Compatible AM5 build", status, body, expect_status="PASS")

    status, body = post("/compatibility/check", {
        "component_ids": [cpu_am5, mobo_lga]
    })
    ok &= show("Socket mismatch (AM5 CPU + LGA1700 mobo)", status, body, expect_status="ERROR")

    status, body = post("/compatibility/check", {
        "component_ids": [gpu_4070ti, psu_650]
    })
    ok &= show("PSU (650W) under RTX 4070 Ti (needs 750W)", status, body, expect_status="ERROR")

    status, body = post("/compatibility/check", {
        "component_ids": [gpu_4070ti, psu_750]
    })
    ok &= show("PSU (750W) for RTX 4070 Ti", status, body, expect_status="PASS")

    status, body = post("/compatibility/check", {
        "component_ids": [gpu_4060ti, psu_650]
    })
    ok &= show("Partial set (GPU + PSU only)", status, body, expect_status="PASS")

    status, body = post("/compatibility/check", {"component_ids": [mobo_am5]})
    ok &= show("Single component (motherboard only)", status, body, expect_status="PASS")

    status, body = post("/compatibility/check", {"component_ids": [999999]})
    print(f"\n=== Invalid component id ===")
    print(f"HTTP {status}  code={body.get('error', {}).get('code')}")
    ok &= status == 400

    status, body = post("/compatibility/check", {"component_ids": []})
    print(f"\n=== Empty list ===")
    print(f"HTTP {status}  code={body.get('error', {}).get('code')}")
    ok &= status == 422

    print()
    print("All checks passed." if ok else "Some checks FAILED.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
