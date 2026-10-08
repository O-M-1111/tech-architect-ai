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
        with urllib.request.urlopen(req, timeout=15) as r:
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


def show(label: str, status, body: dict):
    data = body.get("data", {})
    print(f"\n=== {label} ===")
    print(f"HTTP {status}")
    print(f"  verdict={data.get('verdict')}  severity={data.get('severity')}")
    print(f"  workload={data.get('workload')}  resolution={data.get('resolution')}")
    print(f"  gpu_score={data.get('gpu_score')}  cpu_score={data.get('cpu_score')}")
    print(f"  ratio={data.get('gpu_cpu_ratio')}  expected={data.get('expected_ratio')}  deviation={data.get('deviation_pct')}%")
    print(f"  summary={data.get('summary')}")
    for f in data.get("factors", []):
        print(f"    - {f['key']:8s} score={f['score']:6.2f}  {f['reason']}")
    for n in data.get("notes", []):
        print(f"    note: {n}")
    return status == 200 and data.get("verdict") is not None


def main() -> int:
    ok = True

    ids = {
        "cpu_strong": find_id("cpu", "7800X3D"),
        "cpu_mid":    find_id("cpu", "7600X"),
        "gpu_hi":     find_id("gpu", "4070 Ti"),
        "gpu_mid":    find_id("gpu", "4070"),
        "gpu_lo":     find_id("gpu", "4060 Ti"),
        "ram_32":     find_id("ram", "32GB"),
        "ram_16":     find_id("ram", "16GB"),
        "storage_nvme": find_id("storage", "SN850X"),
        "mobo_am5":   find_id("motherboard", "B650M"),
        "cooler":     find_id("cooler", "AK400"),
        "psu":        find_id("psu", "RM750e"),
        "case":       find_id("case", "4000D"),
    }
    print("Resolved:", ids)
    ok &= all(v is not None for v in ids.values())
    if not ok:
        print("FAIL Could not resolve seed IDs")
        return 1

    def build(cpu, gpu, ram, storage):
        return [ids[cpu], ids["mobo_am5"], ids["cooler"], ids["psu"], ids["case"],
                ids[gpu], ids[ram], ids[storage]]

    status, body = post("/bottleneck/analyze", {
        "component_ids": build("cpu_strong", "gpu_hi", "ram_32", "storage_nvme"),
        "resolution": "1440p",
        "primary_usage": ["Gaming"],
    })
    ok &= show("Balanced candidate (7800X3D + 4070 Ti, 1440p gaming)", status, body)

    status, body = post("/bottleneck/analyze", {
        "component_ids": build("cpu_mid", "gpu_hi", "ram_32", "storage_nvme"),
        "resolution": "1440p",
        "primary_usage": ["Gaming"],
    })
    ok &= show("Mid CPU + high GPU (7600X + 4070 Ti, 1440p)", status, body)

    status, body = post("/bottleneck/analyze", {
        "component_ids": build("cpu_strong", "gpu_lo", "ram_32", "storage_nvme"),
        "resolution": "1440p",
        "primary_usage": ["Gaming"],
    })
    ok &= show("Strong CPU + weak GPU (7800X3D + 4060 Ti, 1440p)", status, body)

    status, body = post("/bottleneck/analyze", {
        "component_ids": build("cpu_strong", "gpu_hi", "ram_16", "storage_nvme"),
        "resolution": "1440p",
        "primary_usage": ["AI/ML"],
    })
    ok &= show("AI/ML with 16GB RAM (below 32GB min)", status, body)
    ok &= body.get("data", {}).get("verdict") == "Memory Limited"

    status, body = post("/bottleneck/analyze", {
        "component_ids": build("cpu_mid", "gpu_hi", "ram_32", "storage_nvme"),
        "resolution": "4K",
        "primary_usage": ["Gaming"],
    })
    ok &= show("Same mid CPU + high GPU at 4K", status, body)

    status, body = post("/bottleneck/analyze", {
        "component_ids": [ids["cpu_mid"], ids["ram_32"], ids["storage_nvme"]],
        "resolution": "1440p",
        "primary_usage": ["Gaming"],
    })
    ok &= show("Missing GPU", status, body)
    ok &= body.get("data", {}).get("verdict") == "Potential Bottleneck"

    status, body = post("/bottleneck/analyze", {"component_ids": [999999], "resolution": "1440p"})
    print(f"\n=== Invalid id ===")
    print(f"HTTP {status}  code={body.get('error', {}).get('code')}")
    ok &= status == 400

    status, body = post("/bottleneck/analyze", {"component_ids": []})
    print(f"\n=== Empty list ===")
    print(f"HTTP {status}  code={body.get('error', {}).get('code')}")
    ok &= status == 422

    print()
    print("All checks passed." if ok else "Some checks FAILED.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
