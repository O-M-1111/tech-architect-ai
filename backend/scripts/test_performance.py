import json
import sys
import urllib.error
import urllib.request

BASE = "http://localhost:8000/api"


def get(path: str):
    try:
        with urllib.request.urlopen(BASE + path, timeout=15) as r:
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
        with urllib.request.urlopen(req, timeout=20) as r:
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

    status, body = post("/performance/estimate", {
        "component_ids": [1, 4, 9, 11],
        "resolution": "1440p",
        "primary_usage": ["Gaming"],
    })
    data = body.get("data", {})
    print(f"=== POST /performance/estimate ===")
    print(f"HTTP {status}  score={data.get('performance_score')}  tier={data.get('tier')}  method={data.get('method')}")
    for c in data.get("contributions", []):
        print(f"  {c['key']:8s} w={c['weight']}  raw={c['raw']}  => {c['weighted']}  ({c['reason']})")
    print(f"  ml_available={data.get('ml_available')}  ml_prediction_fps={data.get('ml_prediction_fps')}")
    ok &= status == 200 and data.get("method") == "heuristic" and data.get("performance_score", 0) > 0

    status, body = get("/performance/ml/status")
    data = body.get("data", {})
    print(f"\n=== GET /performance/ml/status -> {status} ===")
    print(f"  ready={data.get('ready')}")
    print(f"  reason={data.get('reason')}")
    print(f"  samples={data.get('samples')}  sources={data.get('distinct_sources')}  resolutions={data.get('distinct_resolutions')}")
    for name, g in (data.get("gates") or {}).items():
        print(f"    {name}: required={g['required']}  actual={g['actual']}  pass={g['passed']}")
    ok &= status == 200 and data.get("ready") is False

    status, body = post("/performance/ml/train", {})
    data = body.get("data", {})
    print(f"\n=== POST /performance/ml/train -> {status} ===")
    print(f"  trained={data.get('trained')}")
    print(f"  reason={data.get('reason')}")
    print(f"  metrics={data.get('metrics')}")
    ok &= status == 200 and data.get("trained") is False and data.get("metrics") is None

    status, body = post("/performance/ml/predict", {
        "component_ids": [1, 4, 9, 11],
        "resolution": "1440p",
    })
    data = body.get("data", {})
    print(f"\n=== POST /performance/ml/predict -> {status} ===")
    print(f"  available={data.get('available')}  predicted_fps={data.get('predicted_fps')}")
    print(f"  reason={data.get('reason')}")
    ok &= status == 200 and data.get("available") is False and data.get("predicted_fps") is None

    print()
    print("All checks passed." if ok else "Some checks FAILED.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
