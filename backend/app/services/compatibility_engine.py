"""
Deterministic PC compatibility engine.

Rules live in the `compatibility_rules` table. The expression grammar is
deliberately small (no eval, no LLM):

    <a_type>.<a_field> == <b_type>.<b_field>
    <a_type>.<a_field> != <b_type>.<b_field>
    <a_type>.<a_field> >= <b_type>.<b_field>        (and >, <=, <)
    <a_type>.<a_field> CONTAINS <b_type>.<b_field>
    NOT ( <a_type>.<a_field> CONTAINS <b_type>.<b_field> )

Each rule fires when its expression evaluates TRUE; the emitted status is the
rule's declared severity. Complementary PASS/ERROR rules are paired so exactly
one fires for any component set.
"""
import logging
import re
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import BadRequestError
from app.models import (
    CPU, Case, Cooler, GPU, Motherboard, PCComponent, PSU, Product,
    RAMKit, StorageDevice, CompatibilityRule,
)
from app.schemas.compatibility import (
    CompatibilityCheckResponse,
    CompatibilityRuleOut,
    RuleResult,
)

logger = logging.getLogger(__name__)

SPEC_TABLE_BY_COMPONENT_TYPE = {
    "cpu": CPU,
    "gpu": GPU,
    "motherboard": Motherboard,
    "ram": RAMKit,
    "storage": StorageDevice,
    "psu": PSU,
    "case": Case,
    "cooler": Cooler,
}

# Expression grammar may use short aliases for component types.
ALIASES = {
    "mobo": "motherboard",
    "memory": "ram",
    "ssd": "storage",
}


def _resolve_type(name: str) -> str:
    key = name.lower()
    return ALIASES.get(key, key)


# ------------------------------------------------------------------ parser

_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(
        r"^\s*NOT\s*\(\s*(?P<a_type>[a-z_]+)\.(?P<a_field>[a-z_0-9]+)"
        r"\s+CONTAINS\s+"
        r"(?P<b_type>[a-z_]+)\.(?P<b_field>[a-z_0-9]+)\s*\)\s*$",
        re.IGNORECASE,
    ), "not_contains"),
    (re.compile(
        r"^\s*(?P<a_type>[a-z_]+)\.(?P<a_field>[a-z_0-9]+)"
        r"\s+CONTAINS\s+"
        r"(?P<b_type>[a-z_]+)\.(?P<b_field>[a-z_0-9]+)\s*$",
        re.IGNORECASE,
    ), "contains"),
    (re.compile(
        r"^\s*(?P<a_type>[a-z_]+)\.(?P<a_field>[a-z_0-9]+)\s*==\s*"
        r"(?P<b_type>[a-z_]+)\.(?P<b_field>[a-z_0-9]+)\s*$",
        re.IGNORECASE,
    ), "eq"),
    (re.compile(
        r"^\s*(?P<a_type>[a-z_]+)\.(?P<a_field>[a-z_0-9]+)\s*!=\s*"
        r"(?P<b_type>[a-z_]+)\.(?P<b_field>[a-z_0-9]+)\s*$",
        re.IGNORECASE,
    ), "neq"),
    (re.compile(
        r"^\s*(?P<a_type>[a-z_]+)\.(?P<a_field>[a-z_0-9]+)\s*>=\s*"
        r"(?P<b_type>[a-z_]+)\.(?P<b_field>[a-z_0-9]+)\s*$",
        re.IGNORECASE,
    ), "gte"),
    (re.compile(
        r"^\s*(?P<a_type>[a-z_]+)\.(?P<a_field>[a-z_0-9]+)\s*<=\s*"
        r"(?P<b_type>[a-z_]+)\.(?P<b_field>[a-z_0-9]+)\s*$",
        re.IGNORECASE,
    ), "lte"),
    (re.compile(
        r"^\s*(?P<a_type>[a-z_]+)\.(?P<a_field>[a-z_0-9]+)\s*>\s*"
        r"(?P<b_type>[a-z_]+)\.(?P<b_field>[a-z_0-9]+)\s*$",
        re.IGNORECASE,
    ), "gt"),
    (re.compile(
        r"^\s*(?P<a_type>[a-z_]+)\.(?P<a_field>[a-z_0-9]+)\s*<\s*"
        r"(?P<b_type>[a-z_]+)\.(?P<b_field>[a-z_0-9]+)\s*$",
        re.IGNORECASE,
    ), "lt"),
]


def parse_expression(expr: str) -> dict[str, str] | None:
    for pattern, op in _PATTERNS:
        m = pattern.match(expr)
        if m:
            g = m.groupdict()
            return {
                "op": op,
                "a_type": _resolve_type(g["a_type"]),
                "a_field": g["a_field"].lower(),
                "b_type": _resolve_type(g["b_type"]),
                "b_field": g["b_field"].lower(),
            }
    return None


# --------------------------------------------------------------- evaluator

def evaluate(
    parsed: dict[str, str],
    components: dict[str, dict[str, Any]],
) -> bool | None:
    a_dict = components.get(parsed["a_type"])
    b_dict = components.get(parsed["b_type"])
    if not a_dict or not b_dict:
        return None

    a_val = a_dict.get(parsed["a_field"])
    b_val = b_dict.get(parsed["b_field"])
    if a_val is None or b_val is None:
        return None

    op = parsed["op"]
    try:
        if op == "eq":  return a_val == b_val
        if op == "neq": return a_val != b_val
        if op == "gt":  return a_val > b_val
        if op == "gte": return a_val >= b_val
        if op == "lt":  return a_val < b_val
        if op == "lte": return a_val <= b_val
        if op == "contains":
            return str(b_val).lower() in str(a_val).lower()
        if op == "not_contains":
            return str(b_val).lower() not in str(a_val).lower()
    except (TypeError, ValueError):
        return None
    return None


# -------------------------------------------------------------- rendering

_TEMPLATE_VAR = re.compile(r"\{([a-z_]+)\.([a-z_0-9]+)\}", re.IGNORECASE)


def render_template(template: str, components: dict[str, dict[str, Any]]) -> str:
    def _sub(m: re.Match[str]) -> str:
        t = _resolve_type(m.group(1))
        f = m.group(2).lower()
        v = components.get(t, {}).get(f)
        return str(v) if v is not None else "?"
    return _TEMPLATE_VAR.sub(_sub, template)


# ----------------------------------------------------------------- engine

class CompatibilityEngine:
    def check(
        self,
        db: Session,
        component_ids: list[int],
    ) -> CompatibilityCheckResponse:
        components = self._load_components(db, component_ids)

        unresolved = [cid for cid in component_ids if cid not in self._resolved_ids]
        if unresolved:
            raise BadRequestError(
                f"PC component id(s) not found: {unresolved}",
                details=[{"unresolved_ids": unresolved}],
            )

        rules = list(
            db.scalars(
                select(CompatibilityRule).order_by(
                    CompatibilityRule.component_a_type,
                    CompatibilityRule.component_b_type,
                    CompatibilityRule.rule_key,
                )
            )
        )

        results: list[RuleResult] = []
        applicable = 0
        skipped_unknown_expr: list[str] = []

        for rule in rules:
            parsed = parse_expression(rule.expression)
            if not parsed:
                skipped_unknown_expr.append(rule.rule_key)
                logger.warning("Skipping unparseable rule %s: %r", rule.rule_key, rule.expression)
                continue

            a_present = parsed["a_type"] in components
            b_present = parsed["b_type"] in components
            if not (a_present and b_present):
                continue

            applicable += 1
            outcome = evaluate(parsed, components)
            if outcome is not True:
                continue

            message = render_template(rule.explanation_template, components)
            results.append(
                RuleResult(
                    rule_key=rule.rule_key,
                    status=rule.rule_type,
                    component_a_type=rule.component_a_type,
                    component_b_type=rule.component_b_type,
                    message=message,
                )
            )

        summary = {"pass": 0, "warning": 0, "error": 0}
        for r in results:
            key = r.status.lower()
            if key in summary:
                summary[key] += 1

        if summary["error"] > 0:
            overall = "ERROR"
        elif summary["warning"] > 0:
            overall = "WARNING"
        else:
            overall = "PASS"

        rules_types = {r.component_a_type for r in rules} | {r.component_b_type for r in rules}
        missing_types = sorted(t for t in rules_types if _resolve_type(t) not in components)

        return CompatibilityCheckResponse(
            overall_status=overall,
            results=results,
            summary=summary,
            meta={
                "components_resolved": sorted(components.keys()),
                "components_missing": missing_types,
                "rules_considered": len(rules),
                "rules_applicable": applicable,
                "rules_fired": len(results),
                "skipped_unparseable_rules": skipped_unknown_expr,
            },
        )

    def list_rules(self, db: Session) -> list[CompatibilityRuleOut]:
        rules = db.scalars(select(CompatibilityRule).order_by(CompatibilityRule.rule_key)).all()
        return [CompatibilityRuleOut(
            rule_key=r.rule_key,
            component_a_type=r.component_a_type,
            component_b_type=r.component_b_type,
            rule_type=r.rule_type,
            expression=r.expression,
            explanation_template=r.explanation_template,
            version=r.version,
        ) for r in rules]

    def _load_components(
        self,
        db: Session,
        component_ids: list[int],
    ) -> dict[str, dict[str, Any]]:
        self._resolved_ids: set[int] = set()
        out: dict[str, dict[str, Any]] = {}

        for cid in component_ids:
            comp = db.scalar(select(PCComponent).where(PCComponent.id == cid))
            if not comp:
                continue
            product = db.scalar(select(Product).where(Product.id == comp.product_id))

            data: dict[str, Any] = {
                "id": comp.id,
                "component_type": comp.component_type,
                "product_id": product.id if product else None,
                "brand": product.brand if product else "",
                "model": product.model if product else "",
                "price_inr": float(product.price_inr) if product else 0.0,
                "tdp_w": comp.tdp_w,
                "performance_score": float(comp.performance_score) if comp.performance_score is not None else None,
            }

            spec_model = SPEC_TABLE_BY_COMPONENT_TYPE.get(comp.component_type)
            if spec_model is not None:
                spec = db.scalar(select(spec_model).where(spec_model.pc_component_id == comp.id))
                if spec is not None:
                    for col in spec.__table__.columns:
                        data[col.name] = getattr(spec, col.name)

            out[comp.component_type] = data
            self._resolved_ids.add(cid)

        return out


engine = CompatibilityEngine()
