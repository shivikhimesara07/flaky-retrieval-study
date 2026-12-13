#!/usr/bin/env python3
"""
SteadyRAG example selection with a rerun check (condition S).

Input: prompts_S_ranked.jsonl (from build_steady_prompts.py). For every target it holds the BM25 ranking
of the project's tests ("steady_audit", best first) with the result of the STATIC check: a flaky or
rerun marker, or a Ruff finding (DTZ, S311, S108, S113, PLW0603, RUF012). No dataset labels.

For every target this script goes down that ranked list. Each candidate that passed the static
check gets the RERUN check, in the pair's pre-fix checkout:
    --alone N     runs of the test on its own                   (default 3)
    --twice N     runs with the test run twice in one process   (default 3)
    --shuffled N  runs of the test's whole module in a random order (default 5)
It is admitted only if it passes every run. Failing either check -> dropped, the next-ranked
candidate is checked. Selection stops once 3 tests are admitted (or --max-checked candidates were
rerun). Rerun results are cached per checkout and test, so a test is only rerun once.

The prompt is the ranked S prompt with the example block replaced by the admitted tests; the determinism
rules stay. Generation and evaluation are then exactly as for the other conditions.

Output: prompts_S.jsonl (same format; "steady_retrieved" = the admitted examples, "rerun_audit" =
every rerun check with its pass counts) and example_rerun_checks.csv.

Usage:
  python scripts/select_steady_examples.py prompts/prompts_S_ranked.jsonl data/pairs_verified.json
  python scripts/select_steady_examples.py prompts/prompts_S_ranked.jsonl data/pairs_verified.json --limit 2   # trial
"""
import argparse
import csv
import json
import re
import threading
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import build_steady_prompts as bp
import evaluate_generated as ev

TOP_K = 3
EX_START = "\nHere are existing tests from this project's test suite"
RULES_START = "\nEvery test must be deterministic and independent:"
CACHE, CACHE_LOCK, OUT_LOCK = {}, threading.Lock(), threading.Lock()


def matches(key, node_id):
    """Does a junit key ('dotted.module.Class::name[param]') belong to this pytest node id?"""
    cls_path, name = key.split("::", 1)
    parts = node_id.split("::")
    tail = [Path(parts[0]).stem] + parts[1:-1]
    return name.split("[")[0] == parts[-1].split("[")[0] and cls_path.split(".")[-len(tail):] == tail


def outcome(results, node_id):
    """'passed' only if the run produced results for this test and every one of them passed."""
    if results is None:
        return "timeout"
    mine = [o for k, o in results.items() if matches(k, node_id)]
    if not mine:
        return "not_run"
    if all(o == "passed" for o in mine):
        return "passed"
    return "skipped" if all(o == "skipped" for o in mine) else "failed"


def rerun_check(pair, node_id, a, seed):
    repo, py = Path(pair["repo_dir"]), pair["python"]
    key = (str(repo), node_id)
    with CACHE_LOCK:
        if key in CACHE:
            return CACHE[key]
    module = node_id.split("::")[0]
    runs = {"alone": [], "twice": [], "shuffled": []}
    with ev.LOCKS[str(repo)]:
        ev.reset_checkout(repo)
        try:
            for _ in range(a.alone):
                runs["alone"].append(outcome(ev.run_pytest(py, repo, [node_id])[0], node_id))
                if runs["alone"][-1] != "passed":
                    break  # one failure is enough to drop it
            if all(o == "passed" for o in runs["alone"]):
                for _ in range(a.twice):
                    runs["twice"].append(outcome(ev.run_pytest(py, repo, [node_id], twice=True)[0], node_id))
                    if runs["twice"][-1] != "passed":
                        break
            if all(o == "passed" for o in runs["alone"] + runs["twice"]):
                for i in range(a.shuffled):
                    runs["shuffled"].append(outcome(ev.run_pytest(py, repo, [module], shuffle_seed=seed + i)[0], node_id))
                    if runs["shuffled"][-1] != "passed":
                        break
        finally:
            ev.reset_checkout(repo)
    allr = runs["alone"] + runs["twice"] + runs["shuffled"]
    full = len(runs["alone"]) == a.alone and len(runs["twice"]) == a.twice and len(runs["shuffled"]) == a.shuffled
    res = {"admitted": full and all(o == "passed" for o in allr),
           "alone": "".join(o[0] for o in runs["alone"]), "twice": "".join(o[0] for o in runs["twice"]),
           "shuffled": "".join(o[0] for o in runs["shuffled"]),
           "first_failure": next((o for o in allr if o != "passed"), "")}
    with CACHE_LOCK:
        CACHE[key] = res
    return res


def select(rec, pair, a, seed):
    admitted, audit = [], []
    checked = 0
    for rank, item in enumerate(rec["steady_audit"], 1):
        if len(admitted) == TOP_K or checked >= a.max_checked:
            break
        row = {"target_id": rec["target_id"], "rank": rank, "test": item["test"], "score": item["score"],
               "static_excluded": item["excluded"], "static_reasons": ";".join(item["reasons"])}
        if item["excluded"]:
            row.update(rerun="", admitted=False)
            audit.append(row)
            continue
        checked += 1
        r = rerun_check(pair, item["test"], a, seed + 100 * rank)
        row.update(rerun=f"alone={r['alone']} twice={r['twice']} shuffled={r['shuffled']}",
                   first_failure=r["first_failure"], admitted=r["admitted"])
        audit.append(row)
        if r["admitted"]:
            admitted.append(item)
    return admitted, audit


def rebuild_prompt(prompt, examples, repo):
    blocks = []
    for item in examples:
        try:
            ex = bp.extract_example((Path(repo) / item["test"].split("::")[0]).read_text(errors="ignore"), item["test"])
        except Exception:
            ex = None
        if ex:
            blocks.append(f"\n```python\n{ex.rstrip()}\n```\n")
    i, j = prompt.index(EX_START), prompt.index(RULES_START)
    new_ex = bp.EXAMPLE_R.format(blocks="".join(blocks)) if blocks else "\n"
    return prompt[:i] + new_ex + prompt[j:], len(blocks)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prompts_s2")
    ap.add_argument("pairs_json")
    ap.add_argument("--alone", type=int, default=3)
    ap.add_argument("--twice", type=int, default=3)
    ap.add_argument("--shuffled", type=int, default=5)
    ap.add_argument("--max-checked", type=int, default=15, help="max candidates rerun per target")
    ap.add_argument("--seed", type=int, default=700000)
    ap.add_argument("--workers", type=int, default=4, help="checkouts in parallel")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--out", default="prompts/prompts_S.jsonl")
    ap.add_argument("--audit", default="prompts/example_rerun_checks.csv")
    a = ap.parse_args()

    recs = [json.loads(l) for l in open(a.prompts_s2) if l.strip()]
    if a.limit:
        recs = recs[:a.limit]
    pairs = {p["id"]: p for p in json.loads(Path(a.pairs_json).read_text())}
    t0 = time.time()
    results = {}

    def job(ix_rec):
        ix, rec = ix_rec
        pair = pairs[rec["pair_id"]]
        admitted, audit = select(rec, pair, a, a.seed + 10000 * ix)
        prompt, n = rebuild_prompt(rec["prompt"], admitted, pair["repo_dir"])
        out = dict(rec, prompt=prompt, rerun_audit=audit,
                   steady_retrieved=[{"rank": next(r["rank"] for r in audit if r["test"] == x["test"]),
                                      "test": x["test"], "score": x["score"]} for x in admitted])
        with OUT_LOCK:
            results[ix] = out
            dropped = [r for r in audit if not r["static_excluded"] and not r["admitted"]]
            print(f"[{len(results)}/{len(recs)}] {rec['target_id']}: {n} examples admitted, "
                  f"{len(dropped)} dropped by reruns, {sum(r['static_excluded'] for r in audit)} by static check "
                  f"({time.time() - t0:.0f}s)", flush=True)

    by_repo = defaultdict(list)
    for ix, rec in enumerate(recs):
        by_repo[pairs[rec["pair_id"]]["repo_dir"]].append((ix, rec))
    with ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(lambda items: [job(it) for it in items], by_repo.values()))

    out = [results[i] for i in sorted(results)]
    with open(a.out, "w") as f:
        for r in out:
            f.write(json.dumps(r) + "\n")
    rows = [r for rec in out for r in rec["rerun_audit"]]
    fields = ["target_id", "rank", "test", "score", "static_excluded", "static_reasons", "rerun", "first_failure", "admitted"]
    with open(a.audit, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    rr = [r for r in rows if not r["static_excluded"]]
    print(f"\n{len(out)} prompts -> {a.out}")
    print(f"candidates rerun: {len(rr)}, admitted: {sum(r['admitted'] for r in rr)}, "
          f"dropped by reruns: {sum(not r['admitted'] for r in rr)}; dropped by static check: "
          f"{sum(r['static_excluded'] for r in rows)}")
    short = [r["target_id"] for r in out if len(r["steady_retrieved"]) < TOP_K]
    if short:
        print(f"targets with fewer than {TOP_K} admitted examples: {len(short)}")
    print(f"details: {a.audit}")


if __name__ == "__main__":
    main()
