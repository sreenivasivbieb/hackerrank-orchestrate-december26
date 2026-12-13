"""Completed A/B analysis and proposed-test generation."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

from .engine import (
    Dataset,
    CaseView,
    _d,
    _idnum,
    _num,
    _pct,
    latest_report,
    previous_report,
)

CREATIVE_RE = re.compile(
    r"(recommend|propose|draft|sketch|write|suggest|specify|design|borrow)\b.{0,110}\b"
    r"(edit|creative|sentence|angle|opening|copy|version|keep|visible)|"
    r"\bwhat( exactly)? should .{0,50}(keep|change|test)|"
    r"\bnew creative\b|\bfollow-up\b|\btwo-arm\b|\bcontrolled test\b|"
    r"\b(single opening|opening edit|testable sentence|contrasting pair)\b",
    re.I,
)
_SLOT_TRIGGER = (
    r"\bboth arms can (?:report|settle)\b|"
    r"\bcan buy the\b.{0,60}\btest\b|"
    r"\bprice the\b.{0,80}\b(?:test|experiment)\b|"
    r"\bhave a result by\b|\bresult deadline\b|"
    r"\bfeasible slot\b|\bsettled result by\b"
)
_LANGUAGE_TRIGGER = (
    r"\bcredit to the (?:translation|language)\b|"
    r"\bwhether the \w+ version earned better\b|"
    r"\blanguage\b.{0,80}\b(?:credit|earned better)\b"
)
COMPARE_RE = re.compile(
    r"\b(completed|finished)\b(?![^.]{0,60}\b(checkout|order|purchase|payment)\b)"
    r"[^.]{0,60}\b(comparison|test)\b(?!-)|"
    r"\bobserved difference\b|\brecover the\b|\btest showed\b|"
    r"(propose|draft|design|sketch|run|recommend|write)\b.{0,70}\b(test|comparison|testable)|"
    r"\b(two-arm|A/B|controlled test|follow-up test|follow-up|testable sentence|justify switching|borrow that angle)\b|"
    + _SLOT_TRIGGER,
    re.I,
)
_BROAD_REFERENCE = (
    r"\bA/B\b|\bcomparison\b|\bexperiment\b|\breadout\b|\btrial\b|\bpilot\b|"
    r"\barms\b|\bobserved lift\b|\bhistorical result\b|\bpast readout\b|"
    r"\bwhat the (?:existing )?(?:comparison|readout|test|trial) supports\b|"
    r"\bcredits?\b[^.]{0,80}\b(?:improvement|lift|gain)\b|"
    r"\bwhat can we claim\b|\bcan be credited to\b|"
    r"\breported \w+ lift\b|\bchallenger result\b"
)
ANALYZED_RE = re.compile(
    r"\b(completed|finished)\b(?![^.]{0,60}\b(checkout|order|purchase|payment)\b)"
    r"[^.]{0,60}\b(comparison|test)\b(?!-)|"
    r"\bobserved difference\b|\brecover the\b|\btest showed\b|\buse the completed\b|"
    + _LANGUAGE_TRIGGER
    + "|"
    + _BROAD_REFERENCE,
    re.I,
)

TEST_MEDIA_RES = [
    re.compile(r"\$([\d.]+)\s+(?:of\s+)?media\s+(?:is\s+|for\s+)?(?:each|per)\s+arm", re.I),
    re.compile(r"media\s+(?:floor\s+is\s+)?\$([\d.]+)\s+(?:for|per)\s+(?:each|arm)", re.I),
    re.compile(r"\$([\d.]+)\s+of media for each arm", re.I),
    re.compile(r"media\s+is\s+\$([\d.]+)\s+per arm", re.I),
    # generic fallbacks for rephrased quotes ("$25 per arm", "each arm $25")
    re.compile(r"\$([\d.]+)\s+(?:per|for each|each)\s+arm\b", re.I),
    re.compile(r"each arm[^.$]{0,20}\$([\d.]+)", re.I),
]
TEST_FEE_RES = [
    re.compile(r"(?:setup|readout)[^.$]{0,40}\$([\d.]+)", re.I),
    re.compile(r"\$([\d.]+)\s+once\b", re.I),
]

FIXED_VOCAB = [
    ("delivery dates", r"delivery dates"),
    ("dates", r"\bdates\b"),
    ("audience", r"\baudience\b"),
    ("placement", r"\bplacement\b"),
    ("spend", r"\bspend\b"),
    ("copy", r"\bcopy\b"),
    ("CTA", r"\bCTA\b|\bbutton\b"),
    ("offer", r"\boffer\b"),
    ("caption", r"\bcaption\b"),
    ("video", r"\bvideo\b"),
    ("budget", r"\bbudget\b"),
]


ANALYZE_ONLY_RE = re.compile(
    r"say whether the proposed creative comparison should affect", re.I
)


def wants_creative(question: str) -> bool:
    q = question or ""
    # This phrasing asks for an analysis of a supplied comparison, not for a
    # new creative recommendation.
    if ANALYZE_ONLY_RE.search(q):
        return False
    return bool(CREATIVE_RE.search(q))


def wants_comparison(question: str) -> bool:
    return bool(COMPARE_RE.search(question or ""))


def wants_analyzed(question: str) -> bool:
    return bool(ANALYZED_RE.search(question or ""))


def parse_test_cost(question: str) -> tuple[float | None, float | None]:
    media = None
    for pattern in TEST_MEDIA_RES:
        m = pattern.search(question or "")
        if m:
            media = float(m.group(1))
            break
    fee = None
    for pattern in TEST_FEE_RES:
        m = pattern.search(question or "")
        if m:
            fee = float(m.group(1))
            break
    return media, fee


def _held_fixed(text: str) -> list[str]:
    out: list[str] = []
    for token, pattern in FIXED_VOCAB:
        if re.search(pattern, text or "", re.I) and token not in out:
            out.append(token)
    # prefer the most specific date token
    if "delivery dates" in out and "dates" in out:
        out.remove("dates")
    if "spend" in out and "budget" in out:
        out.remove("budget")
    return out


def _varied_sentence(sentence: str) -> list[str]:
    m = re.search(r"adds\s+(“[^”]+”)\s+before the original", sentence, re.I)
    if m:
        return [f"opening line {m.group(1)} versus original first sentence"]
    m = re.search(r"changed from (.+?) to (.+?)\.?$", sentence, re.I)
    if m:
        return [f"{m.group(1).strip()} versus {m.group(2).strip()}"]
    m = re.search(r"changed in both (.+?) and (.+?)\.?$", sentence, re.I)
    if m:
        return [m.group(1).strip(), m.group(2).strip()]
    m = re.search(r"changed (?:in|to) (.+?)\.?$", sentence, re.I)
    if m:
        return [m.group(1).strip()]
    if re.match(r"Added\b", sentence):
        return [sentence.rstrip(".")]
    # Language-only phrasing ("Primary ad copy language from English to
    # Telugu.") states the change without the word "changed".
    if re.search(r"\b(language|copy|CTA|button)\b", sentence, re.I):
        m = re.search(r"\bfrom (.+?) to (.+?)\.?$", sentence, re.I)
        if m:
            return [f"{m.group(1).strip()} versus {m.group(2).strip()}"]
    return []


def _varied_from_changed(changed: str) -> list[str]:
    text = (changed or "").strip()
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    # Skip narrative boilerplate and the "Arm B contains the change" scaffold.
    candidates = [
        s
        for s in sentences
        if not re.search(r"(this is the|arm [ab] (contains|received)|^the change\.?$)", s, re.I)
    ]
    if any(re.search(r"planned comparison changed", c, re.I) for c in candidates):
        return ["creative presentation"]
    # A test may vary several things (language and CTA); report each change.
    results: list[str] = []
    for sentence in candidates:
        if re.search(r"contains the change", sentence, re.I):
            continue
        for value in _varied_sentence(sentence):
            if value not in results:
                results.append(value)
    if results:
        return results
    chosen = candidates[-1] if candidates else (sentences[-1] if sentences else "")
    return [chosen] if chosen else ["creative variant"]


@dataclass
class ArmResult:
    arm_id: str
    delivery_id: str
    ad_id: str
    spend: float
    outcomes: int
    cost: float | None
    sec_value: float | None
    sec_status: str


def _arm_result(ds: Dataset, delivery_id: str, request: dict) -> ArmResult | None:
    delivery = ds.deliveries.get(delivery_id)
    if not delivery:
        return None
    as_of = request["as_of"]
    spend = _num(delivery.get("spend_usd")) or 0.0
    outcome = latest_report(
        ds.outcomes.get((delivery_id, request["success_event"]), []), as_of
    )
    outcomes = int(outcome.get("count") or 0) if outcome else 0
    secondary = latest_report(
        ds.secondary.get((delivery_id, request["secondary_metric"]), []), as_of
    )
    sec_value = None
    sec_status = "unavailable"
    if secondary is not None:
        num = secondary.get("numerator")
        den = int(secondary.get("denominator") or 0)
        if num is None:
            sec_status = "pending"
        elif den > 0:
            sec_value = _pct(int(num), den)
            settles = secondary.get("settles_on")
            sec_status = (
                "partial_window"
                if settles and settles > as_of
                else "confirmed"
            )
    cost = (spend / outcomes) if outcomes else None
    return ArmResult(
        arm_id="",
        delivery_id=delivery_id,
        ad_id=delivery.get("ad_id") or "",
        spend=spend,
        outcomes=outcomes,
        cost=cost,
        sec_value=sec_value,
        sec_status=sec_status,
    )


def analyzed_comparisons(ds: Dataset, case: CaseView) -> list[dict]:
    """Completed tests whose deliveries belong to this case's eligible scopes."""
    request = case.request
    as_of = request["as_of"]
    eligible = {s["scope_id"] for s in case.scopes if s.get("eligible")}
    comparisons: dict[str, dict] = {}
    for scope_id in eligible:
        for delivery in ds.deliveries_by_scope.get(scope_id, []):
            for row in ds.ab_by_delivery.get(delivery["delivery_id"], []):
                if (row.get("reported_on") or "") > as_of:
                    continue
                comparisons.setdefault(
                    row["comparison_id"],
                    {"rows": [], "reported_on": row.get("reported_on")},
                )["rows"].append(row)

    results: list[dict] = []
    for comparison_id, payload in sorted(comparisons.items()):
        rows = payload["rows"]
        arms: dict[str, list[str]] = {}
        for row in rows:
            arms.setdefault(row["arm_id"], []).append(row["delivery_id"])
        if len(arms) < 2:
            continue
        arm_results: list[ArmResult] = []
        for arm_id, delivery_ids in sorted(arms.items()):
            pooled_spend = 0.0
            pooled_outcomes = 0
            sec_num = 0
            sec_den = 0
            sec_pending = False
            for delivery_id in delivery_ids:
                result = _arm_result(ds, delivery_id, request)
                if not result:
                    continue
                pooled_spend += result.spend
                pooled_outcomes += result.outcomes
                sec = latest_report(
                    ds.secondary.get((delivery_id, request["secondary_metric"]), []),
                    as_of,
                )
                if sec is not None:
                    if sec.get("numerator") is None:
                        sec_pending = True
                    else:
                        sec_num += int(sec.get("numerator") or 0)
                        sec_den += int(sec.get("denominator") or 0)
            cost = (pooled_spend / pooled_outcomes) if pooled_outcomes else None
            sec_value = None if sec_pending else _pct(sec_num, sec_den)
            arm_results.append(
                ArmResult(
                    arm_id=arm_id,
                    delivery_id=",".join(delivery_ids),
                    ad_id=",".join(sorted({ds.deliveries[d]["ad_id"] for d in delivery_ids if d in ds.deliveries})),
                    spend=pooled_spend,
                    outcomes=pooled_outcomes,
                    cost=cost,
                    sec_value=sec_value,
                    sec_status="pending" if sec_pending else "confirmed",
                )
            )

        cheaper = min(
            [a for a in arm_results if a.cost is not None],
            key=lambda a: a.cost,
            default=None,
        )
        limit = _num(request.get("secondary_limit_pct"))
        op = request.get("secondary_operator") or "<="
        spends = [a.spend for a in arm_results]
        equal_spend = max(spends) - min(spends) <= 1.0 if spends else True
        parts = (
            [f"At ${arm_results[0].spend:.0f} per arm,"]
            if equal_spend
            else ["Eligible-scope arm spends differ;"]
        )
        for index, arm in enumerate(arm_results):
            label = arm.ad_id or arm.arm_id
            cost = f"${arm.cost:.0f}" if arm.cost is not None else "no settled cost"
            if arm.sec_value is None:
                sec = "secondary pending"
            else:
                verdict = ""
                if limit is not None:
                    passes = (
                        arm.sec_value <= limit if op == "<=" else arm.sec_value >= limit
                    )
                    verdict = " and passes" if passes else " and misses"
                sec = (
                    f"{arm.sec_value:.0f}% {request['secondary_metric'].replace('_', ' ')}"
                    f"{verdict} the {limit:g}% limit"
                    if limit is not None
                    else f"{arm.sec_value:.0f}% {request['secondary_metric'].replace('_', ' ')}"
                )
            spend_text = "" if equal_spend else f"${arm.spend:.0f} spend, "
            parts.append(
                f"{label} had {spend_text}{arm.outcomes} outcomes at {cost} each ({sec})"
                + ("." if index == len(arm_results) - 1 else ";")
            )
        finding = " ".join(parts)
        if cheaper:
            finding += f" {cheaper.ad_id or cheaper.arm_id} was cheaper per outcome."
            breaches = [
                a
                for a in arm_results
                if a.sec_value is not None
                and limit is not None
                and ((a.sec_value > limit) if op == "<=" else (a.sec_value < limit))
            ]
            if breaches:
                finding += " " + ", ".join(
                    f"{a.ad_id or a.arm_id} missed the {limit:g}% limit"
                    for a in breaches
                ) + "."
        # Arms describe the change from opposite sides; combine both texts so
        # a treatment-only sentence (e.g. the added opening line) is not lost.
        varied = _varied_from_changed(
            " ".join(sorted({r.get("changed_element") or "" for r in rows}))
        )
        held = _held_fixed(rows[0].get("held_fixed") or "")
        results.append(
            {
                "status": "analyzed",
                "comparison_id": comparison_id,
                "arms": sorted(arms),
                "varied": varied,
                "held_fixed": held or ["audience", "placement", "offer"],
                "finding": finding,
            }
        )
    return results


def element_kind(question: str) -> str:
    q = question or ""
    if re.search(r"\b(sentence|copy|headline|message|line|wording|word)\b", q, re.I):
        return "copy"
    if re.search(r"\b(opening|video|shot|scene|timestamp|footage|cut)\b", q, re.I):
        return "video"
    if re.search(r"\b(still|image|photo|visual|framing|picture|artwork|render|cup)\b", q, re.I):
        return "image"
    return "copy"


# --------------------------------------------------------------------------- #
# signed test-slot quotes (pricing + sample + timing in ad_limits reasons)
# --------------------------------------------------------------------------- #
_WORD_NUM = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
}
_MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11,
    "december": 12,
}
_MONTH_DAY_RE = re.compile(
    r"\b(January|February|March|April|May|June|July|August|September|"
    r"October|November|December)\s+(\d{1,2})\b",
    re.I,
)


def _word_or_int(token: str) -> int | None:
    token = (token or "").strip().lower()
    if token.isdigit():
        return int(token)
    return _WORD_NUM.get(token)


def _target_date(request: dict) -> date | None:
    """Date by which the test must report, named in the question if present."""
    year = int((request.get("as_of") or "2026")[:4])
    m = _MONTH_DAY_RE.search(request.get("question") or "")
    if m:
        try:
            return date(year, _MONTHS[m.group(1).lower()], int(m.group(2)))
        except ValueError:
            pass
    return _d(request.get("decision_deadline"))


def _signed_slot(case: CaseView, allocation_total: float) -> dict[str, Any] | None:
    """Parse a signed slot quote whose text carries cost, sample and timing.

    The quote instructs: result date = start (day zero) + full delivery days
    (needed users / users deliverable per day, rounded up) + review days.
    """
    request = case.request
    texts: list[str] = []
    for view in case.limits.values():
        for _limit_id, text in getattr(view, "reasons", []):
            looks_like_slot = (
                "per arm" in text.lower()
                and re.search(r"days after delivery", text, re.I)
                and re.search(r"\$[\d.]+", text)
                and re.search(
                    r"(deliver|assigned per arm|assign\s+\d+\s+per arm)", text, re.I
                )
            )
            if looks_like_slot and text not in texts:
                texts.append(text)
    if not texts:
        return None
    text = max(texts, key=len)

    review_m = re.search(r"allow\s+(\w+)\s+(?:more\s+)?days after delivery", text, re.I)
    review_days = _word_or_int(review_m.group(1)) if review_m else None
    if review_days is None:
        return None

    year = int((request.get("as_of") or "2026")[:4])
    start: date | None = None
    m = re.search(r"(?:test slot\s+(?:is|starts?(?:\s+on)?)|starts?\s+on|begins?(?:\s+on)?|Start)\s+(January|February|March|April|May|June|July|"
                  r"August|September|October|November|December)\s+(\d{1,2})", text, re.I)
    if m:
        try:
            start = date(year, _MONTHS[m.group(1).lower()], int(m.group(2)))
        except ValueError:
            start = None
    if start is None:
        m = re.search(r"begins\s+(\d{4}-\d{2}-\d{2})", text)
        if m:
            start = _d(m.group(1))
    if start is None:
        return None

    sentences = [x.strip() for x in re.split(r"(?<=[.!?])\s+", text) if x.strip()]
    slots: list[dict[str, Any]] = []
    slot_names = re.findall(r"\b([A-Z][a-z]+)\s+costs\s+\$[\d.]+\s+total", text)
    if len(slot_names) >= 2:
        for name in slot_names:
            seg = next((x for x in sentences if f"{name} costs" in x), "")
            cost_m = re.search(r"costs\s+\$([\d.]+)\s+total", seg, re.I)
            needs_m = re.search(r"needs\s+(\d+)", seg, re.I)
            avail_m = (
                re.search(r"has\s+(\d+)\s+(?:available|approved)", seg, re.I)
                or re.search(r"(\d+)\s+(?:available|approved)\s+(?:users|unique|per arm)", seg, re.I)
            )
            perday_m = re.search(r"deliver(?:s)?\s+(\d+)\s+per arm per day", seg, re.I)
            if not (cost_m and needs_m and avail_m and perday_m):
                continue
            slots.append({
                "name": name,
                "cost": float(cost_m.group(1)),
                "needs": int(needs_m.group(1)),
                "available": int(avail_m.group(1)),
                "per_day": int(perday_m.group(1)),
            })
    else:
        media_m = (
            re.search(r"media floor is\s+\$([\d.]+)\s+for each arm", text, re.I)
            or re.search(r"[Mm]edia is\s+\$([\d.]+)\s+per arm", text, re.I)
        )
        needs_m = (
            re.search(r"must book\s+(\d+)\s+distinct", text, re.I)
            or re.search(r"slot takes\s+(\d+)\s+unique", text, re.I)
            or re.search(r"(?:needs?|requires?|takes?)\s+(\d+)\s+(?:distinct|unique|eligible|assigned)", text, re.I)
            or re.search(r"(\d+)\s+(?:distinct|unique)\s+(?:eligible\s+)?(?:recipients|users|people)", text, re.I)
        )
        avail_m = re.search(r"(\d+)\s+available per arm", text, re.I)
        perday_m = (
            re.search(r"deliver(?:s)?\s+(\d+)\s+(?:per arm per day|users? per day|per day)", text, re.I)
            or re.search(r"(\d+)\s+assigned per arm per day", text, re.I)
            or re.search(r"assign\s+(\d+)\s+per arm each day", text, re.I)
        )
        if media_m and needs_m and avail_m and perday_m:
            fee_m = (
                re.search(r"setup is\s+\$([\d.]+)\s+once", text, re.I)
                or re.search(r"\$([\d.]+)\s+(?:setup|one-time charge)", text, re.I)
                or re.search(r"(?:setup|one-time)[^.$]{0,25}\$([\d.]+)", text, re.I)
            )
            fee = float(fee_m.group(1)) if fee_m else 0.0
            slots.append({
                "name": "signed slot",
                "cost": 2 * float(media_m.group(1)) + fee,
                "needs": int(needs_m.group(1)),
                "available": int(avail_m.group(1)),
                "per_day": int(perday_m.group(1)),
            })
    if not slots:
        return None

    target = _target_date(request)
    budget_for_test = max(0.0, (_num(request.get("budget_usd")) or 0.0) - allocation_total)
    for slot in slots:
        delivery_days = math.ceil(slot["needs"] / slot["per_day"]) if slot["per_day"] else 999
        slot["delivery_days"] = delivery_days
        slot["result_date"] = start + timedelta(days=delivery_days + review_days)
        slot["inventory_ok"] = slot["available"] >= slot["needs"]
        slot["timing_ok"] = target is None or slot["result_date"] <= target
        slot["budget_ok"] = slot["cost"] <= budget_for_test + 1e-9
        slot["feasible"] = bool(slot["inventory_ok"] and slot["timing_ok"] and slot["budget_ok"])

    feasible = [x for x in slots if x["feasible"]]
    if feasible:
        chosen = max(feasible, key=lambda x: (x["needs"], -x["cost"]))
    else:
        stocked = [x for x in slots if x["inventory_ok"]]
        pool = stocked or slots
        chosen = max(pool, key=lambda x: (x["needs"], -x["cost"]))
    return {
        "chosen": chosen,
        "slots": slots,
        "start": start,
        "target": target,
        "available_for_test": budget_for_test,
    }


def _slot_summary(slot: dict[str, Any]) -> str:
    return (
        f"{slot['name']}: ${slot['cost']:g} total, {slot['needs']} users per arm needed, "
        f"{slot['available']} available, {slot['per_day']} per arm per day, "
        f"settles {slot['result_date'].isoformat()}"
    )


def _slot_failure(slot: dict[str, Any], target: date | None) -> str:
    if not slot["inventory_ok"]:
        return (
            f"{slot['name']} has only {slot['available']} approved users per arm "
            f"against a {slot['needs']}-per-arm minimum"
        )
    if not slot["timing_ok"]:
        return f"{slot['name']} settles {slot['result_date'].isoformat()}, after the {target} deadline" if target else f"{slot['name']} misses the deadline"
    if not slot["budget_ok"]:
        return f"{slot['name']} exceeds the budget left after rollout"
    return f"{slot['name']} is feasible"


def _slot_explanation(info: dict[str, Any]) -> str:
    chosen = info["chosen"]
    target = info["target"]
    target_text = target.isoformat() if target else "the requested date"
    if len(info["slots"]) > 1:
        if chosen["feasible"]:
            others = [
                _slot_failure(x, target) for x in info["slots"] if x is not chosen
            ]
            suffix = f" ({'; '.join(others)})" if others else ""
            return (
                f" Use the {_slot_summary(chosen)}; it is the largest slot that fits "
                f"the {target_text} deadline, inventory and the "
                f"${info['available_for_test']:g} left after rollout.{suffix}"
            )
        failures = "; ".join(_slot_failure(x, target) for x in info["slots"])
        shortfalls = [
            f"{x['needs'] - x['available']} more approved users per arm for {x['name']}"
            for x in info["slots"] if not x["inventory_ok"]
        ]
        stocked_results = [x["result_date"] for x in info["slots"] if x["inventory_ok"]]
        if stocked_results:
            shortfalls.append(f"a readout on or after {min(stocked_results).isoformat()}")
        fix = " and ".join(shortfalls) if shortfalls else "a later readout"
        return f" No signed slot fits by {target_text}: {failures}. Feasibility requires {fix}."
    timing = "fits" if (chosen["timing_ok"] and chosen["inventory_ok"]) else "misses"
    budget = "fits" if chosen["budget_ok"] else "exceeds"
    return (
        f" Signed slot ({_slot_summary(chosen)}): timing {timing} the {target_text} "
        f"deadline and cost {budget} the ${info['available_for_test']:g} left after rollout."
    )


def proposed_comparison(
    case: CaseView,
    creative: list[dict],
    allocation_total: float,
    plan: Any = None,
) -> dict | None:
    request = case.request
    if not wants_comparison(request["question"]):
        return None
    objective = request.get("objective") or "cost_per_outcome"
    event = (request.get("success_event") or "outcome").replace("_", " ")
    secondary = (request.get("secondary_metric") or "secondary metric").replace("_", " ")
    limit = _num(request.get("secondary_limit_pct"))
    op = request.get("secondary_operator") or "<="
    limit_text = f"{limit:g}%" if limit is not None else "the limit"
    guardrail = "at or below" if op == "<=" else "at or above"

    if objective == "cost_per_outcome":
        primary_rule = f"cost per {event} falls"
    elif objective == "max_confirmed_outcomes":
        primary_rule = f"confirmed {event} outcomes rise"
    else:
        primary_rule = "net contribution per dollar rises"

    if creative:
        base = creative[0]
        ad_id = base.get("ad_variant_id") or ""
        element = base.get("element") or "creative"
    else:
        ad_id = ""
        if plan is not None and getattr(plan, "allocations", None):
            ad_id = plan.allocations[0].ad_id
        elif case.asked_ads:
            ad_id = case.asked_ads[0]
        element = {
            "copy": "primary copy",
            "image": "product image",
            "video": "video opening",
        }.get(element_kind(request["question"]), "creative element")

    if ad_id:
        arms = [
            f"A: current {ad_id} {element}",
            f"B: {ad_id} with the proposed {element} change",
        ]
    else:
        arms = ["A: current creative", "B: current creative with the proposed edit"]
    varied = [element]

    held = ["audience", "placement", "offer", "spend"]
    if element_kind(request["question"]) == "video":
        held = ["audience", "placement", "copy", "CTA", "offer", "spend"]

    comparison: dict[str, Any] = {
        "status": "proposed",
        "comparison_id": None,
        "arms": arms,
        "varied": varied,
        "held_fixed": held,
        "decision_rule": (
            f"Switch if {primary_rule} and {secondary} stays {guardrail} {limit_text} "
            "after both arms settle; keep the current version if the result is unclear."
        ),
    }

    slot_info = _signed_slot(case, allocation_total)
    if slot_info is not None:
        chosen = slot_info["chosen"]
        comparison["estimated_cost_usd"] = round(chosen["cost"], 2)
        comparison["available_for_test_usd"] = round(slot_info["available_for_test"], 2)
        comparison["fits_budget"] = bool(chosen["budget_ok"])
        comparison["fits_deadline"] = bool(chosen["timing_ok"] and chosen["inventory_ok"])
        comparison["decision_rule"] = (
            comparison["decision_rule"] + _slot_explanation(slot_info)
        )
    else:
        media, fee = parse_test_cost(request["question"])
        if media is not None:
            estimated = 2 * media + (fee or 0)
            available = max(0.0, (_num(request.get("budget_usd")) or 0.0) - allocation_total)
            comparison["estimated_cost_usd"] = round(estimated, 2)
            comparison["available_for_test_usd"] = round(available, 2)
            comparison["fits_budget"] = available >= estimated
    return comparison
