import json
import sys
import urllib.error
import urllib.request

BASE = "http://localhost:8000/api"
EMAIL = "phase21_test@example.com"
PASSWORD = "correct-horse-9"


def call(method: str, path: str, body=None, token=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            raw = r.read().decode()
            return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode())
        except Exception:
            return e.code, {"raw": "<non-json>"}
    except Exception as e:
        return None, {"error": str(e)}


def find_id(kind, model_contains):
    status, body = call("GET", f"/pc-components?component_type={kind}")
    if status != 200:
        return None
    for item in body.get("data", []):
        if model_contains.lower() in item["model"].lower():
            return item["id"]
    return None


def main() -> int:
    ok = True

    ids = {
        "cpu_strong": find_id("cpu", "7800X3D"),
        "cpu_mid":    find_id("cpu", "7600X"),
        "gpu_weak":   find_id("gpu", "4060 Ti"),
        "ram_32":     find_id("ram", "32GB"),
        "storage":    find_id("storage", "SN850X"),
        "mobo_am5":   find_id("motherboard", "B650M"),
        "cooler":     find_id("cooler", "AK400"),
        "psu":        find_id("psu", "RM750e"),
        "case":       find_id("case", "4000D"),
    }
    print("Resolved:", ids)
    if not all(v is not None for v in ids.values()):
        print("FAIL could not resolve seed IDs")
        return 1

    build = [ids["cpu_strong"], ids["mobo_am5"], ids["cooler"], ids["psu"], ids["case"],
             ids["gpu_weak"], ids["ram_32"], ids["storage"]]

    status, body = call("POST", "/upgrade/analyze", {
        "component_ids": build,
        "resolution": "1440p",
        "primary_usage": ["Gaming"],
    })
    data = body.get("data", {})
    print(f"\n=== Anonymous analyze (GPU-weak build) -> {status} ===")
    cur = data.get("current_build", {})
    print(f"  current: verdict={cur.get('verdict')}  severity={cur.get('severity')}")
    opts = data.get("options", [])
    print(f"  options: {len(opts)}")
    for o in opts:
        print(f"    [{o['slot']:8s}] {o['current_brand']} {o['current_model']} -> {o['candidate_brand']} {o['candidate_model']}")
        print(f"             +Rs {o['extra_cost_inr']}   gain=+{o['performance_gain']}   delta={o['bottleneck_severity_delta']}   impact={o['impact_per_rupee']}")
        print(f"             {o['rationale']}")
    ok &= status == 200 and len(opts) >= 1
    ok &= any(o["slot"] == "gpu" for o in opts)

    status, body = call("POST", "/upgrade/analyze", {
        "component_ids": build,
        "resolution": "1440p",
        "primary_usage": ["Gaming"],
        "upgrade_budget": 10000,
    })
    data = body.get("data", {})
    opts_budget = data.get("options", [])
    print(f"\n=== With upgrade_budget=Rs 10,000 -> {status}  options={len(opts_budget)} ===")
    ok &= all(float(o["extra_cost_inr"]) <= 10000 for o in opts_budget)

    status, body = call("POST", "/upgrade/analyze", {"resolution": "1440p"})
    print(f"\n=== No inputs -> {status}  code={body.get('error', {}).get('code')}")
    ok &= status == 400

    status, body = call("POST", "/upgrade/analyze", {"build_id": 1, "resolution": "1440p"})
    print(f"\n=== build_id without token -> {status}  code={body.get('error', {}).get('code')}")
    ok &= status == 401

    status, body = call("POST", "/upgrade/analyze", {"component_ids": [999999]})
    print(f"\n=== Invalid component id -> {status}  code={body.get('error', {}).get('code')}")
    ok &= status == 400

    # Register + login + save build + analyze via build_id
    call("POST", "/auth/register", {"email": EMAIL, "password": PASSWORD, "name": "Phase21"})
    status, body = call("POST", "/auth/login", {"email": EMAIL, "password": PASSWORD})
    token = body.get("data", {}).get("access_token")
    if not token:
        print("FAIL could not obtain auth token")
        return 1

    product_ids = []
    for cid in build:
        status, body = call("GET", f"/pc-components/{cid}")
        pid = body.get("data", {}).get("product_id")
        if pid:
            product_ids.append(pid)

    status, body = call("POST", "/builds", {
        "name": "Phase 21 test build",
        "category": "pc",
        "component_ids": product_ids,
    }, token=token)
    build_id = body.get("data", {}).get("id")
    print(f"\n=== Saved build -> {status}  id={build_id} ===")
    ok &= status == 201 and build_id is not None

    if build_id:
        status, body = call("POST", "/upgrade/analyze", {
            "build_id": build_id,
            "resolution": "1440p",
            "primary_usage": ["Gaming"],
        }, token=token)
        data = body.get("data", {})
        print(f"=== Analyze saved build -> {status}  options={len(data.get('options', []))}  source={data.get('meta', {}).get('source')} ===")
        ok &= status == 200 and data.get("meta", {}).get("source") == "saved_build"

    print()
    print("All checks passed." if ok else "Some checks FAILED.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
