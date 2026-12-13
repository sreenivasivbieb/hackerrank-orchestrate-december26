"""Entry point: run the deterministic campaign planner over the requests.

    python3 code/main.py                 # 500 scored requests -> output.csv
    python3 code/main.py --samples       # 37 worked samples -> calibration report
    python3 code/main.py --limit 5       # smoke test
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

from orchestrate.engine import ROOT, Dataset
from orchestrate.planner import build_row

OUTPUT = ROOT / "output.csv"
TRACE_DIR = Path(__file__).resolve().parent / "traces"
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


def run(requests: list[dict], ds: Dataset, trace: bool = True) -> list[dict]:
    rows: list[dict] = []
    if trace:
        TRACE_DIR.mkdir(parents=True, exist_ok=True)
    for index, request in enumerate(requests, 1):
        row, trace_row = build_row(ds, request)
        rows.append(row)
        if trace:
            path = TRACE_DIR / f"{request['case_id']}.jsonl"
            path.write_text(
                json.dumps(trace_row, ensure_ascii=False) + "\n", encoding="utf-8"
            )
        if index % 100 == 0:
            print(f"  {index}/{len(requests)}", flush=True)
    return rows


def write_csv(rows: list[dict], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def calibrate(ds: Dataset) -> None:
    rows = run(ds.sample_requests, ds, trace=False)
    expected = ds.sample_output
    alloc_ok = metric_ok = 0
    misses = []
    for row in rows:
        cid = row["case_id"]
        want = expected.get(cid)
        if not want:
            continue
        got_alloc = {
            (a["ad_variant_id"], a["scope"]["scope_id"]): a["allocation_usd"]
            for a in json.loads(row["allocations_json"])
        }
        want_alloc = {
            (a["ad_variant_id"], a["scope"]["scope_id"]): a["allocation_usd"]
            for a in json.loads(want["allocations_json"])
        }
        unalloc_ok = abs(
            float(row["unallocated_budget_usd"])
            - float(want["unallocated_budget_usd"])
        ) < 0.01
        if got_alloc == want_alloc and unalloc_ok:
            alloc_ok += 1
        else:
            misses.append(
                cid,
            )
        got_metrics = {
            (m["ad_variant_id"], m["scope"]["scope_id"]): m for m in json.loads(row["decision_metrics_json"])
        }
        want_metrics = {
            (m["ad_variant_id"], m["scope"]["scope_id"]): m for m in json.loads(want["decision_metrics_json"])
        }
        ok = set(got_metrics) == set(want_metrics)
        if ok:
            for key, value in got_metrics.items():
                match = want_metrics[key]
                pv, wv = value["primary"]["value"], match["primary"]["value"]
                if (pv is None) != (wv is None):
                    ok = False
                    break
                if pv is not None and abs(pv - wv) > 0.02:
                    ok = False
                    break
                sv, sw = value["secondary"]["value"], match["secondary"]["value"]
                if (sv is None) != (sw is None):
                    ok = False
                    break
                if sv is not None and abs(sv - sw) > 0.02:
                    ok = False
                    break
                if value["secondary"]["status"] != match["secondary"]["status"]:
                    ok = False
                    break
        if ok:
            metric_ok += 1
        else:
            misses.append(cid + "-metrics")
    print(f"allocation reproduction: {alloc_ok}/{len(rows)}")
    print(f"metric reproduction:     {metric_ok}/{len(rows)}")
    if misses:
        print("mismatches:", sorted(set(misses)))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--samples", action="store_true", help="run the 37 worked samples")
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    started = time.time()
    ds = Dataset.load()
    if args.samples:
        calibrate(ds)
        return 0

    requests = ds.requests[: args.limit] if args.limit else ds.requests
    print(f"running {len(requests)} requests")
    rows = run(requests, ds)
    write_csv(rows, OUTPUT)
    print(f"wrote {OUTPUT} ({len(rows)} rows) in {time.time() - started:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
