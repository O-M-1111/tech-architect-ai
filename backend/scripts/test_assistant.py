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
    print(f"  intent={data.get('intent')}")
    print(f"  llm_used={data.get('llm_used')}  provider={data.get('llm_provider')}")
    print(f"  facts={len(data.get('facts', []))}  citations={len(data.get('citations', []))}")
    answer = data.get("answer", "")
    print(f"  answer:")
    for line in answer.split("\n")[:5]:
        print(f"    {line}")
    return status == 200, data


def main() -> int:
    ok = True

    status, body = get("/assistant/health")
    data = body.get("data", {})
    print(f"=== GET /assistant/health -> {status} ===")
    print(f"  {data}")
    ok &= status == 200

    status, body = post("/assistant/ask", {
        "query": "Why did you recommend this GPU?",
        "context": {
            "component_ids": [1, 4, 9, 11],
            "resolution": "1440p",
            "primary_usage": ["Gaming"],
            "gpu_component_id": 4,
        },
    })
    passed, data = show("why_gpu", status, body)
    ok &= passed
    ok &= data.get("intent") == "why_gpu"
    ok &= len(data.get("facts", [])) > 0
    ok &= data.get("llm_used") is False

    status, body = post("/assistant/ask", {
        "query": "Why this build?",
        "context": {"component_ids": [1, 4, 9, 11], "resolution": "1440p", "primary_usage": ["Gaming"]},
    })
    passed, data = show("why_build", status, body)
    ok &= passed and data.get("intent") == "why_build"

    status, body = post("/assistant/ask", {
        "query": "Which monitor is best for my RTX GPU?",
        "context": {"gpu_component_id": 4},
    })
    passed, data = show("monitor_for_gpu", status, body)
    ok &= passed and data.get("intent") == "monitor_for_gpu"

    status, body = post("/assistant/ask", {
        "query": "Which phone is best for camera under Rs 30000?",
        "context": {"budget": 30000},
    })
    passed, data = show("phone_camera", status, body)
    ok &= passed and data.get("intent") == "phone_camera"

    status, body = post("/assistant/ask", {
        "query": "Should I buy headphones or speakers?",
        "context": {"budget": 15000},
    })
    passed, data = show("headphones_or_speakers", status, body)
    ok &= passed and data.get("intent") == "headphones_or_speakers"

    # Use a budget that fits a full build so the retriever returns real facts
    status, body = post("/assistant/ask", {
        "query": "Can I reduce this build to Rs 120000?",
        "context": {"budget": 120000, "primary_usage": ["Gaming"], "resolution": "1440p"},
    })
    passed, data = show("reduce_budget", status, body)
    ok &= passed and data.get("intent") == "reduce_budget"
    ok &= len(data.get("facts", [])) > 0  # a full build should fit at 1.2L

    status, body = post("/assistant/ask", {"query": "What is the meaning of life?"})
    passed, data = show("unknown intent", status, body)
    ok &= passed and data.get("intent") == "unknown"
    ok &= data.get("llm_used") is False
    ok &= len(data.get("facts", [])) == 0
    ok &= "don't have enough data" in data.get("answer", "").lower()

    status, body = post("/assistant/ask", {"query": "hi"})
    print(f"\n=== Too-short query === HTTP {status}  code={body.get('error', {}).get('code')}")
    ok &= status == 422

    print()
    print("All checks passed." if ok else "Some checks FAILED.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
