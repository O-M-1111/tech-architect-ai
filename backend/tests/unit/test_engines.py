"""Unit tests for the deterministic engines. No HTTP, no DB for most."""
import pytest

from app.services.compatibility_engine import parse_expression, evaluate, render_template
from app.services.recommendation.base_strategy import _norm_weights
from app.services.performance_engine import tier_for


pytestmark = pytest.mark.unit


class TestCompatibilityParser:
    def test_equality(self):
        p = parse_expression("cpu.socket == mobo.socket")
        assert p and p["op"] == "eq" and p["a_type"] == "cpu" and p["b_type"] == "motherboard"

    def test_inequality(self):
        p = parse_expression("cpu.socket != mobo.socket")
        assert p and p["op"] == "neq"

    def test_gte_precedence_over_gt(self):
        p = parse_expression("a.x >= b.y")
        assert p and p["op"] == "gte"

    def test_lte_precedence_over_lt(self):
        p = parse_expression("a.x <= b.y")
        assert p and p["op"] == "lte"

    def test_contains(self):
        p = parse_expression("case.form_factor_support CONTAINS mobo.form_factor")
        assert p and p["op"] == "contains"

    def test_not_contains_precedence(self):
        p1 = parse_expression("NOT ( a.x CONTAINS b.y )")
        p2 = parse_expression("a.x CONTAINS b.y")
        assert p1 and p1["op"] == "not_contains"
        assert p2 and p2["op"] == "contains"

    def test_unparseable_returns_none(self):
        assert parse_expression("this is not a rule") is None
        assert parse_expression("") is None
        assert parse_expression("a.x ** b.y") is None

    def test_alias_mobo_maps_to_motherboard(self):
        p = parse_expression("cpu.socket == mobo.socket")
        assert p and p["b_type"] == "motherboard"


class TestCompatibilityEvaluator:
    def test_eq_true(self):
        comps = {"cpu": {"socket": "AM5"}, "motherboard": {"socket": "AM5"}}
        assert evaluate(parse_expression("cpu.socket == mobo.socket"), comps) is True

    def test_eq_false(self):
        comps = {"cpu": {"socket": "AM5"}, "motherboard": {"socket": "LGA1700"}}
        assert evaluate(parse_expression("cpu.socket == mobo.socket"), comps) is False

    def test_contains_true(self):
        comps = {"case": {"form_factor_support": "ATX/M-ATX"}, "motherboard": {"form_factor": "M-ATX"}}
        assert evaluate(parse_expression("case.form_factor_support CONTAINS mobo.form_factor"), comps) is True

    def test_not_contains_true(self):
        comps = {"case": {"form_factor_support": "Mini-ITX"}, "motherboard": {"form_factor": "ATX"}}
        assert evaluate(parse_expression("NOT ( case.form_factor_support CONTAINS mobo.form_factor )"), comps) is True

    def test_missing_component_returns_none(self):
        comps = {"cpu": {"socket": "AM5"}}
        assert evaluate(parse_expression("cpu.socket == mobo.socket"), comps) is None


class TestTemplateRenderer:
    def test_substitutes_known_fields(self):
        comps = {"cpu": {"socket": "AM5"}, "motherboard": {"socket": "AM5"}}
        out = render_template("CPU {cpu.socket} mobo {mobo.socket}", comps)
        assert out == "CPU AM5 mobo AM5"

    def test_unknown_field_becomes_question_mark(self):
        out = render_template("Unknown: {cpu.nonexistent}", {"cpu": {"socket": "AM5"}})
        assert out == "Unknown: ?"


class TestWeightNormalization:
    def test_unnormalized(self):
        w = _norm_weights({"a": 3, "b": 1})
        assert abs(w["a"] - 0.75) < 1e-9
        assert abs(w["b"] - 0.25) < 1e-9

    def test_negative_clamped(self):
        w = _norm_weights({"a": -1, "b": 1})
        assert w["a"] == 0.0
        assert w["b"] == 1.0

    def test_all_zero_uniform(self):
        w = _norm_weights({"a": 0, "b": 0})
        assert abs(w["a"] - 0.5) < 1e-9
        assert abs(w["b"] - 0.5) < 1e-9


class TestPerformanceTier:
    def test_excellent(self):
        assert tier_for(95) == "Excellent"
        assert tier_for(90) == "Excellent"

    def test_very_good(self):
        assert tier_for(85) == "Very Good"

    def test_good(self):
        assert tier_for(75) == "Good"

    def test_fair(self):
        assert tier_for(65) == "Fair"

    def test_entry(self):
        assert tier_for(50) == "Entry"
