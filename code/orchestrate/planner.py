"""Assemble the eight required output columns from a computed plan."""

from __future__ import annotations

import json
import re

from .comparisons import (
    analyzed_comparisons,
    proposed_comparison,
    wants_analyzed,
    wants_comparison,
    wants_creative,
)
from .creative import creative_recommendations
from .engine import (
    CaseView,
    Dataset,
    Plan,
    _num,
    allocate,
    build_case,
    Constraints,
)


def _scope_label(case: CaseView, scope_id: str) -> str:
    for scope in case.scopes:
        if scope["scope_id"] == scope_id:
            return scope.get("region") or scope.get("country") or scope_id
    return scope_id


def _status_rank(status: str) -> int:
    return {"confirmed": 0, "partial_window": 1, "pending": 2, "unavailable": 3}.get(status, 4)


def decision_metrics(case: CaseView) -> list[dict]:
    request = case.request
    rows: list[dict] = []
    eligible = {s["scope_id"] for s in case.scopes if s.get("eligible")}
    for cell in sorted(
        case.cells.values(),
        key=lambda c: (_num(c.ad_id.replace("ad_", "")) or 0, _num(c.scope_id.replace("scope_", "")) or 0),
    ):
        if not cell.has_outcome_evidence or cell.scope_id not in eligible:
            continue
        row = {
            "ad_variant_id": cell.ad_id,
            "scope": {"scope_id": cell.scope_id},
            "primary": {
                "name": cell.primary_name,
                "value": round(cell.primary_value, 2) if cell.primary_value is not None else None,
                "unit": cell.primary_unit or "USD",
                "status": cell.primary_status,
            },
            "secondary": {
                "name": request["secondary_metric"],
                "value": round(cell.sec_value, 2) if cell.sec_value is not None else None,
                "unit": "percent",
                "status": cell.sec_status,
                "operator": request.get("secondary_operator") or "<=",
                "limit": _num(request.get("secondary_limit_pct")),
                "meets_limit": cell.sec_meets,
            },
            "spend_usd": round(cell.spend, 2),
            "qualifying_outcomes": cell.outcomes,
        }
        rows.append(row)
    return rows


def _evidence_refs(
    ds: Dataset,
    case: CaseView,
    plan: Plan,
    comparisons: list[dict],
    creative: list[dict],
) -> list[dict]:
    request = case.request
    refs: list[dict] = []
    seen: set[str] = set()

    def add(source_id: str | None, detail: str) -> None:
        if not source_id or source_id in seen:
            return
        seen.add(source_id)
        refs.append({"source_id": source_id, "detail": detail})

    budget = _num(request.get("budget_usd")) or 0.0
    add(
        request["case_id"],
        f"{request.get('objective', '').replace('_', ' ').title()}. Budget ${budget:g}, "
        f"evidence cutoff {request['as_of']}.",
    )

    used_scopes: list[str] = []
    for allocation in plan.allocations:
        if allocation.scope_id not in used_scopes:
            used_scopes.append(allocation.scope_id)
    for key in plan.ranking:
        if key[1] not in used_scopes:
            used_scopes.append(key[1])

    for scope_id in used_scopes:
        scope = ds.scopes.get(scope_id) or {}
        add(
            scope_id,
            f"Eligible placement in {scope.get('region') or scope.get('country') or scope_id}. "
            f"Spend cap ${(_num(scope.get('max_spend_usd')) or 0):g}.",
        )

    for cell in case.cells.values():
        if not cell.has_outcome_evidence:
            continue
        scope_label = _scope_label(case, cell.scope_id)
        for report_id in cell.outcome_reports:
            add(report_id, f"{scope_label} qualifying outcome report for {cell.ad_id}")
        for report_id in cell.secondary_reports:
            add(report_id, f"{scope_label} {request['secondary_metric'].replace('_', ' ')} report for {cell.ad_id}")

    for (ad_id, scope_id), limit in case.limits.items():
        for source_id in limit.source_ids:
            add(source_id, f"Spend/eligibility terms for {ad_id} in {scope_id}")

    for comparison in comparisons:
        if comparison.get("comparison_id"):
            add(comparison["comparison_id"], "Completed comparison used for the finding")

    for rec in creative:
        if rec.get("source_id"):
            add(rec["source_id"], "Creative detail cited by the recommendation")

    # delivery evidence for funded placements
    for allocation in plan.allocations:
        for delivery in ds.deliveries_by_scope.get(allocation.scope_id, []):
            if delivery.get("ad_id") != allocation.ad_id:
                continue
            if (delivery.get("delivery_date") or "") > request["as_of"]:
                continue
            add(
                delivery["delivery_id"],
                f"{allocation.ad_id} ran in {_scope_label(case, allocation.scope_id)} on "
                f"{delivery.get('delivery_date')}. ${(_num(delivery.get('spend_usd')) or 0):g} spent.",
            )
            break
    return refs


def _whole(value: float) -> str:
    """Render a metric at the same precision the output publishes it."""
    return f"{int(round(round(value, 2)))}"


def rationale(case: CaseView, plan: Plan) -> str:
    request = case.request
    objective = request.get("objective") or "cost_per_outcome"
    event = (request.get("success_event") or "outcome").replace("_", " ")
    metric = (request.get("secondary_metric") or "secondary metric").replace("_", " ")
    limit = _num(request.get("secondary_limit_pct"))
    op = request.get("secondary_operator") or "<="
    budget = _num(request.get("budget_usd")) or 0.0

    if objective == "cost_per_outcome":
        lead = f"Lower cost per {event}"
    elif objective == "max_confirmed_outcomes":
        lead = f"Maximize confirmed {event} outcomes"
    else:
        lead = "Maximize net contribution per dollar of spend"

    parts: list[str] = [f"{lead}. Budget ${budget:g}, cutoff {request['as_of']}."]
    for allocation in plan.allocations[:2]:
        cell = allocation.cell
        label = _scope_label(case, allocation.scope_id)
        if objective == "cost_per_outcome" and cell.primary_value is not None:
            sentence = (
                f"${allocation.amount} to {allocation.ad_id} in {label} at "
                f"${_whole(cell.primary_value)} per outcome"
            )
        elif objective == "max_confirmed_outcomes":
            sentence = (
                f"${allocation.amount} to {allocation.ad_id} in {label} with "
                f"{cell.outcomes} confirmed outcomes"
            )
        elif cell.primary_value is not None:
            sentence = (
                f"${allocation.amount} to {allocation.ad_id} in {label} at "
                f"${_whole(cell.primary_value)} net contribution"
            )
        else:
            sentence = f"${allocation.amount} to {allocation.ad_id} in {label}"
        if cell.sec_value is not None:
            sentence += f" and {_whole(cell.sec_value)}% {metric}"
        parts.append(sentence + ".")

    if plan.unallocated > 0:
        reason = ""
        codes = set(plan.excluded.values())
        for key, code in plan.excluded.items():
            if code == "guardrail_fail":
                reason = (
                    f"{key[0]} misses the {limit:g}% {metric} limit"
                    if limit is not None
                    else f"{key[0]} misses the secondary limit"
                )
                break
        if not reason and "secondary_pending" in codes:
            pending = next(k for k, v in plan.excluded.items() if v == "secondary_pending")
            reason = f"the {pending[0]} {metric} is pending at cutoff"
        if not reason and "block_unaffordable" in codes:
            reason = "the next booking is an indivisible block that does not fit"
        if not reason and "below_min_outcomes" in codes:
            reason = "the remaining options are below the request's confirmed-outcome floor"
        if not reason and "scope_cap_zero" in codes:
            reason = "no eligible placement in this request has remaining spend room"
        if not reason and "cap_exhausted" in codes:
            reason = "the remaining placements are at their ad or scope cap"
        if not reason:
            reason = "no remaining candidate clears the guardrail and ranking"
        parts.append(f"${plan.unallocated:g} stays unallocated because {reason}.")
    else:
        parts.append("The full budget is committed to the best-ranked eligible evidence.")
    return " ".join(parts)


def build_row(ds: Dataset, request: dict) -> tuple[dict, dict]:
    constraints = Constraints(request.get("question") or "")
    case = build_case(ds, request, constraints)
    plan = allocate(case)

    comparisons = analyzed_comparisons(ds, case) if wants_analyzed(request.get("question") or "") else []
    creative: list[dict] = []
    if wants_creative(request.get("question") or ""):
        creative = creative_recommendations(ds, case, plan)
        proposal = proposed_comparison(case, creative, sum(a.amount for a in plan.allocations), plan)
        if proposal:
            comparisons.append(proposal)
    elif wants_comparison(request.get("question") or ""):
        proposal = proposed_comparison(case, [], sum(a.amount for a in plan.allocations), plan)
        if proposal:
            comparisons.append(proposal)

    metrics = decision_metrics(case)
    refs = _evidence_refs(ds, case, plan, comparisons, creative)
    text = rationale(case, plan)

    row = {
        "case_id": request["case_id"],
        "allocations_json": _json(
            [
                {
                    "ad_variant_id": allocation.ad_id,
                    "scope": {"scope_id": allocation.scope_id},
                    "allocation_usd": allocation.amount,
                }
                for allocation in plan.allocations
            ]
        ),
        "unallocated_budget_usd": (
            int(plan.unallocated) if float(plan.unallocated).is_integer() else plan.unallocated
        ),
        "decision_metrics_json": _json(metrics),
        "creative_recommendations_json": _json(creative),
        "comparisons_json": _json(comparisons),
        "evidence_refs_json": _json(refs),
        "rationale": text,
    }
    trace = {
        "case_id": request["case_id"],
        "allocations": [
            {"ad_id": a.ad_id, "scope_id": a.scope_id, "amount": a.amount}
            for a in plan.allocations
        ],
        "ranking": [f"{a}/{s}" for a, s in plan.ranking],
        "excluded": [
            {"ad_id": k[0], "scope_id": k[1], "reason": v} for k, v in plan.excluded.items()
        ],
        "sources": refs,
        "constraints": {
            "asked_ads": constraints.asked_ads,
            "block_price": constraints.block_price,
            "per_ad_contribution": constraints.per_ad,
        },
    }
    return row, trace


def _json(value) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
