# Campaign allocation agent — December 2026 Orchestrate

Deterministic agent that produces `output.csv` for the 500 scored requests in
`dataset/marketing_requests.csv`, plus an independent evaluator that re-derives
every metric from SQLite and writes the required evaluation reports.

No API keys, model calls, or third-party packages are used. The runtime is
Python 3.10+ (standard library only, including `sqlite3`).

## Reproduce the submission

From the repository root (the directory that contains `dataset/`):

```bash
python3 code/main.py
```

This writes `output.csv` at the repository root and refreshes
`code/traces/case_<id>.jsonl` for all 500 scored cases.

Calibrate against the 37 worked sample plans first:

```bash
python3 code/main.py --samples
# allocation reproduction: 37/37
# metric reproduction:     37/37
```

Run the independent evaluator and regenerate both required reports:

```bash
python3 code/evaluation/main.py
# checked 500 cases; failures 0
```

Run the parser robustness checks (synthetic rephrased inputs; no dataset needed):

```bash
python3 code/evaluation/robustness_check.py
# all robustness checks passed
```

If `code.zip` is extracted flat into an empty folder (its contents sit at the
archive root rather than under a `code/` prefix), run the same entry points
from that folder with the inputs beside it:

```bash
# dataset/ must be reachable: sibling folder, its parent, or ORCHESTRATE_ROOT
ORCHESTRATE_ROOT=/path/to/checkout python3 main.py
python3 evaluation/main.py
```

The root finder checks `ORCHESTRATE_ROOT`, the archive root, the current
directory and its parent for `dataset/marketing_requests.csv`, so either
layout reproduces `output.csv` byte-for-byte.

## What the agent does

1. **Evidence at the cutoff.** Delivery dates are filtered by `as_of`. Outcome
   and secondary reports are time snapshots; the latest `reported_on <= as_of`
   snapshot wins, and summing snapshots is never done. Ad-limit rows require
   both `effective_on <= as_of` and `reported_on <= as_of`.
2. **Ad-limit categories.** A placement's terms are assembled by category:
   spend ceiling, signed contribution per qualifying unit, clearance/inventory
   requirement, indivisible block price, and stock/assortment notes. Older
   category rows remain applicable when a newer row only updates the ceiling.
3. **Eligibility and guardrails.** Only `ad_source = campaign` ads may be
   funded. Scopes must be eligible. A placement is fundable only when its
   primary evidence exists, its secondary value is confirmed at or inside the
   client limit, and the request's minimum-outcome/block conditions hold.
   Pending secondary evidence blocks funding; it never counts as a pass.
4. **Allocation.** Candidates are ranked by the request objective
   (cost per outcome ascending, confirmed outcomes descending, net contribution
   per dollar descending). Greedy allocation then applies
   `floor(min(scope_remaining, ad_limit_cap, budget_remaining))`, with scope
   caps shared across ads and indivisible blocks charged all-or-nothing.
5. **Output.** Exactly the eight contracted columns. `decision_metrics_json`
   covers every `(ad, scope)` cell with outcome evidence in an eligible scope.
   `unallocated_budget_usd` is the exact residual, so allocations plus
   unallocated always equal the request budget.

`code/traces/` contains one JSONL trace per scored case: allocations, ranking,
exclusion reasons, constraint extraction, and the exact evidence refs used.

## How comparison results are used

Requests are inspected for the language that asks for a completed comparison,
a proposed test, or a creative edit. Only then are the corresponding arrays
populated (`[]` otherwise). For a completed A/B:

- arms are resolved through `ab_tests` to their deliveries;
- outcomes and secondary values are pooled per arm at the cutoff;
- the finding reports each arm's spend, outcomes, cost per outcome, secondary
  value, whether it passes the limit, and which arm is cheaper;
- `varied` and `held_fixed` come from the recorded test fields.

For a proposed test the agent emits short arm names, the varied element, the
held-fixed items, and a decision rule tied to the client's primary objective and
secondary limit. When the question prices the test (`$X per arm`, setup/readout
fees), it also reports `estimated_cost_usd`, the budget left after rollout, and
`fits_budget`.

Some signed quotes price the test in `ad_limits` instead of the question and
add sample sizes and timing (users needed per arm, users deliverable per day,
review days, a named start date). For those the agent parses every quoted slot,
computes its result date as start + full delivery days + review days, applies
the inventory minimums, and reports the largest feasible slot with
`estimated_cost_usd`, `available_for_test_usd`, `fits_budget` and
`fits_deadline`. When no slot fits the requested readout date, the decision
rule states the shortfall (approved users per arm and/or the computed result
date) that would make a trial possible. A completed comparison the question
references — an A/B report, a readout, an experiment a team credits for a lift,
a language version said to have earned better results — is always reported as
`analyzed`, including every element that varied (for example a language switch
plus a CTA change, which cannot be credited to the translation alone).

## Creative recommendations

Recommendations are grounded, not free-form:

- **Video** requests use `video_segment_metrics`; the cited timestamp range is
  the actual segment window and the reason quotes its playbacks and CTA clicks.
- **Placement approval / clearance** requests keep the exact element named in
  the shipped-creative requirement or signed `ad_limits` clearance, with the
  ad-limit row as `source_id`.
- **Peer** requests resolve the `delivery_<id>` named in the question to the
  peer ad, quote a line from that ad, and explicitly say the peer's performance
  cannot benchmark the client because the brand and offer differ.
- **Follow-up** requests target the ad named in the question (not merely the
  top-ranked allocation) and note when its cohort has a settled count of zero.
- Other copy/image requests quote a line or composition detail that exists in
  the ad catalog.

## Evaluator

`code/evaluation/main.py` deliberately does **not** import the agent. It
re-implements report selection, cell construction, metric math, caps, and
guardrails directly from the SQLite files, then checks every case for:

- exact header and 500-case coverage;
- budget reconciliation and non-negative residual;
- campaign-only ads, eligible scopes, shared scope caps, ad caps;
- confirmed secondary guardrail on every funded placement;
- primary/secondary value, unit, status, spend, and outcome count;
- existence and cutoff validity of every evidence ref;
- comparison IDs, arm counts, recomputed finding figures (per-arm spend,
  outcomes, cost per outcome and secondary value), decision rules, and test
  affordability/deadline fields; quantity checks are scoped to the case;
- creative timestamp ranges inside the cited segment and quoted lines inside the
  cited ad copy;
- every dollar figure in the rationale tracing to the budget, an allocation, a
  cap, a metric, or the secondary limit.

Outputs:

- `code/evaluation/evaluation.md` — method, summary, and one verdict per scored
  case with the failing checks, or for passing cases the funded placements,
  unmetered residual, recomputed metric-cell and evidence-ref counts, and which
  comparison/creative checks applied;
- `code/evaluation/usage_report.md` — model calls, tokens, and cost for the
  submitted run.

## Cost and nondeterminism

The submitted run makes **0 model calls** and uses **0 tokens**, so the
estimated cost is **$0.00**. There is no sampling, clock, locale, or random
seed in the decision path. SQLite queries are ordered explicitly and candidates
are tie-broken by numeric ad/scope id. Re-running the command on the same
dataset reproduces the byte-identical CSV (apart from the evaluator report
timestamp, which is not part of `output.csv`).

## Files

In the checkout this tree lives under `code/`; inside `code.zip` the same
files sit at the archive root.

```text
code/
├── main.py                     # entry point: 500 rows -> output.csv
├── orchestrate/
│   ├── engine.py               # data layer, cutoff rules, ad limits, allocation
│   ├── comparisons.py          # completed A/B analysis + proposed tests
│   ├── creative.py             # grounded creative recommendations
│   └── planner.py              # eight-column contract, rationale, evidence refs
├── evaluation/
│   ├── main.py                 # independent evaluator
│   ├── robustness_check.py     # rephrased-input parser checks (synthetic)
│   ├── evaluation.md           # per-case verdicts (generated)
│   └── usage_report.md         # 0-token cost report (generated)
└── traces/                     # 500 scored case traces (generated)
```
