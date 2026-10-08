"""
Deterministic fact retrievers, one per intent.

Every retriever reads from the DB via the Phase 11-15 engines. No retriever
calls an LLM. Each fact carries a citation {type, id, label}.
"""
from decimal import Decimal
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CPU, GPU, PCComponent, Product
from app.schemas.assistant import Citation, RetrievedFact
from app.schemas.optimization import OptimizationRequest
from app.schemas.recommendation import RecommendationPreferences
from app.services.bottleneck_engine import engine as bottleneck_engine
from app.services.compatibility_engine import engine as compat_engine
from app.services.optimization_engine import engine as optimize_engine
from app.services.pc_loader import load_build_parts
from app.services.performance_engine import engine as perf_engine
from app.services.recommendation import engine as rec_engine


def _format_inr(v: float | Decimal) -> str:
    return f"Rs {int(float(v)):,}"


def _product_citation(product_id: int, brand: str, model: str, ctype: str | None = None) -> Citation:
    label = f"{brand} {model}"
    if ctype:
        label = f"{ctype.upper()}: {label}"
    return Citation(type="product", id=str(product_id), label=label)


def _rule_citation(rule_key: str, status: str) -> Citation:
    return Citation(type="rule", id=rule_key, label=f"{rule_key} ({status})")


def _gpu_facts_and_citations(db: Session, gpu_component_id: int) -> tuple[list[RetrievedFact], list[Citation]]:
    comp = db.scalar(select(PCComponent).where(PCComponent.id == gpu_component_id))
    if not comp or comp.component_type != "gpu":
        return [], []

    product = db.scalar(select(Product).where(Product.id == comp.product_id))
    spec = db.scalar(select(GPU).where(GPU.pc_component_id == comp.id))
    if not product or not spec:
        return [], []

    citation = _product_citation(product.id, product.brand, product.model, "gpu")
    facts = [
        RetrievedFact(key="gpu.name", value=f"{product.brand} {product.model}", citation=citation),
        RetrievedFact(key="gpu.price", value=_format_inr(product.price_inr), citation=citation),
        RetrievedFact(key="gpu.vram_gb", value=f"{spec.vram_gb} GB", citation=citation),
        RetrievedFact(key="gpu.tdp_w", value=f"{spec.tdp_w} W", citation=citation),
        RetrievedFact(key="gpu.recommended_psu_w", value=f"{spec.recommended_psu_w} W", citation=citation),
        RetrievedFact(
            key="gpu.perf_class",
            value=f"1080p={spec.perf_1080p} / 1440p={spec.perf_1440p} / 4K={spec.perf_4k}",
            citation=citation,
        ),
    ]
    return facts, [citation]


def retrieve_why_gpu(db: Session, ctx) -> tuple[list[RetrievedFact], list[Citation]]:
    gpu_id = ctx.gpu_component_id
    if not gpu_id and ctx.component_ids:
        try:
            parts = load_build_parts(db, ctx.component_ids)
            if "gpu" in parts:
                gpu_id = parts["gpu"].pc_component_id
        except Exception:
            pass
    if not gpu_id:
        return [], []

    facts, citations = _gpu_facts_and_citations(db, gpu_id)

    if ctx.component_ids:
        try:
            compat = compat_engine.check(db, ctx.component_ids)
            facts.append(RetrievedFact(
                key="build.compatibility",
                value=f"{compat.overall_status} ({compat.summary['pass']} PASS, {compat.summary['warning']} WARNING, {compat.summary['error']} ERROR)",
            ))
            for r in compat.results[:3]:
                c = _rule_citation(r.rule_key, r.status)
                facts.append(RetrievedFact(key=f"compat.{r.rule_key}", value=r.message, citation=c))
                citations.append(c)
        except Exception:
            pass

        try:
            bottleneck = bottleneck_engine.analyze(
                db, ctx.component_ids, ctx.resolution or "1440p", ctx.primary_usage or ["Gaming"]
            )
            facts.append(RetrievedFact(key="build.bottleneck", value=bottleneck["summary"]))
        except Exception:
            pass

    if ctx.budget:
        try:
            recs = rec_engine.recommend(
                db, "pc",
                RecommendationPreferences(
                    budget_max=Decimal(str(ctx.budget)),
                    primary_usage=ctx.primary_usage or ["Gaming"],
                    min_specs={"component_type": "gpu", "resolution": ctx.resolution or "1440p"},
                    limit=3,
                ),
            )
            for r in recs.results:
                c = Citation(type="product", id=str(r.id), label=f"{r.brand} {r.model}")
                facts.append(RetrievedFact(
                    key=f"recommendation.gpu.#{r.rank}",
                    value=f"{r.brand} {r.model} - score {r.score}, {_format_inr(r.price_inr)}",
                    citation=c,
                ))
                citations.append(c)
        except Exception:
            pass

    return facts, citations


def retrieve_why_cpu(db: Session, ctx) -> tuple[list[RetrievedFact], list[Citation]]:
    cpu_id = None
    if ctx.component_ids:
        try:
            parts = load_build_parts(db, ctx.component_ids)
            if "cpu" in parts:
                cpu_id = parts["cpu"].pc_component_id
        except Exception:
            pass
    if not cpu_id:
        return [], []

    comp = db.scalar(select(PCComponent).where(PCComponent.id == cpu_id))
    if not comp:
        return [], []
    product = db.scalar(select(Product).where(Product.id == comp.product_id))
    spec = db.scalar(select(CPU).where(CPU.pc_component_id == comp.id))
    if not product or not spec:
        return [], []

    citation = _product_citation(product.id, product.brand, product.model, "cpu")
    facts = [
        RetrievedFact(key="cpu.name", value=f"{product.brand} {product.model}", citation=citation),
        RetrievedFact(key="cpu.price", value=_format_inr(product.price_inr), citation=citation),
        RetrievedFact(key="cpu.socket", value=spec.socket, citation=citation),
        RetrievedFact(key="cpu.cores_threads", value=f"{spec.cores}C / {spec.threads}T", citation=citation),
        RetrievedFact(key="cpu.boost_ghz", value=f"{spec.boost_clock_ghz} GHz", citation=citation),
        RetrievedFact(key="cpu.tdp_w", value=f"{spec.tdp_w} W", citation=citation),
    ]
    return facts, [citation]


def retrieve_why_build(db: Session, ctx) -> tuple[list[RetrievedFact], list[Citation]]:
    if not ctx.component_ids:
        return [], []
    facts: list[RetrievedFact] = []
    citations: list[Citation] = []

    try:
        parts = load_build_parts(db, ctx.component_ids)
    except Exception:
        return [], []

    for ctype, part in parts.items():
        c = _product_citation(part.product_id, part.brand, part.model, ctype)
        facts.append(RetrievedFact(
            key=f"build.{ctype}",
            value=f"{part.brand} {part.model} - {_format_inr(part.price)}",
            citation=c,
        ))
        citations.append(c)

    total = sum(p.price for p in parts.values())
    facts.append(RetrievedFact(key="build.total", value=_format_inr(total)))

    try:
        perf = perf_engine.estimate(
            db, ctx.component_ids, ctx.resolution or "1440p", ctx.primary_usage or ["Gaming"]
        )
        facts.append(RetrievedFact(
            key="build.performance",
            value=f"score {perf['performance_score']} ({perf['tier']}) at {perf['resolution'].upper()}",
        ))
    except Exception:
        pass

    try:
        compat = compat_engine.check(db, ctx.component_ids)
        facts.append(RetrievedFact(
            key="build.compatibility",
            value=f"{compat.overall_status} ({compat.summary['pass']} PASS, {compat.summary['error']} ERROR)",
        ))
        for r in compat.results:
            c = _rule_citation(r.rule_key, r.status)
            facts.append(RetrievedFact(key=f"compat.{r.rule_key}", value=r.message, citation=c))
            citations.append(c)
    except Exception:
        pass

    return facts, citations


def retrieve_monitor_for_gpu(db: Session, ctx) -> tuple[list[RetrievedFact], list[Citation]]:
    if not ctx.gpu_component_id and ctx.component_ids:
        try:
            parts = load_build_parts(db, ctx.component_ids)
            if "gpu" in parts:
                ctx.gpu_component_id = parts["gpu"].pc_component_id
        except Exception:
            pass
    if not ctx.gpu_component_id:
        return [], []

    comp = db.scalar(select(PCComponent).where(PCComponent.id == ctx.gpu_component_id))
    if not comp:
        return [], []
    product = db.scalar(select(Product).where(Product.id == comp.product_id))
    spec = db.scalar(select(GPU).where(GPU.pc_component_id == comp.id))
    if not product or not spec:
        return [], []

    if spec.perf_4k >= 60:
        target_res, target_hz = "4K", 144
    elif spec.perf_1440p >= 80:
        target_res, target_hz = "1440p", 165
    elif spec.perf_1440p >= 60:
        target_res, target_hz = "1440p", 144
    else:
        target_res, target_hz = "1080p", 144

    gpu_citation = _product_citation(product.id, product.brand, product.model, "gpu")
    facts = [
        RetrievedFact(key="gpu.name", value=f"{product.brand} {product.model}", citation=gpu_citation),
        RetrievedFact(key="target.resolution", value=target_res),
        RetrievedFact(key="target.refresh_hz", value=f"{target_hz} Hz"),
    ]
    citations: list[Citation] = [gpu_citation]

    try:
        recs = rec_engine.recommend(
            db, "monitor",
            RecommendationPreferences(
                primary_usage=["Gaming"],
                min_specs={"resolution": target_res, "min_refresh_hz": 120},
                limit=3,
            ),
        )
        for r in recs.results:
            c = Citation(type="product", id=str(r.id), label=f"Monitor: {r.brand} {r.model}")
            facts.append(RetrievedFact(
                key=f"monitor.#{r.rank}",
                value=f"{r.brand} {r.model} - score {r.score}, {_format_inr(r.price_inr)}",
                citation=c,
            ))
            citations.append(c)
    except Exception:
        pass

    return facts, citations


def retrieve_phone_camera(db: Session, ctx) -> tuple[list[RetrievedFact], list[Citation]]:
    budget_max = Decimal(str(ctx.budget)) if ctx.budget else Decimal("50000")
    try:
        recs = rec_engine.recommend(
            db, "smartphone",
            RecommendationPreferences(
                budget_max=budget_max,
                primary_usage=["Camera"],
                limit=3,
            ),
        )
    except Exception:
        return [], []

    facts: list[RetrievedFact] = [
        RetrievedFact(key="query.budget", value=_format_inr(budget_max)),
        RetrievedFact(key="query.weights_used", value=str(recs.meta.get("weights_used", {}))),
    ]
    citations: list[Citation] = []
    for r in recs.results:
        c = Citation(type="product", id=str(r.id), label=f"{r.brand} {r.model}")
        camera_contrib = next((x for x in r.score_breakdown if x.key == "camera"), None)
        facts.append(RetrievedFact(
            key=f"phone.#{r.rank}",
            value=f"{r.brand} {r.model} - score {r.score}, {_format_inr(r.price_inr)}, camera={camera_contrib.raw if camera_contrib else 'n/a'}",
            citation=c,
        ))
        citations.append(c)
    return facts, citations


def retrieve_headphones_or_speakers(db: Session, ctx) -> tuple[list[RetrievedFact], list[Citation]]:
    facts = [
        RetrievedFact(key="criterion.portability", value="Speakers are typically stationary; headphones are personal and portable."),
        RetrievedFact(key="criterion.noise_isolation", value="Headphones (with ANC) isolate better; speakers can't isolate without disturbing others."),
        RetrievedFact(key="criterion.shared_listening", value="Speakers suit shared environments; headphones are single-listener."),
        RetrievedFact(key="criterion.room_fill", value="Speakers fill a room with sound; headphones produce a personal soundstage."),
        RetrievedFact(key="criterion.price_overlap", value="Budget headphones (Rs 8-30k) overlap with compact speakers (Rs 15-40k); high-end paths diverge."),
    ]
    if ctx.budget:
        facts.insert(0, RetrievedFact(key="query.budget", value=_format_inr(ctx.budget)))
    return facts, []


def retrieve_reduce_budget(db: Session, ctx) -> tuple[list[RetrievedFact], list[Citation]]:
    if not ctx.budget:
        return [], []
    try:
        result = optimize_engine.optimize(
            db,
            OptimizationRequest(
                budget=Decimal(str(ctx.budget)),
                primary_usage=ctx.primary_usage or ["Gaming"],
                resolution=ctx.resolution or "1440p",
                ram_gb=32,
                storage_gb=1000,
                modes=["min_cost"],
            ),
        )
    except Exception:
        return [], []

    facts: list[RetrievedFact] = []
    citations: list[Citation] = []
    for build in result.builds:
        facts.append(RetrievedFact(
            key=f"build.{build.mode}.total",
            value=f"{build.name} - {_format_inr(build.total_price_inr)} (perf {build.performance_score})",
        ))
        for comp in build.components:
            c = _product_citation(comp.product_id, comp.brand, comp.model, comp.component_type)
            facts.append(RetrievedFact(
                key=f"build.{build.mode}.{comp.component_type}",
                value=f"{comp.brand} {comp.model} - {_format_inr(comp.price_inr)}",
                citation=c,
            ))
            citations.append(c)
    return facts, citations


def retrieve_general(db: Session, ctx) -> tuple[list[RetrievedFact], list[Citation]]:
    facts = [
        RetrievedFact(key="platform.categories", value="PC, Smartphone, Monitor, Headphone, Speaker, TV"),
        RetrievedFact(key="platform.examples", value='Why this GPU?, Best camera phone under Rs 30,000, Which monitor for my RTX 4070?, Headphones or speakers?'),
    ]
    return facts, []


_RETRIEVERS = {
    "why_gpu": retrieve_why_gpu,
    "why_cpu": retrieve_why_cpu,
    "why_build": retrieve_why_build,
    "monitor_for_gpu": retrieve_monitor_for_gpu,
    "phone_camera": retrieve_phone_camera,
    "headphones_or_speakers": retrieve_headphones_or_speakers,
    "reduce_budget": retrieve_reduce_budget,
    "general_recommendation": retrieve_general,
}


def retrieve_for(intent_key: str, db: Session, ctx) -> tuple[list[RetrievedFact], list[Citation]]:
    fn = _RETRIEVERS.get(intent_key)
    if not fn:
        return [], []
    return fn(db, ctx)
