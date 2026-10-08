import json
import urllib.request

req = urllib.request.Request(
    "http://localhost:8000/api/optimization/optimize",
    data=json.dumps({
        "budget": 150000,
        "primary_usage": ["Gaming"],
        "resolution": "1440p",
        "ram_gb": 32,
        "storage_gb": 1000,
        "modes": ["balanced", "value", "performance", "min_cost"],
    }).encode(),
    headers={"Content-Type": "application/json"},
    method="POST",
)
with urllib.request.urlopen(req, timeout=15) as r:
    body = json.loads(r.read().decode())

data = body["data"]
print(f"valid_builds in pool: {data['meta'].get('valid_builds')}")
print()
for b in data["builds"]:
    gpu = next((c["model"] for c in b["components"] if c["component_type"] == "gpu"), "?")
    cpu = next((c["model"] for c in b["components"] if c["component_type"] == "cpu"), "?")
    print(f"{b['mode']:12s}  total=Rs {b['total_price_inr']:>10}  perf={b['performance_score']:>6}  GPU={gpu:20s}  CPU={cpu}")
