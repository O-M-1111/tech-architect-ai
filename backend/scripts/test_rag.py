import json
import sys
import urllib.error
import urllib.request

BASE = "http://localhost:8000/api"


def get(path: str):
    try:
        with urllib.request.urlopen(BASE + path, timeout=30) as r:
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
        with urllib.request.urlopen(req, timeout=60) as r:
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

    status, body = get("/rag/status")
    data = body.get("data", {})
    print(f"=== GET /rag/status -> {status} ===")
    print(f"  ready={data.get('ready')}  files={data.get('files')}")
    print(f"  provider={data.get('embedding_provider')}  dim={data.get('embedding_dim')}  backend={data.get('vector_backend')}")
    print(f"  reason={data.get('reason')}")
    ok &= status == 200

    status, body = post("/rag/reindex", {})
    data = body.get("data", {})
    print(f"\n=== POST /rag/reindex -> {status} ===")
    print(f"  indexed={data.get('indexed')}  documents={data.get('documents')}  chunks={data.get('chunks')}")
    print(f"  provider={data.get('embedding_provider')}  dim={data.get('embedding_dim')}  backend={data.get('vector_backend')}")
    print(f"  reason={data.get('reason')}  duration_ms={data.get('duration_ms')}")
    ok &= status == 200 and data.get("indexed") is True and data.get("chunks", 0) > 0

    status, body = get("/rag/status")
    data = body.get("data", {})
    print(f"\n=== GET /rag/status (after reindex) -> {status} ===")
    print(f"  ready={data.get('ready')}  chunks={data.get('chunks')}")
    ok &= status == 200 and data.get("ready") is True

    status, body = post("/rag/search", {"query": "What socket does an AM5 CPU need?", "k": 3})
    results = body.get("data", {}).get("results", [])
    print(f"\n=== POST /rag/search (on-topic) -> {status}  returned={len(results)} ===")
    for r in results:
        print(f"  [{r['score']}] {r['doc_title']} - {r['heading']}")
        print(f"      {r['text'][:120]}...")
    ok &= status == 200
    ok &= any(r["doc_id"] == "compatibility" for r in results)

    status, body = post("/rag/search", {"query": "OLED vs QLED brightness", "k": 3})
    results = body.get("data", {}).get("results", [])
    print(f"\n=== POST /rag/search (TV topic) -> {status}  returned={len(results)} ===")
    for r in results:
        print(f"  [{r['score']}] {r['doc_title']} - {r['heading']}")
    ok &= status == 200

    status, body = post("/rag/search", {"query": "quantum computing annealing", "k": 3})
    results = body.get("data", {}).get("results", [])
    print(f"\n=== POST /rag/search (off-topic) -> {status}  returned={len(results)} ===")
    ok &= status == 200

    status, body = post("/assistant/ask", {
        "query": "What should I look for in a gaming monitor?",
        "include_knowledge": True,
    })
    data = body.get("data", {})
    knowledge = data.get("knowledge", [])
    print(f"\n=== POST /assistant/ask (include_knowledge=true) -> {status} ===")
    print(f"  intent={data.get('intent')}  facts={len(data.get('facts', []))}  knowledge={len(knowledge)}")
    for k in knowledge:
        print(f"  [knowledge:{k['doc_id']}] {k['doc_title']} - {k['heading']}")
    ok &= status == 200
    ok &= "rag" in data.get("meta", {})

    status, body = post("/assistant/ask", {
        "query": "What should I look for in a gaming monitor?",
        "include_knowledge": False,
    })
    data = body.get("data", {})
    print(f"\n=== POST /assistant/ask (include_knowledge=false) -> {status} ===")
    print(f"  facts={len(data.get('facts', []))}  knowledge={len(data.get('knowledge', []))}")
    ok &= status == 200 and len(data.get("knowledge", [])) == 0

    print()
    print("All checks passed." if ok else "Some checks FAILED.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
