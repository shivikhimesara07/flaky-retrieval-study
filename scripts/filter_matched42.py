#!/usr/bin/env python3
"""
Restrict generations or evaluation results to the 42 analysed targets.

PyGraph had 9 of the 35 verified pairs, mostly order-dependent tests with the same cause, so the study
keeps at most 5 pairs per project. targets.csv marks the pairs over that cap (column over_project_cap_5);
this script drops their rows.

    # a generations file -> the 42-target subset
    python scripts/filter_matched42.py data/targets.csv --generations generations/generations.jsonl \
           --out generations/generations_matched_42.jsonl

    # an evaluation folder -> a new folder with the same files and a recomputed summary.csv
    python scripts/filter_matched42.py data/targets.csv --eval evaluation/all_46_targets \
           --out evaluation/matched_42_targets

The summary is recomputed with evaluate_generated.summarize, so it uses exactly the same definitions as
an evaluation run. (In the repo, X and FX in evaluation/matched_42_targets/ were re-evaluated from the
42-target generations instead of filtered; both ways give the same results.)
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import evaluate_generated as ev


def capped_pairs(targets_csv):
    with open(targets_csv, newline="") as f:
        return {r["pair_id"] for r in csv.DictReader(f)
                if str(r.get("over_project_cap_5", "")).strip().lower() in ("true", "1", "yes")}


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def write_rows(path, rows, fields):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def filter_jsonl(src, dst, drop):
    kept = 0
    with open(src) as f, open(dst, "w") as out:
        for line in f:
            if line.strip() and json.loads(line).get("pair_id") not in drop:
                out.write(line if line.endswith("\n") else line + "\n")
                kept += 1
    return kept


def as_number(row):
    row = dict(row)
    try:
        row["coverage"] = float(row["coverage"])
    except (KeyError, TypeError, ValueError):
        row["coverage"] = None
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("targets_csv")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--generations", help="a generations.jsonl file")
    src.add_argument("--eval", help="an evaluation folder (eval_samples.csv, eval_tests.csv, eval_samples.jsonl)")
    ap.add_argument("--out", required=True, help="output file (--generations) or folder (--eval)")
    a = ap.parse_args()

    drop = capped_pairs(a.targets_csv)
    if not drop:
        sys.exit("No capped pairs found in targets.csv (column over_project_cap_5).")
    print(f"Dropping {len(drop)} capped pairs: {', '.join(sorted(drop))}")

    if a.generations:
        n = filter_jsonl(a.generations, a.out, drop)
        print(f"Wrote {a.out}: {n} samples")
        return

    src_dir, out = Path(a.eval), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    samples = read_csv(src_dir / "eval_samples.csv")
    tests = read_csv(src_dir / "eval_tests.csv")
    s42 = [s for s in samples if s["pair_id"] not in drop]
    t42 = [t for t in tests if t["pair_id"] not in drop]
    write_rows(out / "eval_samples.csv", s42, list(samples[0].keys()))
    write_rows(out / "eval_tests.csv", t42, list(tests[0].keys()))
    if (src_dir / "eval_samples.jsonl").exists():
        filter_jsonl(src_dir / "eval_samples.jsonl", out / "eval_samples.jsonl", drop)
    summary = ev.summarize([as_number(s) for s in s42], t42)
    ev.write_csv(out / "summary.csv", summary)
    print(f"Wrote {out}/: {len(s42)} samples, {len(t42)} tests")
    for r in summary:
        print(f"  {r['condition']:3s} usable {r['usable_samples']:4d}  flaky files {r['sample_flaky_rate']:.3f}"
              f"  flaky tests {r['test_flaky_rate']:.3f}  coverage {r['mean_target_coverage']}")


if __name__ == "__main__":
    main()
