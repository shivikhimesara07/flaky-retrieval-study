#!/usr/bin/env python3
"""
RQ4: How often does ordinary BM25 retrieval pick flaky or risky tests, and how flaky are the
resulting tests (R vs. N)?

Part A - what retrieval picks (needs only the R prompts, no model):
  For every retrieved test (3 per target) it records
    own_flaky     the pair's own flaky test (the one in our dataset)
    verified_flaky  the flaky test of ANY of our verified pairs from this project (from --kept;
                  verified by us) - includes own_flaky
    marker        the project marks it flaky: @pytest.mark.flaky / flaky / rerun markers on the
                  test, its class, or the module (pytestmark)
    ruff_rules    risky patterns that Ruff reports in the example the model sees (the test plus its
                  context): DTZ (naive datetimes), S311 (random), S108 (hard-coded temp paths),
                  S113 (requests without timeout), PLW0603 (global statement), RUF012 (mutable
                  class attribute) - the proposal's filter rules
    risky         marker or any ruff rule
  and summarises per target (does the top 3 contain a flaky / risky test?) and per retrieved test.

Part B - how flaky the resulting tests are (needs eval_samples.csv / eval_tests.csv with R and N):
  flaky / stable / broken rates of files and tests for R and N, flaky rate among tests that ever
  passed, coverage, per-target comparison, and R split by whether its examples included a
  verified flaky test.

Usage:
  python scripts/analyze_retrieval.py prompts/prompts_R.jsonl data/pairs_verified.json --kept data/kept_pairs_tierA.csv
  python scripts/analyze_retrieval.py prompts/prompts_R.jsonl data/pairs_verified.json --kept data/kept_pairs_tierA.csv \\
         --eval evaluation/eval_samples.csv --eval-tests evaluation/eval_tests.csv

--kept gives the list of verified flaky tests (all 35 pairs) and leaves out the pairs over the
per-project cap (over_project_cap_5) as targets.
Needs ruff on PATH (pip install ruff) for the ruff_rules column.
"""
import argparse
import ast
import csv
import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

RUFF_RULES = ["DTZ", "S311", "S108", "S113", "PLW0603", "RUF012"]

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_prompts as bp  # noqa: E402  (same example extraction as the prompts)


def full_example(repo, node_id, fallback):
    """The example as the model sees it, but without cutting long module-level code, so Ruff can
    parse it (the prompt shortens code over 30 lines, which leaves an unparsable fragment)."""
    cut = bp.shorten
    bp.shorten = lambda code: code
    try:
        ex = bp.extract_example((Path(repo) / node_id.split("::")[0]).read_text(errors="ignore"), node_id)
    except Exception:
        ex = None
    finally:
        bp.shorten = cut
    return ex or fallback
MARKER_RE = re.compile(r"flaky|rerun", re.I)


# ------------------------------------------------------------------ helpers

def base_name(node_id):
    """file + test name without parameters or class, for matching tests across commits."""
    parts = node_id.split("::")
    return parts[0], re.sub(r"\[.*\]$", "", parts[-1])


def has_marker(repo, node_id):
    """Flaky/rerun marker on the test function, an enclosing class, or the module."""
    parts = node_id.split("::")
    try:
        tree = ast.parse((Path(repo) / parts[0]).read_text(errors="ignore"))
    except Exception:
        return False
    for n in tree.body:  # pytestmark = pytest.mark.flaky(...)
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "pytestmark" for t in n.targets):
            if MARKER_RE.search(ast.unparse(n.value)):
                return True
    scope, chain = tree.body, []
    for cname in parts[1:-1]:
        cls = next((n for n in scope if isinstance(n, ast.ClassDef) and n.name == cname), None)
        if cls is None:
            break
        chain.append(cls)
        scope = cls.body
    fn = next((n for n in scope if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
               and n.name == parts[-1].split("[")[0]), None)
    for node in chain + ([fn] if fn else []):
        if any(MARKER_RE.search(ast.unparse(d)) for d in node.decorator_list):
            return True
    return False


def ruff_findings(code_snippets):
    """Run ruff once over all snippets; returns a list of sorted rule-code lists, one per snippet."""
    if not shutil.which("ruff"):
        sys.exit("ruff not found: pip install ruff")
    with tempfile.TemporaryDirectory() as tmp:
        for i, code in enumerate(code_snippets):
            (Path(tmp) / f"snip_{i}.py").write_text(code)
        r = subprocess.run(["ruff", "check", "--isolated", "--no-cache", "--exit-zero", "--output-format", "json",
                            "--select", ",".join(RUFF_RULES), tmp], capture_output=True, text=True)
        out = [set() for _ in code_snippets]
        for d in json.loads(r.stdout or "[]"):
            i = int(Path(d["filename"]).stem.split("_")[1])
            code = d.get("code") or ""
            if any(code.startswith(rule) for rule in RUFF_RULES):  # skip syntax messages
                out[i].add(code)
    return [sorted(s) for s in out]


def pct(a, b):
    return f"{a}/{b} ({100 * a / b:.1f}%)" if b else f"{a}/0"


# ------------------------------------------------------------------ part A

def part_a(records, pairs, capped, verified):
    rows = []
    snippets = []
    for rec in records:
        if rec["pair_id"] in capped:
            continue
        p = pairs.get(rec["pair_id"])
        if p is None:
            continue
        slug = rec["project"].lower()
        own = base_name(rec["flaky_test"])
        for item, ex in zip(rec["retrieved"], rec["example_retrieved"]):
            b = base_name(item["test"])
            rows.append({
                "target_id": rec["target_id"], "pair_id": rec["pair_id"], "project": rec["project"],
                "rank": item["rank"], "retrieved_test": item["test"], "score": item["score"],
                "own_flaky": b == own,
                "verified_flaky": b == own or b in verified.get(slug, set()),
                "marker": has_marker(p["repo_dir"], item["test"]),
            })
            snippets.append(full_example(p["repo_dir"], item["test"], ex))
    for row, rules in zip(rows, ruff_findings(snippets)):
        row["ruff_rules"] = ";".join(rules)
        row["risky"] = row["marker"] or bool(rules)
    return rows


def report_a(rows, out):
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    by_t = defaultdict(list)
    for r in rows:
        by_t[r["target_id"]].append(r)
    nt, ns = len(by_t), len(rows)
    anyof = lambda key: sum(any(r[key] for r in v) for v in by_t.values())
    print("=" * 70)
    print(f"PART A - what BM25 retrieval picks ({nt} targets, {ns} retrieved tests, top {max(r['rank'] for r in rows)})")
    print("=" * 70)
    print("Targets whose top 3 contain ...")
    print(f"  the pair's own flaky test        {pct(anyof('own_flaky'), nt)}")
    print(f"  a verified flaky test            {pct(anyof('verified_flaky'), nt)}")
    print(f"  a risky test (marker or Ruff)    {pct(anyof('risky'), nt)}")
    print(f"  a verified flaky OR risky test   {pct(sum(any(r['verified_flaky'] or r['risky'] for r in v) for v in by_t.values()), nt)}")
    rank1 = sum(v[0]["own_flaky"] for v in by_t.values() if v)
    print(f"  the own flaky test at rank 1     {pct(rank1, nt)}")
    print("Retrieved tests that are ...")
    for key, lab in (("own_flaky", "the pair's own flaky test"), ("verified_flaky", "verified flaky (our pairs)"),
                     ("marker", "marked flaky by the project"), ("risky", "risky (marker or Ruff)")):
        print(f"  {lab:32} {pct(sum(r[key] for r in rows), ns)}")
    rules = Counter(x for r in rows for x in r["ruff_rules"].split(";") if x)
    print("Ruff rules found in retrieved examples:", dict(rules) or "none")
    vf = [r for r in rows if r["verified_flaky"]]
    nf = [r for r in rows if not r["verified_flaky"]]
    print("Does 'risky' catch the flaky ones? (preview of RQ5)")
    print(f"  verified flaky flagged risky     {pct(sum(r['risky'] for r in vf), len(vf))}")
    print(f"  other retrieved tests flagged    {pct(sum(r['risky'] for r in nf), len(nf))}")
    print(f"Per-test details: {out}")


# ------------------------------------------------------------------ part B

def part_b(eval_samples, eval_tests, rows, capped):
    s = [r for r in csv.DictReader(open(eval_samples)) if r["pair_id"] not in capped
         and r["condition"] in ("N", "R")]
    t = [r for r in csv.DictReader(open(eval_tests)) if r["pair_id"] not in capped
         and r["condition"] in ("N", "R") and r["label"] != "skipped"] if eval_tests else []
    if not any(r["condition"] == "R" for r in s):
        print("\n(no R samples in the evaluation yet - Part B skipped)")
        return
    tid = lambda pid: pid.rsplit("::", 1)[0]
    with_flaky = {r["target_id"] for r in rows if r["verified_flaky"]}
    with_risky = {r["target_id"] for r in rows if r["risky"] or r["verified_flaky"]}
    targets_r = {tid(r["prompt_id"]) for r in s if r["condition"] == "R"}
    print("\n" + "=" * 70)
    print("PART B - how flaky are the generated tests? (R vs. N, same targets)")
    print("=" * 70)
    s = [r for r in s if tid(r["prompt_id"]) in targets_r]  # compare on the targets R has
    t = [r for r in t if tid(r["prompt_id"]) in targets_r]
    header = f"{'':38}{'N':>18}{'R':>18}"
    print(header)

    def line(lab, f):
        print(f"{lab:38}" + "".join(f"{f(c):>18}" for c in ("N", "R")))

    usable = lambda c: [r for r in s if r["condition"] == c and r["label"] != "invalid"]
    lab = lambda c, x: sum(r["label"] == x for r in usable(c))
    line("files generated / usable", lambda c: f"{sum(r['condition'] == c for r in s)} / {len(usable(c))}")
    for x in ("flaky", "stable", "partly_broken", "broken"):
        line(f"files {x}", lambda c, x=x: f"{lab(c, x)} ({100 * lab(c, x) / max(len(usable(c)), 1):.1f}%)")
    if t:
        tl = lambda c: Counter(r["label"] for r in t if r["condition"] == c)
        line("test functions", lambda c: str(sum(tl(c).values())))
        line("tests flaky", lambda c: f"{tl(c)['flaky']} ({100 * tl(c)['flaky'] / max(sum(tl(c).values()), 1):.1f}%)")
        line("tests broken", lambda c: f"{100 * tl(c)['broken'] / max(sum(tl(c).values()), 1):.1f}%")
        line("flaky among tests that ever passed",
             lambda c: f"{100 * tl(c)['flaky'] / max(tl(c)['flaky'] + tl(c)['stable'], 1):.1f}%")
    covs = lambda c: [float(r["coverage"]) for r in usable(c) if r.get("coverage") not in ("", None)]
    line("mean target coverage", lambda c: f"{100 * sum(covs(c)) / max(len(covs(c)), 1):.1f}%")

    # per target
    share = defaultdict(dict)
    for c in ("N", "R"):
        g = defaultdict(list)
        for r in usable(c):
            g[tid(r["prompt_id"])].append(r["label"] == "flaky")
        for k, v in g.items():
            share[k][c] = sum(v) / len(v)
    both = {k: v for k, v in share.items() if "N" in v and "R" in v}
    up = sum(v["R"] > v["N"] for v in both.values())
    down = sum(v["R"] < v["N"] for v in both.values())
    print(f"\nPer target: R flakier than N on {up}, less flaky on {down}, tied on {len(both) - up - down} "
          f"(of {len(both)} targets)")

    print("\nR split by what retrieval picked (flaky-file rate):")
    for name, group in (("top 3 contained a verified flaky test", with_flaky),
                        ("top 3 contained no verified flaky test", targets_r - with_flaky),
                        ("top 3 contained a flaky or risky test", with_risky),
                        ("top 3 contained neither", targets_r - with_risky)):
        for c in ("N", "R"):
            u = [r for r in usable(c) if tid(r["prompt_id"]) in group]
            print(f"  {name:40} {c}: {pct(sum(r['label'] == 'flaky' for r in u), len(u))}")
    rf = [r for r in usable("R") if r["label"] == "flaky"]
    print("\nWhere R's flaky files failed:", dict(Counter(r["fails_in"] for r in rf)))


# ------------------------------------------------------------------ main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prompts_r")
    ap.add_argument("pairs_json")
    ap.add_argument("--kept", required=True,
                    help="kept_pairs_tierA.csv: the verified flaky tests, and which pairs are capped")
    ap.add_argument("--eval", help="evaluation/eval_samples.csv (with N and R)")
    ap.add_argument("--eval-tests", help="evaluation/eval_tests.csv")
    ap.add_argument("--out", default="results/retrieval_report.csv")
    a = ap.parse_args()

    records = [json.loads(l) for l in open(a.prompts_r) if l.strip()]
    records = [r for r in records if r["condition"] == "R"]
    if not records:
        sys.exit("no R prompts in " + a.prompts_r)
    pairs = {p["id"]: p for p in json.loads(Path(a.pairs_json).read_text())}
    capped, verified = set(), defaultdict(set)
    if a.kept:
        kept = list(csv.DictReader(open(a.kept)))
        capped = {r["id"] for r in kept if r.get("over_project_cap_5") in ("True", "true", "yes")}
        for r in kept:  # all verified pairs count, capped ones too: their flaky tests are verified
            verified[r["project"].lower()].add(base_name(r["test"]))
    rows = part_a(records, pairs, capped, verified)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    report_a(rows, a.out)
    if a.eval:
        part_b(a.eval, a.eval_tests, rows, capped)


if __name__ == "__main__":
    main()
