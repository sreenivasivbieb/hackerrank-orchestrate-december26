"""Robustness checks with rephrased synthetic inputs (no dataset needed).

These guard the parsers against overfitting to the exact wording of the
shipped requests: slot quotes, fee pricing, minimum-outcome and test-cost
phrasings are reworded here, and the checks assert the logic still extracts
the same structured values.

    python3 code/evaluation/robustness_check.py        (repo layout)
    python3 evaluation/robustness_check.py             (flat archive layout)
"""

from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orchestrate.comparisons import (  # noqa: E402
    _signed_slot,
    _varied_from_changed,
    parse_test_cost,
)
from orchestrate.engine import Constraints, LimitView  # noqa: E402

FAILURES: list[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    print(f"{'PASS' if condition else 'FAIL'}  {name}  {detail}")
    if not condition:
        FAILURES.append(name)


def fake_case(texts: list[str], question: str, as_of: str = "2026-03-01") -> SimpleNamespace:
    view = LimitView(reasons=[(f"ad-limit_{i+1}", t) for i, t in enumerate(texts)])
    return SimpleNamespace(
        request={
            "case_id": "case_synthetic",
            "question": question,
            "as_of": as_of,
            "budget_usd": "200",
            "decision_deadline": "2026-03-06",
        },
        limits={("ad_99", "scope_1"): view},
        asked_ads=[],
        cells={},
    )


# 1) single signed slot, rephrased (no "Compute the result date" sentence)
slot_text = (
    "Signed quote. The test slot starts on March 3. Media is $20 per arm with "
    "a $5 setup counted once. The slot requires 20 eligible recipients per arm, "
    "with 30 available per arm and room to assign 10 per arm each day. "
    "Allow two more days after delivery for the reports."
)
info = _signed_slot(
    fake_case([slot_text], "Decide whether both arms can report by March 6."),
    allocation_total=100,
)
check("rephrased single slot parsed", info is not None)
if info:
    chosen = info["chosen"]
    check("rephrased single-slot cost (2 arms + fee)", chosen["cost"] == 45, f"cost={chosen['cost']}")
    check("rephrased single-slot result date", chosen["result_date"].isoformat() == "2026-03-07", str(chosen["result_date"]))
    check("rephrased single-slot misses deadline", chosen["timing_ok"] is False)
    check("rephrased single-slot fits budget", chosen["budget_ok"] is True)

# 2) dual slots under different names (not literal Standard/Accelerated)
dual_text = (
    "Both slots share the same population rules. Start March 3 and allow two "
    "more days after delivery for reports. Basic costs $28 total, needs 24 "
    "assigned users per arm, has 30 available per arm in total, and delivers "
    "12 per arm per day. Priority costs $22 total, needs 16 per arm, can "
    "deliver 16 per arm per day, and has 20 approved unique users per arm in "
    "total for the entire slot. Compute the result date by adding full "
    "delivery days and then full review days to the start date."
)
info = _signed_slot(
    fake_case([dual_text], "Choose the largest feasible slot with a settled result by March 6."),
    allocation_total=100,
)
check("rephrased dual slot parsed", info is not None)
if info:
    names = {x["name"] for x in info["slots"]}
    check("generic slot names", names == {"Basic", "Priority"}, str(names))
    check("feasible slot chosen", info["chosen"]["name"] == "Priority", info["chosen"]["name"])
    check("dual-slot cost", info["chosen"]["cost"] == 22, str(info["chosen"]["cost"]))

# 3) minimum-outcome phrasings
check("minimum-of phrasing", Constraints("Require a minimum of 12 confirmed outcomes before funding.").min_outcomes == 12)
check("no-fewer-than phrasing", Constraints("Fund only with no fewer than 9 outcomes behind it.").min_outcomes == 9)
check("at-least phrasing unchanged", Constraints("Fund only with at least 7 confirmed outcomes.").min_outcomes == 7)

# 4) generic per-arm test pricing
check("generic $ per arm", parse_test_cost("Reserve $30 per arm for the test.")[0] == 30)
check("each-arm-first pricing", parse_test_cost("Each arm needs $18 of media.")[0] == 18)

# 5) multi-element varied extraction
varied = _varied_from_changed(
    'Primary ad copy language from English to Telugu. The CTA changed from "Shop Now" to "Learn More".'
)
check("language varied extracted", any("English" in v and "Telugu" in v for v in varied), str(varied))
check("CTA varied extracted", any("Shop Now" in v and "Learn More" in v for v in varied), str(varied))

print()
if FAILURES:
    print(f"{len(FAILURES)} robustness check(s) FAILED: {FAILURES}")
    sys.exit(1)
print("all robustness checks passed")
