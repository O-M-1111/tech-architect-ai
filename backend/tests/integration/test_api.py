"""Integration tests hitting the HTTP API against the seeded test DB."""
import pytest

pytestmark = pytest.mark.integration


class TestHealth:
    def test_health_ok(self, client):
        r = client.get("/api/health")
        assert r.status_code == 200
        assert r.json()["data"]["status"] == "ok"


class TestCategories:
    def test_list_returns_all_seeded(self, client):
        r = client.get("/api/categories")
        assert r.status_code == 200
        slugs = {c["slug"] for c in r.json()["data"]}
        for expected in ["pc", "smartphone", "monitor", "headphone", "speaker", "tv",
                         "laptop", "keyboard", "mouse"]:
            assert expected in slugs


class TestProducts:
    def test_list_by_category(self, client):
        r = client.get("/api/products?category=smartphone")
        assert r.status_code == 200
        for p in r.json()["data"]:
            assert p["category_slug"] == "smartphone"

    def test_detail_has_spec(self, client):
        r = client.get("/api/products/19")
        assert r.status_code in (200, 404)  # ID may not exist
        if r.status_code == 200:
            assert "spec" in r.json()["data"]

    def test_missing_returns_404_envelope(self, client):
        r = client.get("/api/products/999999")
        assert r.status_code == 404
        assert r.json()["error"]["code"] == "NOT_FOUND"

    def test_validation_error(self, client):
        r = client.get("/api/products?price_min=abc")
        assert r.status_code == 422
        assert r.json()["error"]["code"] == "VALIDATION_ERROR"


class TestPCComponents:
    def test_list_cpus(self, client):
        r = client.get("/api/pc-components?component_type=cpu")
        assert r.status_code == 200
        for c in r.json()["data"]:
            assert c["component_type"] == "cpu"


class TestRecommendation:
    def test_smartphone_ok(self, client):
        r = client.post("/api/recommendation/smartphone", json={
            "budget_max": 30000, "primary_usage": ["Gaming"], "limit": 2,
        })
        assert r.status_code == 200
        data = r.json()["data"]
        assert len(data["results"]) > 0
        for x in data["results"]:
            assert "score_breakdown" in x

    def test_pc_requires_component_type(self, client):
        r = client.post("/api/recommendation/pc", json={"limit": 2})
        assert r.status_code == 400
        assert r.json()["error"]["code"] == "BAD_REQUEST"

    def test_unknown_category_404(self, client):
        r = client.post("/api/recommendation/nonsense", json={"limit": 2})
        assert r.status_code == 404


class TestNewCategories:
    @pytest.mark.parametrize("category,budget", [
        ("laptop", 100000), ("keyboard", 15000), ("mouse", 10000),
    ])
    def test_recommendation_ok(self, client, category, budget):
        r = client.post(f"/api/recommendation/{category}", json={
            "budget_max": budget, "primary_usage": ["Gaming"], "limit": 3,
        })
        assert r.status_code == 200
        data = r.json()["data"]
        assert len(data["results"]) > 0
        for x in data["results"]:
            assert float(x["price_inr"]) <= budget
            assert x["score_breakdown"]

    def test_laptop_detail_has_spec(self, client):
        listing = client.get("/api/products?category=laptop&limit=1")
        pid = listing.json()["data"][0]["id"]
        r = client.get(f"/api/products/{pid}")
        assert r.status_code == 200
        spec = r.json()["data"]["spec"]
        assert spec["cpu"] and spec["ram_gb"] and spec["battery_wh"]

    def test_setup_includes_peripherals(self, client):
        r = client.post("/api/setup/build", json={
            "budget": 150000, "primary_usage": ["Gaming"], "resolution": "1440p",
            "ram_gb": 16, "storage_gb": 1000, "mode": "balanced",
        })
        assert r.status_code == 200
        data = r.json()["data"]
        assert "keyboard" in data["included_categories"]
        assert "mouse" in data["included_categories"]
        cats = {p["category"] for p in data["products"]}
        assert "keyboard" in cats and "mouse" in cats


class TestCompatibility:
    def test_full_am5_build_passes(self, client):
        r = client.post("/api/compatibility/check", json={
            "component_ids": [1, 7, 9, 4, 13, 15, 17],
        })
        assert r.status_code == 200
        data = r.json()["data"]
        assert data["overall_status"] == "PASS"
        assert data["summary"]["error"] == 0

    def test_socket_mismatch_errors(self, client):
        r = client.post("/api/compatibility/check", json={
            "component_ids": [1, 8],
        })
        assert r.status_code == 200
        assert r.json()["data"]["overall_status"] == "ERROR"

    def test_invalid_id_400(self, client):
        r = client.post("/api/compatibility/check", json={"component_ids": [999999]})
        assert r.status_code == 400

    def test_empty_list_422(self, client):
        r = client.post("/api/compatibility/check", json={"component_ids": []})
        assert r.status_code == 422


class TestOptimization:
    def test_returns_builds(self, client):
        r = client.post("/api/optimization/optimize", json={
            "budget": 100000, "primary_usage": ["Gaming"], "resolution": "1440p",
            "ram_gb": 32, "storage_gb": 1000, "modes": ["balanced"],
        })
        assert r.status_code == 200
        builds = r.json()["data"]["builds"]
        assert len(builds) >= 1
        for b in builds:
            assert float(b["total_price_inr"]) <= 100000

    def test_impossible_budget_empty(self, client):
        r = client.post("/api/optimization/optimize", json={
            "budget": 3000, "primary_usage": ["Gaming"], "resolution": "1440p",
        })
        assert r.status_code == 200
        assert r.json()["data"]["builds"] == []


class TestMLGate:
    def test_ml_status_not_ready(self, client):
        r = client.get("/api/performance/ml/status")
        assert r.status_code == 200
        # Seed data is all illustrative; ML must refuse to be ready
        assert r.json()["data"]["ready"] is False


class TestBottleneck:
    def test_returns_verdict(self, client):
        r = client.post("/api/bottleneck/analyze", json={
            "component_ids": [2, 6, 9, 11],
            "resolution": "1440p",
            "primary_usage": ["Gaming"],
        })
        assert r.status_code == 200
        data = r.json()["data"]
        assert data["verdict"] in {
            "Balanced", "CPU Limited", "GPU Limited",
            "Memory Limited", "Storage Limited", "Potential Bottleneck",
        }
        assert any("heuristic" in n.lower() for n in data["notes"])


class TestAssistant:
    def test_unknown_intent_short_circuits(self, client):
        r = client.post("/api/assistant/ask", json={"query": "the meaning of life"})
        assert r.status_code == 200
        data = r.json()["data"]
        assert data["intent"] == "unknown"
        assert data["llm_used"] is False
        assert len(data["facts"]) == 0


class TestCompare:
    def test_two_phones(self, client):
        # Resolve IDs dynamically so the test survives catalog growth.
        listing = client.get("/api/products?category=smartphone&limit=2")
        assert listing.status_code == 200
        ids = [p["id"] for p in listing.json()["data"]]
        assert len(ids) == 2
        r = client.post("/api/compare/products", json={"product_ids": ids})
        assert r.status_code == 200
        assert r.json()["data"]["category_slug"] == "smartphone"
