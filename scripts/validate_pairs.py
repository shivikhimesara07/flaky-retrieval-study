#!/usr/bin/env python3
"""
Validate flaky/fixed test pairs (dataset Stage 4: "does it reproduce on our machine?").

For each pair in pairs.json it runs pytest in FRESH processes inside the pair's checkout,
using the project's own Python interpreter (so old projects can use old Python versions),
and decides KEEP / DROP according to the pair's kind:

  NOD      (timing, randomness, unordered collections, ...)
           flaky test alone N times  -> must fail at least once
           fixed test alone N times  -> must pass every time

  OD-Vic   (victim: fails after a polluter)
           victim alone               -> must pass every time
           polluter, then victim      -> victim must fail (at least once)
           FIXED victim: alone + after polluter -> must pass every time

  NIO      (non-idempotent outcome: passes once, fails when run again in the SAME process,
            because the test pollutes state that it itself depends on)
           flaky test once            -> must pass every time
           flaky test twice in one process -> 2nd run must fail (at least once)
           FIXED test twice in one process -> must pass every time

  OD-Vic / OD-Brit with "polluter"/"state_setter" = "auto" (IDoFT does not record them):
           victim: instead of one named test, run it LAST after all other tests in its file;
           if that does not trigger it, after all tests in its top-level test directory.
           brittle: run its file (then its test directory) in normal order; it must pass there.
  OD       (IDoFT's generic order-dependent label): run alone first; passes -> treated as
           OD-Vic, fails -> treated as OD-Brit (both with "auto").

  OD-Brit  (brittle: fails alone, passes after a state-setter)
           brittle alone              -> must fail (at least once)
           state-setter, then brittle -> must pass every time
           FIXED brittle alone        -> must pass every time

The fixed version is tested by temporarily copying the fixed test file over the original
in the checkout, then restoring the original afterwards (no second install needed).

Usage:
  python scripts/validate_pairs.py pairs.json                 # all pairs
  python scripts/validate_pairs.py pairs.json --only p01 p03  # some pairs
  python scripts/validate_pairs.py pairs.json --nod-runs 30 --od-runs 5 --out results.csv
"""
import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import xml.etree.ElementTree as ET
from pathlib import Path

TIMEOUT_S = 300  # per pytest invocation


# ---------------------------------------------------------------- running pytest

TWICE_PLUGIN = """
# Run each test twice in the same process (as NIO detection does): add a second copy of each
# collected test item. Function-scoped fixtures are rebuilt for the copy; module/session-scoped
# fixtures and imported modules are shared, so state the test leaves behind is still there.
import pytest
try:
    from _pytest.unittest import TestCaseFunction
except ImportError:
    TestCaseFunction = ()

def _copy(it):
    if TestCaseFunction and isinstance(it, TestCaseFunction):
        # unittest.TestCase methods: pytest builds the bound test itself from the name
        try:
            return TestCaseFunction.from_parent(it.parent, name=it.name)
        except TypeError:
            return TestCaseFunction.from_parent(it.parent, name=it.name, callobj=it.obj)
    return pytest.Function.from_parent(
        it.parent, name=it.name, callspec=getattr(it, "callspec", None),
        callobj=it.obj, fixtureinfo=it._fixtureinfo, originalname=it.originalname,
        keywords=it.keywords)

def pytest_collection_modifyitems(items):
    out = []
    for it in items:
        out.append(it)
        if isinstance(it, pytest.Function):
            out.append(_copy(it))
    items[:] = out
"""


LAST_PLUGIN = """
# Move the target test to the end of the collected tests, so every other test runs before it.
import os

def pytest_collection_modifyitems(items):
    target = os.environ["VALIDATE_TARGET_LAST"]
    def is_target(it):
        return it.nodeid == target or target.endswith("/" + it.nodeid) or it.nodeid.endswith("/" + target)
    hits = [it for it in items if is_target(it)]
    items[:] = [it for it in items if not is_target(it)] + hits
"""

class _PerThread(threading.local):
    def __getitem__(self, k): return getattr(self, k, "")
    def __setitem__(self, k, v): setattr(self, k, v)


LAST_OUTPUT = _PerThread()  # tail of this thread's most recent pytest output, for diagnostics


def clean_env():
    """Environment for a fresh run: no fixed hash seed, so set/dict-order flakiness can show up."""
    env = dict(os.environ)
    env.pop("PYTHONHASHSEED", None)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def run_pytest(python, repo_dir, node_ids, twice=False, last=None, want=None):
    """
    Run the given test node IDs, in the given order, in one fresh pytest process.
    twice=True runs each test two times in that same process (for NIO); the outcome
    reported is then the LAST run's.
    last=<node id>: node_ids are files/dirs to collect; that test is moved to the end.
    want=<node id>: report this test's outcome (when node_ids are files/dirs).
    Returns {node_id: "passed" | "failed" | "error" | "skipped" | "missing" | "timeout"}.
    """
    with tempfile.TemporaryDirectory() as tmp:
        xml_path = Path(tmp) / "report.xml"
        env = clean_env()
        extra = []
        if twice or last:
            env["PYTHONPATH"] = tmp + os.pathsep + env.get("PYTHONPATH", "")
        if twice:
            (Path(tmp) / "nio_twice_plugin.py").write_text(TWICE_PLUGIN)
            extra += ["-p", "nio_twice_plugin"]
        if last:
            (Path(tmp) / "target_last_plugin.py").write_text(LAST_PLUGIN)
            env["VALIDATE_TARGET_LAST"] = last
            extra += ["-p", "target_last_plugin"]
        cmd = [
            python, "-m", "pytest",
            "-p", "no:randomly",       # keep the order we give (if pytest-randomly is installed)
            "-p", "no:cacheprovider",  # no .pytest_cache state carried between runs
            "-q", "--no-header", "-o", "addopts=",  # ignore project addopts that might reorder/rerun
            f"--junitxml={xml_path}",
            *extra,
            *node_ids,
        ]
        targets = [last] if last else ([want] if want else node_ids)
        try:
            r = subprocess.run(cmd, cwd=repo_dir, env=env, capture_output=True,
                               text=True, timeout=TIMEOUT_S)
            LAST_OUTPUT["stdout"] = (r.stdout + r.stderr)[-3000:]
        except subprocess.TimeoutExpired:
            LAST_OUTPUT["stdout"] = "TIMEOUT"
            return {n: "timeout" for n in targets}
        if not xml_path.exists():
            return {n: "error" for n in targets}
        return {n: outcome_from_junit(xml_path, n) for n in targets}


def outcome_from_junit(xml_path, node_id):
    """Find the <testcase> for a node ID like 'tests/test_b.py::TestX::test_y[param]'."""
    parts = node_id.split("::")
    file_mod = parts[0].replace("/", ".").removesuffix(".py")
    classes = parts[1:-1]
    name = parts[-1]
    result = "missing"
    for tc in ET.parse(xml_path).getroot().iter("testcase"):
        classname = tc.get("classname", "")
        if tc.get("name") != name:
            continue
        if not classname.endswith(".".join([file_mod.split(".")[-1], *classes])):
            continue
        # keep looping: if the test ran several times (NIO), report the last run
        if tc.find("failure") is not None:
            result = "failed"
        elif tc.find("error") is not None:
            result = "error"
        elif tc.find("skipped") is not None:
            result = "skipped"
        else:
            result = "passed"
    return result


def repeat(python, repo_dir, node_ids, target, n, twice=False, last=False):
    """Run node_ids (in order) n times; return the list of outcomes for `target`.
    last=True: node_ids are files/dirs, and `target` is moved to the end of the run."""
    return [run_pytest(python, repo_dir, node_ids, twice, target if last else None, want=target)[target]
            for _ in range(n)]


def auto_scopes(test):
    """Where to look for an unknown polluter/state-setter: the test's file, then its top-level dir."""
    f = test.split("::")[0]
    top = f.split("/")[0] if "/" in f else "."
    return [f] + ([top] if top != f else [])


def others_then(py, repo, test, n, other):
    """Run `test` after `other` (a node id) or, for other == "auto", after the rest of its
    file / test directory. Returns (outcomes, description of what ran before it)."""
    if other != "auto":
        return repeat(py, repo, [other, test], test, n), other
    outs = []
    for scope in auto_scopes(test):
        outs = repeat(py, repo, [scope], test, n, last=True)
        if any_fail(outs):
            return outs, f"all of {scope}"
    return outs, f"all of {scope}"


def summary(outcomes):
    passes = sum(o == "passed" for o in outcomes)
    return f"{passes}/{len(outcomes)} pass"


def all_pass(outcomes):
    return all(o == "passed" for o in outcomes)


def any_fail(outcomes):
    return any(o in ("failed", "error") for o in outcomes)


def check_runnable(outcomes):
    """'missing'/'skipped' means our node ID or setup is wrong, not that the test is flaky."""
    bad = {o for o in outcomes if o in ("missing", "skipped", "timeout")}
    return f"suspicious outcomes {sorted(bad)} - check node ID / environment" if bad else ""


# ---------------------------------------------------------------- fixed version swap

class FixedVersion:
    """Context manager: temporarily replace the test file in the checkout with the fixed one."""

    def __init__(self, repo_dir, test_file, fixed_file):
        self.target = Path(repo_dir) / test_file
        self.fixed = Path(fixed_file)
        self.backup = None

    def __enter__(self):
        self.backup = self.target.read_bytes()
        shutil.copyfile(self.fixed, self.target)
        return self

    def __exit__(self, *exc):
        self.target.write_bytes(self.backup)  # always restore, even on crash/Ctrl-C
        return False


# ---------------------------------------------------------------- per-kind checks

def validate(pair, nod_runs, od_runs):
    py, repo, kind = pair["python"], pair["repo_dir"], pair["kind"]
    test = pair["flaky_test"]
    row = {"id": pair["id"], "kind": kind, "flaky_test": test}
    notes = []

    if kind == "OD":  # generic label: decide victim vs brittle by running it alone
        alone = repeat(py, repo, [test], test, 3)
        kind = "OD-Vic" if all_pass(alone) else "OD-Brit"
        pair = dict(pair, polluter="auto", state_setter="auto")
        row["kind"] = f"OD->{kind}"

    if kind == "NOD":
        flaky = repeat(py, repo, [test], test, nod_runs)
        with FixedVersion(repo, pair["test_file"], pair["fixed_test_file"]):
            fixed = repeat(py, repo, [test], test, nod_runs)
        row.update(flaky_alone=summary(flaky), fixed_alone=summary(fixed))
        keep = any_fail(flaky) and all_pass(fixed)
        if not any_fail(flaky):
            notes.append(f"flaky test never failed in {nod_runs} runs")
        if not all_pass(fixed):
            notes.append("fixed test still fails")
        notes.append(check_runnable(flaky + fixed))

    elif kind == "OD-Vic":
        pol = pair.get("polluter", "auto")
        alone = repeat(py, repo, [test], test, od_runs)
        polluted, ran_before = others_then(py, repo, test, od_runs, pol)
        with FixedVersion(repo, pair["test_file"], pair["fixed_test_file"]):
            fixed_alone = repeat(py, repo, [test], test, od_runs)
            if pol == "auto":
                scope = ran_before.removeprefix("all of ")
                fixed_polluted = repeat(py, repo, [scope], test, od_runs, last=True)
            else:
                fixed_polluted = repeat(py, repo, [pol, test], test, od_runs)
        notes.append(f"ran before it: {ran_before}")
        row.update(flaky_alone=summary(alone), flaky_after_other=summary(polluted),
                   fixed_alone=summary(fixed_alone), fixed_after_other=summary(fixed_polluted))
        keep = all_pass(alone) and any_fail(polluted) and all_pass(fixed_alone) and all_pass(fixed_polluted)
        if not all_pass(alone):
            notes.append("victim fails alone -> broken or not order-dependent")
        if not any_fail(polluted):
            notes.append("polluter order did not make victim fail")
        if not (all_pass(fixed_alone) and all_pass(fixed_polluted)):
            notes.append("fixed victim still fails")
        notes.append(check_runnable(alone + polluted + fixed_alone + fixed_polluted))

    elif kind == "NIO":
        once = repeat(py, repo, [test], test, od_runs)
        twice = repeat(py, repo, [test], test, od_runs, twice=True)
        with FixedVersion(repo, pair["test_file"], pair["fixed_test_file"]):
            fixed_twice = repeat(py, repo, [test], test, od_runs, twice=True)
        row.update(flaky_alone=summary(once), flaky_after_other=summary(twice),
                   fixed_after_other=summary(fixed_twice))
        keep = all_pass(once) and any_fail(twice) and all_pass(fixed_twice)
        if not all_pass(once):
            notes.append("fails on its first run -> broken, not NIO")
        if not any_fail(twice):
            notes.append("second run in same process did not fail")
        if not all_pass(fixed_twice):
            notes.append("fixed test still fails on second run")
        notes.append(check_runnable(once + twice + fixed_twice))

    elif kind == "OD-Brit":
        setter = pair.get("state_setter", "auto")
        alone = repeat(py, repo, [test], test, od_runs)
        if setter == "auto":
            # a brittle test passes in the suite's normal order (some earlier test sets up what it
            # needs), so run its file - then its test directory - in normal order
            for scope in auto_scopes(test):
                after_setter = repeat(py, repo, [scope], test, od_runs)
                if all_pass(after_setter):
                    break
            notes.append(f"ran with: all of {scope} (normal order)")
        else:
            after_setter = repeat(py, repo, [setter, test], test, od_runs)
        with FixedVersion(repo, pair["test_file"], pair["fixed_test_file"]):
            fixed_alone = repeat(py, repo, [test], test, od_runs)
        row.update(flaky_alone=summary(alone), flaky_after_other=summary(after_setter),
                   fixed_alone=summary(fixed_alone))
        keep = any_fail(alone) and all_pass(after_setter) and all_pass(fixed_alone)
        if not any_fail(alone):
            notes.append("brittle test passes alone")
        if not all_pass(after_setter):
            notes.append("fails even after state-setter")
        if not all_pass(fixed_alone):
            notes.append("fixed brittle test still fails alone")
        notes.append(check_runnable(alone + after_setter + fixed_alone))

    else:
        raise ValueError(f"{pair['id']}: unknown kind {kind!r} (use NOD, NIO, OD, OD-Vic, OD-Brit)")

    row["decision"] = "KEEP" if keep else "DROP"
    row["notes"] = "; ".join(n for n in notes if n)
    return row


# ---------------------------------------------------------------- main

FIELDS = ["id", "kind", "flaky_test", "decision", "flaky_alone", "flaky_after_other",
          "fixed_alone", "fixed_after_other", "notes"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pairs_json")
    ap.add_argument("--only", nargs="*", help="pair IDs to run")
    ap.add_argument("--nod-runs", type=int, default=30)
    ap.add_argument("--od-runs", type=int, default=5)
    ap.add_argument("--out", default="validation_results.csv")
    args = ap.parse_args()

    base = Path(args.pairs_json).resolve().parent
    pairs = json.loads(Path(args.pairs_json).read_text())
    if args.only:
        pairs = [p for p in pairs if p["id"] in args.only]

    rows = []
    for p in pairs:
        # relative paths in pairs.json are relative to the json file
        for k in ("repo_dir", "fixed_test_file"):
            if k in p and not Path(p[k]).is_absolute():
                p[k] = str((base / p[k]).resolve())
        print(f"[{p['id']}] {p['kind']}  {p['flaky_test']} ...", flush=True)
        try:
            row = validate(p, args.nod_runs, args.od_runs)
        except Exception as e:  # keep going; one bad pair shouldn't stop the batch
            row = {"id": p["id"], "kind": p.get("kind"), "flaky_test": p.get("flaky_test"),
                   "decision": "ERROR", "notes": repr(e)}
        print(f"    -> {row['decision']}  {row.get('notes', '')}", flush=True)
        rows.append(row)

    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    kept = sum(r["decision"] == "KEEP" for r in rows)
    print(f"\n{kept}/{len(rows)} pairs kept. Results: {args.out}")


if __name__ == "__main__":
    sys.exit(main())
