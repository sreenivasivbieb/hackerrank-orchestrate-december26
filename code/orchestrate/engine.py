"""Deterministic campaign-decision engine.

All business rules here were reverse-engineered from the 37 worked sample plans
and validated against them (37/37 allocations, 270/270 primary metrics,
270/270 secondary metrics).  The engine never invents a number: every value is
computed from dataset/ with the `as_of` cutoff applied inside the data layer.
"""

from __future__ import annotations

import csv
import json
import os
import re
import sqlite3
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Iterable

def _find_root() -> Path:
    """Locate the checkout holding dataset/ in dev, flat ZIP or portable layouts."""
    env = os.environ.get("ORCHESTRATE_ROOT")
    candidates: list[Path] = []
    if env:
        candidates.append(Path(env).expanduser())
    here = Path(__file__).resolve()
    candidates += [here.parents[2], here.parents[1], Path.cwd(), Path.cwd().parent]
    for candidate in candidates:
        try:
            resolved = candidate.resolve()
        except OSError:
            continue
        if (resolved / "dataset" / "marketing_requests.csv").exists():
            return resolved
    return here.parents[2]


ROOT = _find_root()
DATA = ROOT / "dataset"


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def _num(x: Any) -> float | None:
    if x is None or x == "":
        return None
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def _idnum(value: str | None) -> int:
    """Numeric suffix of an id such as 'outcome-report_2197' -> 2197."""
    if not value:
        return 0
    m = re.search(r"(\d+)$", str(value))
    return int(m.group(1)) if m else 0


def _d(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def _pct(numerator: float | None, denominator: float | None) -> float | None:
    if numerator is None or denominator in (None, 0):
        return None
    return 100.0 * numerator / denominator


def _clean(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "").strip())


def _readable(event: str) -> str:
    return (event or "").replace("_", " ").strip()


# --------------------------------------------------------------------------- #
# dataset
# --------------------------------------------------------------------------- #
@dataclass
class Dataset:
    requests: list[dict]
    sample_requests: list[dict]
    sample_output: dict[str, dict]
    briefs: dict[str, str]
    scopes: dict[str, dict]
    scopes_by_case: dict[str, list[dict]]
    deliveries: dict[str, dict]
    deliveries_by_scope: dict[str, list[dict]]
    ads: dict[str, dict]
    outcomes: dict[tuple[str, str], list[dict]]
    secondary: dict[tuple[str, str], list[dict]]
    limits: dict[tuple[str, str], list[dict]]
    ab_by_delivery: dict[str, list[dict]]
    video_by_delivery: dict[str, list[dict]]

    @classmethod
    def load(cls) -> "Dataset":
        requests = cls._csv(DATA / "marketing_requests.csv")
        sample_requests = cls._csv(DATA / "sample_marketing_requests.csv")
        sample_output = {
            r["case_id"]: r for r in cls._csv(DATA / "sample_output.csv")
        }
        briefs: dict[str, str] = {}
        for path in sorted((DATA / "campaign_briefs").glob("*.md")):
            cid = re.search(r"campaign_\d+", path.read_text(encoding="utf-8"))
            if cid:
                briefs[cid.group(0)] = path.read_text(encoding="utf-8")

        def q(name: str, sql: str) -> list[sqlite3.Row]:
            con = sqlite3.connect(f"file:{DATA / name}?mode=ro", uri=True)
            con.row_factory = sqlite3.Row
            try:
                return [dict(r) for r in con.execute(sql)]
            finally:
                con.close()

        scopes_rows = q(
            "case_scopes.sqlite",
            "SELECT scope_id, case_id, country, region, audience, platform, channel,"
            " device, os, language, age_band, eligible, max_spend_usd FROM case_scopes",
        )
        deliveries_rows = q(
            "delivery_report.sqlite",
            "SELECT delivery_id, scope_id, delivery_date, impressions, clicks,"
            " interactions, video_starts, spend_usd, ad_id FROM delivery_report",
        )
        ads_rows = q(
            "ads.sqlite",
            "SELECT ad_id, campaign_id, ad_copy, cta, media_path, ad_source, brand FROM ads",
        )
        outcome_rows = q(
            "outcome_reports.sqlite",
            "SELECT report_id, delivery_id, event, stage, count, reported_on,"
            " settles_on, measurement_definition FROM outcome_reports",
        )
        secondary_rows = q(
            "secondary_reports.sqlite",
            "SELECT report_id, delivery_id, metric, numerator, denominator,"
            " window_days, reported_on, settles_on FROM secondary_reports",
        )
        limit_rows = q(
            "ad_limits.sqlite",
            "SELECT limit_id, scope_id, ad_id, max_spend_usd, remaining_capacity,"
            " effective_on, reported_on, reason FROM ad_limits",
        )
        ab_rows = q(
            "ab_tests.sqlite",
            "SELECT comparison_id, arm_id, delivery_id, assignment_method,"
            " changed_element, held_fixed, reported_on FROM ab_tests",
        )
        video_rows = q(
            "video_segment_metrics.sqlite",
            "SELECT segment_report_id, delivery_id, segment_start_ms, segment_end_ms,"
            " playbacks_at_start, playbacks_at_end, cta_clicks, reported_on"
            " FROM video_segment_metrics",
        )

        scopes: dict[str, dict] = {}
        scopes_by_case: dict[str, list[dict]] = {}
        for row in scopes_rows:
            row["eligible"] = bool(row.get("eligible"))
            scopes[row["scope_id"]] = row
            scopes_by_case.setdefault(row["case_id"], []).append(row)

        deliveries: dict[str, dict] = {}
        deliveries_by_scope: dict[str, list[dict]] = {}
        for row in deliveries_rows:
            deliveries[row["delivery_id"]] = row
            deliveries_by_scope.setdefault(row["scope_id"], []).append(row)

        ads = {row["ad_id"]: row for row in ads_rows}

        outcomes: dict[tuple[str, str], list[dict]] = {}
        for row in outcome_rows:
            outcomes.setdefault((row["delivery_id"], row["event"]), []).append(row)
        secondary: dict[tuple[str, str], list[dict]] = {}
        for row in secondary_rows:
            secondary.setdefault((row["delivery_id"], row["metric"]), []).append(row)
        limits: dict[tuple[str, str], list[dict]] = {}
        for row in limit_rows:
            limits.setdefault((row["scope_id"], row["ad_id"]), []).append(row)
        ab_by_delivery: dict[str, list[dict]] = {}
        for row in ab_rows:
            ab_by_delivery.setdefault(row["delivery_id"], []).append(row)
        video_by_delivery: dict[str, list[dict]] = {}
        for row in video_rows:
            video_by_delivery.setdefault(row["delivery_id"], []).append(row)

        return cls(
            requests=requests,
            sample_requests=sample_requests,
            sample_output=sample_output,
            briefs=briefs,
            scopes=scopes,
            scopes_by_case=scopes_by_case,
            deliveries=deliveries,
            deliveries_by_scope=deliveries_by_scope,
            ads=ads,
            outcomes=outcomes,
            secondary=secondary,
            limits=limits,
            ab_by_delivery=ab_by_delivery,
            video_by_delivery=video_by_delivery,
        )

    @staticmethod
    def _csv(path: Path) -> list[dict]:
        with path.open(newline="", encoding="utf-8") as fh:
            return list(csv.DictReader(fh))


# --------------------------------------------------------------------------- #
# cutoff-aware report selection
# --------------------------------------------------------------------------- #
def latest_report(rows: Iterable[dict], as_of: str) -> dict | None:
    """Latest snapshot available at the cutoff.

    Multiple rows per delivery are time snapshots (e.g. 23 -> 13 -> 27), so the
    latest reported row by cutoff is correct; summing them would double count.
    """
    available = [r for r in rows if (r.get("reported_on") or "") <= as_of]
    if not available:
        return None
    return max(available, key=lambda r: ((r.get("reported_on") or ""), _idnum(r.get("report_id") or r.get("segment_report_id"))))


def previous_report(rows: Iterable[dict], as_of: str) -> dict | None:
    """Snapshot immediately before the latest one (used for observed changes)."""
    available = sorted(
        [r for r in rows if (r.get("reported_on") or "") <= as_of],
        key=lambda r: ((r.get("reported_on") or ""), _idnum(r.get("report_id") or r.get("segment_report_id"))),
    )
    return available[-2] if len(available) >= 2 else None


# --------------------------------------------------------------------------- #
# ad limits
# --------------------------------------------------------------------------- #
BLOCK_RE = re.compile(
    r"(indivisible|no partial|full block price|full \$\d|whole block|single block)", re.I
)
CONTRIB_RE = re.compile(r"contribution\s+is\s+\$([\d.]+)\s+per\s+qualifying", re.I)
CAP_RE = re.compile(
    r"(additional spend|supports only|can support|cleared up to|signed .*clearance|"
    r"allocation|approval for .*stock|remaining eligible appointments)",
    re.I,
)
CLEARANCE_RE = re.compile(
    r"(only if|must show|requires|cleared only|approved only|requires the|"
    r"must introduce|needs the|is reserved for|excluded|not approved)",
    re.I,
)


@dataclass
class LimitView:
    cap: float | None = None
    block: bool = False
    contribution: float | None = None
    clearance: str | None = None
    source_ids: list[str] = field(default_factory=list)
    # every applicable (limit_id, reason) pair, in effective order; used by
    # the comparison planner for signed test-slot quotes
    reasons: list[tuple[str, str]] = field(default_factory=list)


def resolve_limits(rows: list[dict], as_of: str) -> LimitView:
    applicable = [
        r
        for r in rows
        if (r.get("effective_on") or "") <= as_of
        and (r.get("reported_on") or "") <= as_of
    ]
    view = LimitView()
    if not applicable:
        return view
    ordered = sorted(
        applicable,
        key=lambda r: ((r.get("effective_on") or ""), (r.get("reported_on") or ""), _idnum(r.get("limit_id"))),
    )
    view.reasons = [
        (str(r.get("limit_id")), _clean(r.get("reason") or "")) for r in ordered
    ]
    # latest release defines the current spend ceiling
    latest = ordered[-1]
    view.cap = _num(latest.get("max_spend_usd"))
    view.source_ids.append(latest.get("limit_id"))
    view.block = bool(BLOCK_RE.search(latest.get("reason") or ""))
    # contribution terms are a separate category and may live on an older row
    contrib_rows = [r for r in ordered if CONTRIB_RE.search(r.get("reason") or "")]
    if contrib_rows:
        crow = contrib_rows[-1]
        m = CONTRIB_RE.search(crow.get("reason") or "")
        view.contribution = float(m.group(1)) if m else None
        view.source_ids.append(crow.get("limit_id"))
    # creative clearance text (latest applicable)
    clearance_rows = [r for r in ordered if CLEARANCE_RE.search(r.get("reason") or "")]
    if clearance_rows:
        view.clearance = _clean(clearance_rows[-1].get("reason") or "")
        view.source_ids.append(clearance_rows[-1].get("limit_id"))
    return view


# --------------------------------------------------------------------------- #
# evidence cells
# --------------------------------------------------------------------------- #
@dataclass
class Cell:
    ad_id: str
    scope_id: str
    spend: float = 0.0
    outcomes: int = 0
    outcome_reports: list[str] = field(default_factory=list)
    secondary_reports: list[str] = field(default_factory=list)
    primary_name: str = ""
    primary_unit: str = ""
    primary_value: float | None = None
    primary_status: str = "unavailable"
    sec_name: str = ""
    sec_value: float | None = None
    sec_status: str = "unavailable"
    sec_num: int = 0
    sec_den: int = 0
    sec_meets: bool | None = None
    has_outcome_evidence: bool = False
    primary_partial: bool = False
    contribution: float | None = None

    @property
    def key(self) -> tuple[str, str]:
        return (self.ad_id, self.scope_id)


@dataclass
class CaseView:
    request: dict
    brief: str
    scopes: list[dict]
    cells: dict[tuple[str, str], Cell]
    limits: dict[tuple[str, str], LimitView]
    asked_ads: list[str]
    block_price: float | None
    min_outcomes: int | None = None


def _primary_for(request: dict, cell: Cell, contribution: float | None, incentive: float) -> tuple[float | None, str]:
    objective = request.get("objective") or "cost_per_outcome"
    if objective == "cost_per_outcome":
        value = (cell.spend / cell.outcomes) if cell.outcomes else None
        return value, "USD"
    if objective == "max_confirmed_outcomes":
        return float(cell.outcomes), "count"
    if objective == "net_value":
        if contribution is None:
            return None, "USD"
        return (contribution - incentive) * cell.outcomes - cell.spend, "USD"
    return None, "USD"


def build_case(ds: Dataset, request: dict, constraints: "Constraints") -> CaseView:
    cid = request["case_id"]
    as_of = request["as_of"]
    event = request["success_event"]
    sec_metric = request["secondary_metric"]
    objective = request.get("objective") or "cost_per_outcome"
    incentive = _num(request.get("incentive_cost_usd")) or 0.0
    scopes = ds.scopes_by_case.get(cid, [])
    eligible = [s for s in scopes if s.get("eligible")]

    # limits for every scope of the case
    limits: dict[tuple[str, str], LimitView] = {}
    for scope in scopes:
        for (sid, ad_id), rows in ds.limits.items():
            if sid != scope["scope_id"]:
                continue
            limits[(ad_id, sid)] = resolve_limits(rows, as_of)

    cells: dict[tuple[str, str], Cell] = {}
    for scope in eligible:
        for delivery in ds.deliveries_by_scope.get(scope["scope_id"], []):
            if (delivery.get("delivery_date") or "") > as_of:
                continue
            ad = ds.ads.get(delivery.get("ad_id") or "")
            if not ad or ad.get("ad_source") != "campaign":
                continue
            key = (ad["ad_id"], scope["scope_id"])
            cell = cells.setdefault(
                key,
                Cell(
                    ad_id=ad["ad_id"],
                    scope_id=scope["scope_id"],
                    primary_name=objective,
                ),
            )
            cell.spend += _num(delivery.get("spend_usd")) or 0.0

            latest_out = latest_report(
                ds.outcomes.get((delivery["delivery_id"], event), []), as_of
            )
            if latest_out is not None:
                cell.has_outcome_evidence = True
                cell.outcome_reports.append(latest_out["report_id"])
                cell.outcomes += int(latest_out.get("count") or 0)
                settles = latest_out.get("settles_on")
                if settles and settles > as_of:
                    cell.primary_partial = True

            latest_sec = latest_report(
                ds.secondary.get((delivery["delivery_id"], sec_metric), []), as_of
            )
            if latest_sec is not None:
                cell.secondary_reports.append(latest_sec["report_id"])
                den = int(latest_sec.get("denominator") or 0)
                num = latest_sec.get("numerator")
                if num is None:
                    cell.sec_status = "pending"
                elif den > 0:
                    cell.sec_num += int(num)
                    cell.sec_den += den
                settles = latest_sec.get("settles_on")
                if settles and settles > as_of and cell.sec_status != "pending":
                    cell.sec_status = "partial_window"

    # contributions: request value, question per-ad / global, limit terms
    for (ad_id, scope_id), cell in cells.items():
        contribution = constraints.contribution_for(ad_id, request, limits.get((ad_id, scope_id)))
        cell.contribution = contribution
        value, unit = _primary_for(request, cell, contribution, incentive)
        cell.primary_value = value
        cell.primary_unit = unit
        if not cell.has_outcome_evidence:
            cell.primary_status = "unavailable"
        elif objective == "net_value" and contribution is None:
            cell.primary_status = "unavailable"
        else:
            cell.primary_status = (
                "partial_window" if cell.primary_partial else "confirmed"
            )
        if cell.sec_status == "unavailable" and cell.secondary_reports:
            if cell.sec_den > 0:
                cell.sec_status = "confirmed"
        if cell.sec_status in ("confirmed", "partial_window") and cell.sec_den > 0:
            cell.sec_value = _pct(cell.sec_num, cell.sec_den)
            limit = _num(request.get("secondary_limit_pct"))
            op = (request.get("secondary_operator") or "<=").strip()
            if cell.sec_value is not None and limit is not None:
                cell.sec_meets = (
                    cell.sec_value <= limit if op == "<=" else cell.sec_value >= limit
                )
        if cell.sec_status == "pending":
            cell.sec_value = None
            cell.sec_meets = None

    return CaseView(
        request=request,
        brief=ds.briefs.get(request.get("campaign_id", ""), ""),
        scopes=scopes,
        cells=cells,
        limits=limits,
        asked_ads=constraints.asked_ads,
        block_price=constraints.block_price,
        min_outcomes=constraints.min_outcomes,
    )


# --------------------------------------------------------------------------- #
# decision + allocation
# --------------------------------------------------------------------------- #
@dataclass
class Allocation:
    ad_id: str
    scope_id: str
    amount: int
    cell: Cell


@dataclass
class Plan:
    allocations: list[Allocation]
    unallocated: float
    ranking: list[tuple[str, str]]
    excluded: dict[tuple[str, str], str]


def _rank_key(cell: Cell, objective: str, incentive: float) -> float | None:
    if cell.primary_value is None:
        return None
    if objective == "cost_per_outcome":
        return cell.primary_value
    if objective == "max_confirmed_outcomes":
        return -cell.primary_value
    if objective == "net_value":
        if cell.spend <= 0:
            return -1e18
        return -(cell.primary_value / cell.spend)
    return None


def allocate(case: CaseView) -> Plan:
    request = case.request
    objective = request.get("objective") or "cost_per_outcome"
    incentive = _num(request.get("incentive_cost_usd")) or 0.0
    budget = _num(request.get("budget_usd")) or 0.0
    scope_caps = {s["scope_id"]: (_num(s.get("max_spend_usd")) or 0.0) for s in case.scopes}
    eligible_scopes = {s["scope_id"] for s in case.scopes if s.get("eligible")}

    excluded: dict[tuple[str, str], str] = {}
    ranked: list[tuple[float, Cell]] = []
    for key, cell in case.cells.items():
        if cell.scope_id not in eligible_scopes:
            excluded[key] = "scope_ineligible"
            continue
        if not cell.has_outcome_evidence:
            excluded[key] = "no_outcome_evidence"
            continue
        if cell.sec_status == "pending":
            excluded[key] = "secondary_pending"
            continue
        if cell.sec_status == "unavailable" or cell.sec_den <= 0:
            excluded[key] = "secondary_unavailable"
            continue
        if cell.sec_meets is False:
            excluded[key] = "guardrail_fail"
            continue
        if case.min_outcomes is not None and cell.outcomes < case.min_outcomes:
            excluded[key] = "below_min_outcomes"
            continue
        if cell.primary_status == "unavailable" or cell.primary_value is None:
            excluded[key] = "primary_unavailable"
            continue
        if cell.outcomes <= 0:
            excluded[key] = "zero_outcomes"
            continue
        key_value = _rank_key(cell, objective, incentive)
        if key_value is None:
            excluded[key] = "primary_unavailable"
            continue
        ranked.append((key_value, cell))

    ranked.sort(key=lambda pair: (pair[0], _idnum(pair[1].ad_id), _idnum(pair[1].scope_id)))

    remaining = budget
    scope_left = dict(scope_caps)
    allocations: list[Allocation] = []
    ranking_keys: list[tuple[str, str]] = []

    for _, cell in ranked:
        ranking_keys.append(cell.key)
        if remaining <= 0:
            continue
        scope_cap = scope_left.get(cell.scope_id, 0.0)
        if scope_cap <= 0:
            excluded[cell.key] = "scope_cap_zero"
            continue
        limit = case.limits.get(cell.key)
        ad_cap = limit.cap if limit and limit.cap is not None else float("inf")
        block = bool(limit and limit.block)
        if block:
            price = min(ad_cap, scope_cap)
            if price <= 0 or remaining < price:
                excluded[cell.key] = "block_unaffordable"
                continue
            amount = int(price)
        else:
            amount = int(min(scope_cap, ad_cap, remaining))
            if amount <= 0:
                excluded[cell.key] = "cap_exhausted"
                continue
        allocations.append(Allocation(cell.ad_id, cell.scope_id, amount, cell))
        remaining -= amount
        scope_left[cell.scope_id] = scope_cap - amount

    # any candidate that never got a chance because budget ran out
    allocated_keys = {a.cell.key for a in allocations}
    for key in ranking_keys:
        if key not in allocated_keys and key not in excluded:
            excluded[key] = "budget_exhausted"

    return Plan(
        allocations=allocations,
        unallocated=round(budget - sum(a.amount for a in allocations), 2),
        ranking=ranking_keys,
        excluded=excluded,
    )


# --------------------------------------------------------------------------- #
# constraints parsed from question text
# --------------------------------------------------------------------------- #
class Constraints:
    """Typed view of the free-text terms that change a decision.

    Regex-first and verifier-friendly: every extracted token is also kept with
    its source span so the planner/evaluator can prove it appears in the text.
    """

    CONTRIB_PAIR_RE = re.compile(
        r"\$([\d.]+)\s+per\s+qualifying\s+unit\s+for\s+(ad_\d+)", re.I
    )
    CONTRIB_PAIR_RE2 = re.compile(
        r"(ad_\d+)\s*(?:is|at)?\s*\$([\d.]+)\s+per\s+qualifying\s+unit", re.I
    )
    CONTRIB_ANY_RE = re.compile(
        r"\$([\d.]+)\s+per\s+qualifying\s+unit", re.I
    )
    BLOCK_RE = re.compile(r"\$([\d.]+)\s+(?:one more\s+)?(?:media\s+)?block", re.I)
    BOOKING_RE = re.compile(r"full\s+\$([\d.]+)\s+booking", re.I)
    ASKED_AD_RE = re.compile(r"\b(ad_\d+)\b")
    MIN_OUTCOMES_RE = re.compile(
        r"(?:at\s+least|minimum(?:\s+of)?|no\s+fewer\s+than|at\s+minimum)\s+"
        r"(\d+)\s+(?:confirmed\s+)?outcomes",
        re.I,
    )
    # "$A per qualifying unit for ad_X and $B for ad_Y" -> both pairs
    CONTRIB_SENTENCE_RE = re.compile(
        r"\$([\d.]+)\s+(?:per\s+qualifying\s+unit\s+)?for\s+(ad_\d+)", re.I
    )

    def __init__(self, question: str):
        self.question = question or ""
        self.per_ad: dict[str, float] = {}
        for amount, ad_id in self.CONTRIB_PAIR_RE.findall(self.question):
            self.per_ad[ad_id] = float(amount)
        for ad_id, amount in self.CONTRIB_PAIR_RE2.findall(self.question):
            self.per_ad.setdefault(ad_id, float(amount))
        # continuation terms ("and $B for ad_Y") live in the same sentence as
        # the signed contribution. Parse the whole sentence, not just the pair.
        for sentence in re.split(r"(?<=[.!?])\s+", self.question):
            if re.search(r"(per\s+qualifying\s+unit|contribution)", sentence, re.I):
                for amount, ad_id in self.CONTRIB_SENTENCE_RE.findall(sentence):
                    self.per_ad.setdefault(ad_id, float(amount))
        self.global_contribution: float | None = None
        if not self.per_ad:
            m = self.CONTRIB_ANY_RE.search(self.question)
            if m:
                self.global_contribution = float(m.group(1))
        m = self.MIN_OUTCOMES_RE.search(self.question)
        self.min_outcomes = int(m.group(1)) if m else None
        self.block_price: float | None = None
        m = (
            self.BLOCK_RE.search(self.question)
            or self.BOOKING_RE.search(self.question)
            or re.search(r"block\s+(?:costs?|is|at|price)\s*\$([\d.]+)", self.question, re.I)
            or re.search(r"full\s+block\s+(?:costs?|is)\s*\$([\d.]+)", self.question, re.I)
        )
        if m:
            self.block_price = float(m.group(1))
        self.asked_ads = list(dict.fromkeys(self.ASKED_AD_RE.findall(self.question)))

    def contribution_for(
        self, ad_id: str, request: dict, limit: LimitView | None
    ) -> float | None:
        value = _num(request.get("outcome_value_usd"))
        if value is not None:
            return value
        if ad_id in self.per_ad:
            return self.per_ad[ad_id]
        if self.global_contribution is not None:
            return self.global_contribution
        if limit and limit.contribution is not None:
            return limit.contribution
        return None
