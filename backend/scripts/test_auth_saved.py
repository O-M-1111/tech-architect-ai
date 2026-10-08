import json
import sys
import urllib.error
import urllib.request

BASE = "http://localhost:8000/api"
EMAIL = "phase20_test@example.com"
PASSWORD = "correct-horse-9"


def call(method: str, path: str, body: dict | None = None, token: str | None = None):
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


def find_product_id(category: str, contains: str):
    status, body = call("GET", f"/products?category={category}&limit=200")
    if status != 200:
        return None
    for item in body.get("data", []):
        if contains.lower() in item["model"].lower():
            return item["id"]
    return None


def find_pc_components(types: list[str]) -> list[int]:
    ids = []
    for t in types:
        status, body = call("GET", f"/pc-components?component_type={t}")
        if status == 200 and body.get("data"):
            ids.append(body["data"][0]["id"])
    return ids


def assert_no_password(text: str) -> bool:
    return PASSWORD not in text


def main() -> int:
    ok = True

    status, body = call("POST", "/auth/register", {"email": EMAIL, "password": PASSWORD, "name": "Phase20"})
    if status == 409:
        print(f"Register: already exists ({status}), continuing with login")
    else:
        print(f"Register -> {status}")
        ok &= status == 201
        ok &= body.get("data", {}).get("email") == EMAIL
        ok &= assert_no_password(json.dumps(body))
        ok &= "password" not in body.get("data", {})

    status, body = call("POST", "/auth/register", {"email": "short@x.com", "password": "abc"})
    print(f"Register short pw -> {status}  code={body.get('error', {}).get('code')}")
    ok &= status == 422

    status, body = call("POST", "/auth/login", {"email": EMAIL, "password": PASSWORD})
    print(f"Login -> {status}")
    ok &= status == 200 and "access_token" in body.get("data", {})
    ok &= assert_no_password(json.dumps(body))
    token = body.get("data", {}).get("access_token")
    if not token:
        print("FAIL no access token")
        return 1

    status, body = call("POST", "/auth/login", {"email": EMAIL, "password": "wrong-password-x"})
    print(f"Login wrong pw -> {status}  code={body.get('error', {}).get('code')}")
    ok &= status == 401 and body.get("error", {}).get("code") == "INVALID_CREDENTIALS"

    status, body = call("GET", "/auth/me")
    print(f"/auth/me (no token) -> {status}  code={body.get('error', {}).get('code')}")
    ok &= status == 401

    status, body = call("GET", "/auth/me", token=token)
    print(f"/auth/me (with token) -> {status}  user={body.get('data', {}).get('email')}")
    ok &= status == 200 and body.get("data", {}).get("email") == EMAIL

    for path in ["/saved", "/builds", "/preferences"]:
        status, body = call("GET", path)
        print(f"{path} (no token) -> {status}")
        ok &= status == 401

    monitor_id = find_product_id("monitor", "UltraGear")
    if monitor_id:
        status, body = call("POST", "/saved", {"product_id": monitor_id}, token=token)
        print(f"Saved add -> {status}")
        ok &= status in {201, 409}

        status, body = call("POST", "/saved", {"product_id": monitor_id}, token=token)
        print(f"Saved add duplicate -> {status}  code={body.get('error', {}).get('code')}")
        ok &= status == 409

        status, body = call("GET", "/saved", token=token)
        items = body.get("data", {}).get("items", [])
        print(f"Saved list -> {status}  count={len(items)}")
        ok &= status == 200 and any(i["product_id"] == monitor_id for i in items)

        status, body = call("DELETE", f"/saved/{monitor_id}", token=token)
        print(f"Saved delete -> {status}")
        ok &= status == 204

        status, body = call("DELETE", f"/saved/{monitor_id}", token=token)
        print(f"Saved delete again -> {status}  code={body.get('error', {}).get('code')}")
        ok &= status == 404
    else:
        print("WARN monitor not found; skipping saved tests")

    pc_ids = find_pc_components(["cpu", "motherboard", "ram", "gpu", "psu", "case"])
    if len(pc_ids) >= 4:
        product_ids = []
        for cid in pc_ids:
            status, body = call("GET", f"/pc-components/{cid}")
            pid = body.get("data", {}).get("product_id")
            if pid:
                product_ids.append(pid)

        status, body = call("POST", "/builds", {
            "name": "Phase 20 smoke build",
            "category": "pc",
            "component_ids": product_ids,
        }, token=token)
        has_snap = body.get("data", {}).get("compatibility_snapshot") is not None
        print(f"Build create -> {status}  snapshot={'yes' if has_snap else 'no'}")
        ok &= status == 201 and has_snap
        build_id = body.get("data", {}).get("id")

        status, body = call("GET", "/builds", token=token)
        print(f"Build list -> {status}  count={len(body.get('data', []))}")
        ok &= status == 200

        if build_id:
            status, body = call("GET", f"/builds/{build_id}", token=token)
            print(f"Build get -> {status}  components={len(body.get('data', {}).get('components', []))}")
            ok &= status == 200

            status, body = call("DELETE", f"/builds/{build_id}", token=token)
            print(f"Build delete -> {status}")
            ok &= status == 204

            status, body = call("GET", f"/builds/{build_id}", token=token)
            print(f"Build get after delete -> {status}")
            ok &= status == 404
    else:
        print("WARN not enough PC components; skipping build tests")

    prefs = {"budget": 100000, "primary_usage": ["Gaming"], "resolution": "1440p"}
    status, body = call("PUT", "/preferences/pc", {"prefs": prefs}, token=token)
    print(f"Prefs put -> {status}")
    ok &= status == 200 and body.get("data", {}).get("prefs") == prefs

    status, body = call("GET", "/preferences", token=token)
    items = body.get("data", {}).get("items", [])
    print(f"Prefs list -> {status}  count={len(items)}")
    ok &= status == 200 and any(i["category"] == "pc" for i in items)

    print()
    print("All checks passed." if ok else "Some checks FAILED.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
