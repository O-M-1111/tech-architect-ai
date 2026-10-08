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
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode())
        except Exception:
            return e.code, {"raw": "<non-json>"}
    except Exception as e:
        return None, {"error": str(e)}


def find_product_id(category: str, brand_contains: str, model_contains: str):
    status, body = get(f"/products?category={category}&limit=200")
    if status != 200:
        return None
    for item in body.get("data", []):
        if brand_contains.lower() in item["brand"].lower() and model_contains.lower() in item["model"].lower():
            return item["id"]
    return None


def main() -> int:
    ok = True

    ids = {
        "phone_nothing": find_product_id("smartphone", "Nothing", "Phone"),
        "phone_oneplus": find_product_id("smartphone", "OnePlus", "Nord"),
        "phone_iqoo":    find_product_id("smartphone", "iQOO", "Neo"),
        "mon_lg":        find_product_id("monitor", "LG", "UltraGear"),
    }
    print("Resolved:", ids)

    if not all([ids["phone_nothing"], ids["phone_oneplus"], ids["phone_iqoo"]]):
        print("FAIL could not resolve phone ids")
        return 1

    status, body = post("/compare/products", {
        "product_ids": [ids["phone_nothing"], ids["phone_oneplus"], ids["phone_iqoo"]],
    })
    data = body.get("data", {})
    print(f"\n=== Compare 3 smartphones ===  HTTP {status}")
    print(f"  category={data.get('category_slug')}")
    for row in data.get("rows", []):
        cells = []
        for v in row["values"]:
            marker = "*" if v["is_best"] else ("v" if v["is_worst"] else " ")
            cells.append(f"{marker} {v['raw']} ({v['normalized']})")
        print(f"  {row['label']:20s} | " + " | ".join(cells))
    for o in data.get("overall", []):
        print(f"  overall product={o['product_id']}  score={o['normalized_score']}  best={o['is_best']}")
    ok &= status == 200 and len(data.get("rows", [])) > 0

    if ids["mon_lg"] and ids["phone_nothing"]:
        status, body = post("/compare/products", {
            "product_ids": [ids["phone_nothing"], ids["mon_lg"]],
        })
        print(f"\n=== Cross-category (should 400) ===  HTTP {status}  code={body.get('error', {}).get('code')}")
        ok &= status == 400

    status, body = post("/compare/products", {
        "product_ids": [ids["phone_nothing"], ids["phone_nothing"]],
    })
    print(f"\n=== Duplicate ids ===  HTTP {status}  code={body.get('error', {}).get('code')}")
    ok &= status == 400

    status, body = post("/compare/products", {"product_ids": [ids["phone_nothing"]]})
    print(f"\n=== Single id ===  HTTP {status}  code={body.get('error', {}).get('code')}")
    ok &= status == 422

    status, body = post("/compare/products", {
        "product_ids": [ids["phone_nothing"], ids["phone_oneplus"], ids["phone_iqoo"],
                        ids["phone_nothing"], ids["phone_oneplus"]],
    })
    print(f"\n=== Too many ids ===  HTTP {status}  code={body.get('error', {}).get('code')}")
    ok &= status == 422

    status, body = post("/compare/products", {"product_ids": [999999, ids["phone_nothing"]]})
    print(f"\n=== Missing id ===  HTTP {status}  code={body.get('error', {}).get('code')}")
    ok &= status == 400

    print()
    print("All checks passed." if ok else "Some checks FAILED.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
