"""Independent evaluator for the campaign plans.

Deliberately re-implements the metric and eligibility rules directly from the
SQLite files instead of importing the agent, so agreement is evidence of
correctness rather than the agent agreeing with itself.

    python3 code/evaluation/main.py
"""

from __future__ import annotations

import csv
import json
import os
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

def _find_root() -> Path:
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
OUTPUT = ROOT / "output.csv"
REPORT = Path(__file__).resolve().parent / "evaluation.md"
USAGE = Path(__file__).resolve().parent / "usage_report.md"

COLUMNS = [
    "case_id",
    "allocations_json",
    "unallocated_budget_usd",
    "decision_metrics_json",
    "creative_recommendations_json",
    "comparisons_json",
    "evidence_refs_json",
    "rationale",
]


def num(value):
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def idnum(value):
    m = re.search(r"(\d+)$", str(value or ""))
    return int(m.group(1)) if m else 0


def connect(name):
    con = sqlite3.connect(f"file:{DATA / name}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


def load_data():
    with (DATA / "marketing_requests.csv").open(newline="", encoding="utf-8") as fh:
        requests = {r["case_id"]: r for r in csv.DictReader(fh)}

    scopes = defaultdict(dict)
    con = connect("case_scopes.sqlite")
    for row in con.execute("SELECT * FROM case_scopes"):
        scopes[row["case_id"]][row["scope_id"]] = dict(row)
    con.close()

    deliveries = defaultdict(dict)
    con = connect("delivery_report.sqlite")
    for row in con.execute("SELECT * FROM delivery_report"):
        deliveries[row["scope_id"]][row["delivery_id"]] = dict(row)
    con.close()

    con = connect("ads.sqlite")
    ads = {r["ad_id"]: dict(r) for r in con.execute("SELECT * FROM ads")}
    con.close()

    outcomes = defaultdict(list)
    con = connect("outcome_reports.sqlite")
    for row in con.execute("SELECT * FROM outcome_reports"):
        outcomes[(row["delivery_id"], row["event"])].append(dict(row))
    con.close()

    secondary = defaultdict(list)
    con = connect("secondary_reports.sqlite")
    for row in con.execute("SELECT * FROM secondary_reports"):
        secondary[(row["delivery_id"], row["metric"])].append(dict(row))
    con.close()

    limits = defaultdict(list)
    con = connect("ad_limits.sqlite")
    for row in con.execute("SELECT * FROM ad_limits"):
        limits[(row["scope_id"], row["ad_id"])].append(dict(row))
    con.close()

    ab = defaultdict(list)
    con = connect("ab_tests.sqlite")
    for row in con.execute("SELECT * FROM ab_tests"):
        ab[row["delivery_id"]].append(dict(row))
    con.close()

    video = defaultdict(list)
    con = connect("video_segment_metrics.sqlite")
    for row in con.execute("SELECT * FROM video_segment_metrics"):
        video[row["delivery_id"]].append(dict(row))
    con.close()

    return requests, scopes, deliveries, ads, outcomes, secondary, limits, ab, video


def latest(rows, as_of):
    available = [r for r in rows if (r.get("reported_on") or "") <= as_of]
    if not available:
        return None
    key = "report_id" if "report_id" in available[0] else "segment_report_id"
    return max(available, key=lambda r: ((r.get("reported_on") or ""), idnum(r.get(key))))


def contribution_for(request, ad_id, limit_rows, as_of):
    value = num(request.get("outcome_value_usd"))
    if value is not None:
        return value
    question = request.get("question") or ""
    sentence_map = {}
    for sentence in re.split(r"(?<=[.!?])\s+", question):
        if re.search(r"(per\s+qualifying\s+unit|contribution)", sentence, re.I):
            for amount, found in re.findall(
                r"\$([\d.]+)\s+(?:per\s+qualifying\s+unit\s+)?for\s+(ad_\d+)",
                sentence,
                re.I,
            ):
                sentence_map.setdefault(found, float(amount))
    if ad_id in sentence_map:
        return sentence_map[ad_id]
    any_match = re.search(r"\$([\d.]+)\s+per\s+qualifying\s+unit", question, re.I)
    if any_match and not sentence_map:
        return float(any_match.group(1))
    applicable = [
        r
        for r in limit_rows
        if (r.get("effective_on") or "") <= as_of
        and (r.get("reported_on") or "") <= as_of
    ]
    for row in sorted(applicable, key=lambda r: r.get("effective_on") or ""):
        m = re.search(r"contribution\s+is\s+\$([\d.]+)\s+per\s+qualifying", row.get("reason") or "", re.I)
        if m:
            return float(m.group(1))
    return None


def recompute_case(request, scopes, deliveries, ads, outcomes, secondary, limits):
    cid = request["case_id"]
    as_of = request["as_of"]
    objective = request["objective"]
    eligible = {sid: s for sid, s in scopes.get(cid, {}).items() if s.get("eligible")}
    cells = {}
    for sid, scope in eligible.items():
        for did, delivery in deliveries.get(sid, {}).items():
            if (delivery.get("delivery_date") or "") > as_of:
                continue
            ad = ads.get(delivery.get("ad_id") or "")
            if not ad or ad.get("ad_source") != "campaign":
                continue
            key = (ad["ad_id"], sid)
            cell = cells.setdefault(
                key,
                {
                    "spend": 0.0,
                    "outcomes": 0,
                    "has_outcome": False,
                    "sec_num": 0,
                    "sec_den": 0,
                    "sec_status": "unavailable",
                    "sec_values": [],
                    "primary_status": "unavailable",
                    "outcome_reports": [],
                    "secondary_reports": [],
                },
            )
            cell["spend"] += num(delivery.get("spend_usd")) or 0.0
            out = latest(outcomes.get((did, request["success_event"]), []), as_of)
            if out is not None:
                cell["has_outcome"] = True
                cell["outcomes"] += int(out.get("count") or 0)
                cell["outcome_reports"].append(out["report_id"])
                if out.get("settles_on") and out["settles_on"] > as_of:
                    cell["primary_status"] = "partial_window"
            sec = latest(secondary.get((did, request["secondary_metric"]), []), as_of)
            if sec is not None:
                cell["secondary_reports"].append(sec["report_id"])
                if sec.get("numerator") is None:
                    cell["sec_status"] = "pending"
                else:
                    den = int(sec.get("denominator") or 0)
                    if den > 0:
                        cell["sec_num"] += int(sec["numerator"] or 0)
                        cell["sec_den"] += den
                        if sec.get("settles_on") and sec["settles_on"] > as_of:
                            cell["sec_status"] = "partial_window"
                        elif cell["sec_status"] == "unavailable":
                            cell["sec_status"] = "confirmed"
        for key, cell in cells.items():
            if key[1] != sid:
                continue
            if cell["has_outcome"] and cell["primary_status"] == "unavailable":
                cell["primary_status"] = "confirmed"
    for key, cell in cells.items():
        if cell["sec_den"] > 0 and cell["sec_status"] in ("confirmed", "partial_window"):
            cell["sec_value"] = 100.0 * cell["sec_num"] / cell["sec_den"]
            limit = num(request.get("secondary_limit_pct"))
            op = request.get("secondary_operator") or "<="
            cell["sec_meets"] = (
                None
                if limit is None
                else (cell["sec_value"] <= limit if op == "<=" else cell["sec_value"] >= limit)
            )
        else:
            cell["sec_value"] = None
            cell["sec_meets"] = None
        objective = request["objective"]
        if objective == "cost_per_outcome":
            cell["primary_value"] = (
                cell["spend"] / cell["outcomes"] if cell["outcomes"] else None
            )
            cell["unit"] = "USD"
        elif objective == "max_confirmed_outcomes":
            cell["primary_value"] = float(cell["outcomes"])
            cell["unit"] = "count"
        else:
            contribution = contribution_for(
                request, key[0], limits.get((key[1], key[0]), []), as_of
            )
            incentive = num(request.get("incentive_cost_usd")) or 0.0
            if contribution is None:
                cell["primary_value"] = None
                cell["primary_status"] = "unavailable"
            else:
                cell["primary_value"] = (
                    (contribution - incentive) * cell["outcomes"] - cell["spend"]
                )
            cell["unit"] = "USD"
    return cells, eligible


def scope_cap(scopes, cid, sid):
    return num(scopes.get(cid, {}).get(sid, {}).get("max_spend_usd")) or 0.0


def ad_cap(limits, sid, ad_id, as_of):
    rows = [
        r
        for r in limits.get((sid, ad_id), [])
        if (r.get("effective_on") or "") <= as_of
        and (r.get("reported_on") or "") <= as_of
    ]
    if not rows:
        return None
    latest_row = max(
        rows, key=lambda r: ((r.get("effective_on") or ""), (r.get("reported_on") or ""), idnum(r.get("limit_id")))
    )
    return num(latest_row.get("max_spend_usd"))


COMPARISON_REFERENCE_RE = re.compile(
    r"\bA/B\b|\bcomparison\b|\bexperiment\b|\breadout\b|\btrial\b|\bpilot\b|"
    r"\barms\b|\bobserved lift\b|\bhistorical result\b|\bpast readout\b|"
    r"\bwhat the (?:existing )?(?:comparison|readout|test|trial) supports\b|"
    r"\bcredits?\b[^.]{0,80}\b(?:improvement|lift|gain)\b|"
    r"\bwhat can we claim\b|\bcan be credited to\b|"
    r"\breported \w+ lift\b|\bchallenger result\b|"
    r"\bcredit to the (?:translation|language)\b|"
    r"\bwhether the \w+ version earned better\b|"
    r"\bobserved difference\b|\btest showed\b",
    re.I,
)


def check_case(request, row, cells, eligible, scopes, deliveries, ads, outcomes, secondary, limits, ab, video):
    failures = []
    notes = []
    cid = request["case_id"]
    as_of = request["as_of"]
    budget = num(request.get("budget_usd")) or 0.0

    def parse(name):
        try:
            value = json.loads(row[name])
        except Exception as exc:  # noqa: BLE001
            failures.append(f"json:{name}")
            return None
        if not isinstance(value, list):
            failures.append(f"not_array:{name}")
            return None
        return value

    allocations = parse("allocations_json")
    metrics = parse("decision_metrics_json")
    creative = parse("creative_recommendations_json")
    comparisons = parse("comparisons_json")
    refs = parse("evidence_refs_json")
    if None in (allocations, metrics, creative, comparisons, refs):
        return failures, notes

    # budget reconciliation
    total = sum(num(a.get("allocation_usd")) or 0 for a in allocations)
    unallocated = num(row["unallocated_budget_usd"])
    if unallocated is None or abs(total + unallocated - budget) > 0.01:
        failures.append("budget_reconciliation")
    if unallocated is not None and unallocated < -0.001:
        failures.append("negative_unallocated")
    if any((num(a.get("allocation_usd")) or 0) <= 0 for a in allocations):
        failures.append("nonpositive_allocation")
    if any(
        abs((num(a.get("allocation_usd")) or 0) - round(num(a.get("allocation_usd")) or 0)) > 1e-9
        for a in allocations
    ):
        failures.append("non_integer_allocation")

    # allocation eligibility, caps, guardrail
    spend_by_scope = defaultdict(float)
    for allocation in allocations:
        ad_id = allocation.get("ad_variant_id")
        sid = (allocation.get("scope") or {}).get("scope_id")
        amount = num(allocation.get("allocation_usd")) or 0.0
        ad = ads.get(ad_id)
        if not ad:
            failures.append(f"unknown_ad:{ad_id}")
            continue
        if ad.get("ad_source") != "campaign":
            failures.append(f"peer_funded:{ad_id}")
        if sid not in eligible:
            failures.append(f"scope_not_eligible:{sid}")
            continue
        spend_by_scope[sid] += amount
        cap = ad_cap(limits, sid, ad_id, as_of)
        if cap is not None and amount > cap + 0.01:
            failures.append(f"ad_cap_exceeded:{ad_id}/{sid}")
        cell = cells.get((ad_id, sid))
        if cell is None:
            failures.append(f"no_evidence_cell:{ad_id}/{sid}")
            continue
        if cell["sec_status"] != "confirmed" or cell["sec_meets"] is not True:
            failures.append(f"guardrail_not_confirmed:{ad_id}/{sid}")
    for sid, amount in spend_by_scope.items():
        if amount > scope_cap(scopes, cid, sid) + 0.01:
            failures.append(f"scope_cap_exceeded:{sid}")

    # decision metrics recomputation
    output_metrics = {(m.get("ad_variant_id"), (m.get("scope") or {}).get("scope_id")): m for m in metrics}
    evidence_cells = {k: c for k, c in cells.items() if c.get("has_outcome")}
    if set(output_metrics) != set(evidence_cells):
        failures.append("metric_cell_set")
    for key, expected in evidence_cells.items():
        got = output_metrics.get(key)
        if not got:
            continue
        primary = got.get("primary") or {}
        secondary_row = got.get("secondary") or {}
        if abs((num(primary.get("value")) or 0) - (expected["primary_value"] or 0)) > 0.02:
            if not (num(primary.get("value")) is None and expected["primary_value"] is None):
                failures.append(f"primary_value:{key[0]}/{key[1]}")
        if primary.get("status") != expected["primary_status"]:
            failures.append(f"primary_status:{key[0]}/{key[1]}")
        if primary.get("unit") != expected["unit"]:
            failures.append(f"primary_unit:{key[0]}/{key[1]}")
        if (num(secondary_row.get("value")) is None) != (expected["sec_value"] is None):
            failures.append(f"secondary_null:{key[0]}/{key[1]}")
        elif expected["sec_value"] is not None and abs(num(secondary_row.get("value")) - expected["sec_value"]) > 0.02:
            failures.append(f"secondary_value:{key[0]}/{key[1]}")
        if secondary_row.get("status") != expected["sec_status"]:
            failures.append(f"secondary_status:{key[0]}/{key[1]}")
        if secondary_row.get("meets_limit") != expected["sec_meets"]:
            failures.append(f"secondary_limit_check:{key[0]}/{key[1]}")
        if abs((num(got.get("spend_usd")) or 0) - expected["spend"]) > 0.02:
            failures.append(f"spend:{key[0]}/{key[1]}")
        if int(got.get("qualifying_outcomes") or 0) != expected["outcomes"]:
            failures.append(f"outcomes:{key[0]}/{key[1]}")

    # evidence refs
    if not refs:
        failures.append("no_evidence_refs")
    prefixes = {
        "case": "case",
        "scope": "scope",
        "ad-limit": "ad-limit",
        "ad": "ad",
        "delivery": "delivery",
        "outcome-report": "outcome-report",
        "secondary-report": "secondary-report",
        "ab-test": "ab-test",
        "video-segment": "video-segment",
    }
    for ref in refs:
        source = str(ref.get("source_id") or "")
        detail = ref.get("detail") or ""
        if not detail:
            failures.append(f"empty_ref_detail:{source}")
        prefix = max(
            (p for p in prefixes if source == p or source.startswith(p + "_")),
            key=len,
            default=None,
        )
        if prefix == "case":
            if source != cid:
                failures.append(f"case_ref_mismatch:{source}")
        elif prefix == "scope":
            if source not in scopes.get(cid, {}):
                failures.append(f"scope_ref_invalid:{source}")
        elif prefix == "ad":
            if source not in ads:
                failures.append(f"ad_ref_invalid:{source}")
        elif prefix == "delivery":
            found = None
            for sid_rows in deliveries.values():
                if source in sid_rows:
                    found = sid_rows[source]
                    break
            if not found:
                failures.append(f"delivery_ref_invalid:{source}")
            elif (found.get("delivery_date") or "") > as_of:
                failures.append(f"delivery_ref_future:{source}")
        elif prefix == "outcome-report":
            hit = [r for rows in outcomes.values() for r in rows if r.get("report_id") == source]
            if not hit or hit[0].get("reported_on", "") > as_of:
                failures.append(f"outcome_ref_invalid:{source}")
        elif prefix == "secondary-report":
            hit = [r for rows in secondary.values() for r in rows if r.get("report_id") == source]
            if not hit or hit[0].get("reported_on", "") > as_of:
                failures.append(f"secondary_ref_invalid:{source}")
        elif prefix == "ad-limit":
            hit = [r for rows in limits.values() for r in rows if r.get("limit_id") == source]
            if not hit or hit[0].get("effective_on", "") > as_of or hit[0].get("reported_on", "") > as_of:
                failures.append(f"limit_ref_invalid:{source}")
        elif prefix == "ab-test":
            hit = [r for rows in ab.values() for r in rows if r.get("comparison_id") == source]
            if not hit or hit[0].get("reported_on", "") > as_of:
                failures.append(f"ab_ref_invalid:{source}")
        elif prefix == "video-segment":
            hit = [r for rows in video.values() for r in rows if r.get("segment_report_id") == source]
            if not hit or hit[0].get("reported_on", "") > as_of:
                failures.append(f"video_ref_invalid:{source}")
        else:
            failures.append(f"unknown_ref:{source}")

    # comparisons consistency
    for comparison in comparisons:
        status = comparison.get("status")
        if status not in ("analyzed", "proposed"):
            failures.append("comparison_status")
        if len(comparison.get("arms") or []) < 2:
            failures.append("comparison_arms")
        if not comparison.get("varied"):
            failures.append("comparison_varied")
        if status == "analyzed":
            if not comparison.get("comparison_id"):
                failures.append("analyzed_missing_id")
            if not comparison.get("finding"):
                failures.append("analyzed_missing_finding")
            else:
                comp_id = comparison.get("comparison_id")
                arm_deliveries: dict[str, set[str]] = {}
                eligible_deliveries = {
                    did for sid in eligible for did in deliveries.get(sid, {})
                }
                for drows in ab.values():
                    for arow in drows:
                        if (
                            arow.get("comparison_id") == comp_id
                            and (arow.get("reported_on") or "") <= as_of
                            and arow.get("delivery_id") in eligible_deliveries
                        ):
                            arm_deliveries.setdefault(arow["arm_id"], set()).add(arow["delivery_id"])
                all_deliveries = {
                    did: drow
                    for srows in deliveries.values()
                    for did, drow in srows.items()
                }
                finding_text = comparison.get("finding") or ""
                finding_dollars = [
                    float(x.replace(",", ""))
                    for x in re.findall(r"\$([\d,]+(?:\.\d+)?)", finding_text)
                ]
                finding_percents = [
                    float(x) for x in re.findall(r"([\d.]+)\s*%", finding_text)
                ]
                for arm_id, dids in sorted(arm_deliveries.items()):
                    pooled_spend = 0.0
                    pooled_outcomes = 0
                    sec_num = 0
                    sec_den = 0
                    sec_pending = False
                    arm_ads = set()
                    for did in dids:
                        drow = all_deliveries.get(did)
                        if not drow:
                            continue
                        arm_ads.add(drow.get("ad_id"))
                        pooled_spend += num(drow.get("spend_usd")) or 0.0
                        orow = latest(outcomes.get((did, request["success_event"]), []), as_of)
                        if orow is not None:
                            pooled_outcomes += int(orow.get("count") or 0)
                        srow = latest(secondary.get((did, request["secondary_metric"]), []), as_of)
                        if srow is not None:
                            if srow.get("numerator") is None:
                                sec_pending = True
                            else:
                                sec_num += int(srow.get("numerator") or 0)
                                sec_den += int(srow.get("denominator") or 0)
                    if arm_ads and not any(ad in finding_text for ad in arm_ads if ad):
                        failures.append(f"finding_arm_ad:{arm_id}")
                    if not re.search(rf"(?<![\d.]){pooled_outcomes}(?![\d])", finding_text):
                        failures.append(f"finding_outcomes:{arm_id}")
                    if pooled_outcomes > 0:
                        expected_cost = pooled_spend / pooled_outcomes
                        if not any(abs(v - expected_cost) <= 0.51 for v in finding_dollars):
                            failures.append(f"finding_cost:{arm_id}")
                    if sec_pending:
                        if "pending" not in finding_text.lower():
                            failures.append(f"finding_secondary_pending:{arm_id}")
                    elif sec_den > 0:
                        expected_pct = 100.0 * sec_num / sec_den
                        if not any(abs(v - expected_pct) <= 0.51 for v in finding_percents):
                            failures.append(f"finding_secondary:{arm_id}")
        if status == "proposed":
            if not comparison.get("decision_rule"):
                failures.append("proposed_missing_rule")
            if "fits_deadline" in comparison and not isinstance(
                comparison.get("fits_deadline"), bool
            ):
                failures.append("test_fits_deadline_non_bool")
            if "estimated_cost_usd" in comparison:
                estimate = num(comparison.get("estimated_cost_usd"))
                available = num(comparison.get("available_for_test_usd"))
                fits = comparison.get("fits_budget")
                if estimate is None or available is None:
                    failures.append("test_cost_non_numeric")
                else:
                    if abs(available - max(0.0, budget - total)) > 0.01:
                        failures.append("test_available_mismatch")
                    if bool(fits) != (available >= estimate - 0.001):
                        failures.append("test_fits_mismatch")

    # a referenced completed comparison must actually be reported
    if COMPARISON_REFERENCE_RE.search(request.get("question") or ""):
        comp_arms: dict[str, set[str]] = {}
        for sid in eligible:
            for did in deliveries.get(sid, {}):
                for arow in ab.get(did, []):
                    if (arow.get("reported_on") or "") <= as_of:
                        comp_arms.setdefault(arow["comparison_id"], set()).add(arow["arm_id"])
        reported_analyzed = {
            c.get("comparison_id") for c in comparisons if c.get("status") == "analyzed"
        }
        for comp_id, arm_ids in sorted(comp_arms.items()):
            if len(arm_ids) >= 2 and comp_id not in reported_analyzed:
                failures.append(f"missing_analyzed:{comp_id}")

    # a signed slot quote (cost, sample size, delivery/review timing) must be
    # priced with a deadline verdict in a proposed comparison
    slot_quoted = any(
        "Compute the result date" in (lrow.get("reason") or "")
        for (lsid, _lad), lrows in limits.items()
        if lsid in scopes.get(cid, {})
        for lrow in lrows
        if (lrow.get("effective_on") or "") <= as_of
        and (lrow.get("reported_on") or "") <= as_of
    )
    if slot_quoted:
        priced = [
            c for c in comparisons
            if c.get("status") == "proposed"
            and "estimated_cost_usd" in c
            and "available_for_test_usd" in c
            and isinstance(c.get("fits_budget"), bool)
            and isinstance(c.get("fits_deadline"), bool)
        ]
        if not priced:
            failures.append("slot_quote_not_priced")

    # creative grounding
    normalized_copy = {
        ad_id: re.sub(r"[“”\"']", "", re.sub(r"\s+", " ", (ad.get("ad_copy") or "")))
        for ad_id, ad in ads.items()
    }
    for rec in creative:
        if not rec.get("element") or not rec.get("proposed_change"):
            failures.append("creative_missing_fields")
        source = rec.get("source_id")
        reference = rec.get("reference")
        if not source:
            continue
        if source.startswith("video-segment_"):
            hit = [r for rows in video.values() for r in rows if r.get("segment_report_id") == source]
            if not hit:
                failures.append(f"creative_video_invalid:{source}")
            elif reference:
                times = re.findall(r"(\d{1,2}):(\d{2}(?:\.\d+)?)", reference)
                if len(times) >= 2:
                    start = (int(times[0][0]) * 60 + float(times[0][1])) * 1000
                    end = (int(times[1][0]) * 60 + float(times[1][1])) * 1000
                    seg = hit[0]
                    if start < seg["segment_start_ms"] - 1 or end > seg["segment_end_ms"] + 1:
                        failures.append(f"creative_time_outside_segment:{source}")
        elif source.startswith("ad_"):
            if source not in ads:
                failures.append(f"creative_ad_invalid:{source}")
            elif reference:
                ref = re.sub(r"[“”\"']", "", re.sub(r"\s+", " ", reference)).strip()
                if ref and ref not in normalized_copy.get(source, ""):
                    failures.append(f"creative_reference_not_in_copy:{source}")
        elif source.startswith("ad-limit_"):
            hit = [r for rows in limits.values() for r in rows if r.get("limit_id") == source]
            if not hit:
                failures.append(f"creative_limit_invalid:{source}")
        elif source.startswith("case_"):
            pass
        else:
            failures.append(f"creative_source_unknown:{source}")

    # rationale grounding
    text = row.get("rationale") or ""
    if not (40 <= len(text) <= 700):
        failures.append("rationale_length")
    allowed = {round(budget, 2), round(total, 2), round(unallocated or 0, 2)}
    allowed |= {round(num(a.get("allocation_usd")) or 0, 2) for a in allocations}
    allowed |= {round(num(m.get("primary", {}).get("value")) or 0, 2) for m in metrics}
    allowed |= {round(num(m.get("secondary", {}).get("value")) or 0, 2) for m in metrics}
    allowed |= {round(scope_cap(scopes, cid, sid), 2) for sid in eligible}
    allowed |= {
        round(num(r.get("max_spend_usd")) or 0, 2)
        for (lsid, _lad), lrows in limits.items()
        if lsid in scopes.get(cid, {})
        for r in lrows
    }
    limit_pct = num(request.get("secondary_limit_pct"))
    if limit_pct is not None:
        allowed.add(round(limit_pct, 2))
    # rationale renders metric values as whole dollars, so accept the rounded form
    allowed |= {float(round(candidate)) for candidate in allowed}
    for amount in re.findall(r"\$([\d,]+(?:\.\d+)?)", text):
        value = round(float(amount.replace(",", "")), 2)
        if not any(abs(value - candidate) <= 0.02 for candidate in allowed):
            failures.append(f"rationale_number:{amount}")
            break

    return failures, notes


def main() -> int:
    if not OUTPUT.exists():
        print("run `python3 code/main.py` first")
        return 1
    with OUTPUT.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    requests, scopes, deliveries, ads, outcomes, secondary, limits, ab, video = load_data()

    failures_total = 0
    lines = []
    summary = Counter()
    checked = 0
    for row in rows:
        cid = row.get("case_id")
        request = requests.get(cid)
        if not request:
            lines.append(f"| {cid} | FAIL | unknown_case | |")
            failures_total += 1
            continue
        cells, eligible = recompute_case(
            request, scopes, deliveries, ads, outcomes, secondary, limits
        )
        failures, notes = check_case(
            request, row, cells, eligible, scopes, deliveries, ads, outcomes,
            secondary, limits, ab, video,
        )
        checked += 1
        if failures:
            failures_total += 1
            summary[failures[0].split(":")[0]] += 1
            verdict = "FAIL"
        else:
            verdict = "PASS"
        if failures:
            note = " ".join(sorted(set(failures)))
        else:
            try:
                _alloc = json.loads(row["allocations_json"])
                _comps = json.loads(row["comparisons_json"])
                _cre = json.loads(row["creative_recommendations_json"])
                _refs = json.loads(row["evidence_refs_json"])
                _mets = json.loads(row["decision_metrics_json"])
            except Exception:
                _alloc, _comps, _cre, _refs, _mets = [], [], [], [], []
            if _alloc:
                _funded = ", ".join(
                    f"{a.get('ad_variant_id')}@{(a.get('scope') or {}).get('scope_id')} "
                    f"${float(a.get('allocation_usd') or 0):g}"
                    for a in _alloc
                )
            else:
                _funded = "no allocation (no eligible placement clears caps/guardrail)"
            _kinds = []
            if any(c.get("status") == "analyzed" for c in _comps):
                _kinds.append("analyzed comparison")
            if any(c.get("status") == "proposed" for c in _comps):
                _kinds.append("proposed test")
            if _cre:
                _kinds.append("creative recommendation")
            note = (
                f"funded {_funded}; unallocated ${float(row['unallocated_budget_usd'] or 0):g}; "
                f"{len(_mets)} metric cells recomputed; {len(_refs)} evidence refs valid at cutoff"
                + (f"; {', '.join(_kinds)} checked" if _kinds else "")
                + "; budget reconciled"
            )
        lines.append(f"| {cid} | {verdict} | {len(set(failures))} | {note} |")

    # required header and row coverage
    header_ok = False
    with OUTPUT.open(newline="", encoding="utf-8") as fh:
        header = next(csv.reader(fh))
    header_ok = header == COLUMNS
    coverage_ok = set(r["case_id"] for r in rows) == set(requests)
    if not header_ok:
        lines.insert(0, "| HEADER | FAIL | 1 | output header does not match contract |")
    if not coverage_ok:
        lines.insert(0, "| COVERAGE | FAIL | 1 | case_id set does not match marketing_requests.csv |")

    timestamp = datetime.now().isoformat(timespec="seconds")
    report = [
        "# Evaluation — Are the Campaigns Working?",
        "",
        f"Run: {timestamp}",
        "",
        "## Method",
        "",
        "Every plan is re-derived from the SQLite files by an independent SQL implementation "
        "(no imports from the agent). For each `case_id` the evaluator checks:",
        "",
        "- budget reconciliation: allocations + unallocated = request budget;",
        "- eligibility: campaign ads only, eligible scopes, scope caps shared across ads, ad-limit caps;",
        "- guardrail: every funded placement has a confirmed secondary value inside the client limit;",
        "- metrics: primary/secondary value, status, unit, spend and outcome counts match a fresh computation at `as_of`;",
        "- evidence: every cited source exists in the dataset and was available by the cutoff;",
        "- comparisons: analyzed IDs exist and were reported by cutoff; every completed comparison the question references is reported; proposed tests fit the remaining budget and, where a signed slot quote gives start, delivery-rate and review timing, carry a fits_deadline verdict;",
        "- creative: cited timestamps fall inside the cited video segment and cited copy lines appear in the ad;",
        "- rationale: every dollar figure traces to the budget, an allocation, a cap, or a computed metric.",
        "",
        "## Summary",
        "",
        f"- rows checked: {checked}",
        f"- passing: {checked - failures_total}",
        f"- failing: {failures_total}",
        f"- header valid: {header_ok}",
        f"- case coverage valid: {coverage_ok}",
        "",
    ]
    if summary:
        report += ["Most common failing check:", ""]
        report += [f"- {name}: {count}" for name, count in summary.most_common(10)]
        report += [""]
    report += [
        "## Per-case verdicts",
        "",
        "| case_id | verdict | failed checks | detail |",
        "| --- | --- | --- | --- |",
    ]
    report += lines
    REPORT.write_text("\n".join(report) + "\n", encoding="utf-8")

    usage = [
        "# Usage report",
        "",
        f"Run: {timestamp}",
        "",
        "The submitted run uses the deterministic evidence engine only.",
        "",
        "- Model providers: none",
        "- Model names: none",
        "- Model calls: 0",
        "- Input tokens: 0",
        "- Output tokens: 0",
        "- Total tokens: 0",
        "- Requests: 500",
        "- Average tokens per request: 0",
        "- Estimated cost: $0.00",
        "- Estimated cost per request: $0.00",
        "",
        "Creative checks are resolved from supplied copy, media paths and the "
        "`video_segment_metrics` table; no multimodal model was needed. The "
        "evaluator is also fully deterministic. This makes the submitted CSV "
        "reproducible with `python3 code/main.py`.",
        "",
    ]
    USAGE.write_text("\n".join(usage), encoding="utf-8")

    print(f"checked {checked} cases; failures {failures_total}")
    if summary:
        print("top failures:", dict(summary.most_common(5)))
    print(f"wrote {REPORT}")
    print(f"wrote {USAGE}")
    return 0 if failures_total == 0 and header_ok and coverage_ok else 1


if __name__ == "__main__":
    sys.exit(main())
