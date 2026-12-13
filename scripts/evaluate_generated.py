#!/usr/bin/env python3
"""
Evaluate generated tests: are they stable, flaky or broken, and how much of the target do they cover?

For every sample in generations.jsonl (from generate_ollama.py):
  1. reset the pair's pre-fix checkout (git checkout + git clean), copy the sample in at its
     save_path (one file per sample)
  2. run it in fresh pytest processes, with no fixed PYTHONHASHSEED:
       --alone N     (default 10)  the sample file on its own        -> problems inside the test
       --shuffled N  (default 20)  the sample + the flaky test's module, in a random order
                                    (new seed every run)             -> interference through shared state
       --twice N     (default 3)   every test run twice in one process; the 2nd run counts
                                                                       -> non-idempotent (NIO) tests
  3. label every test function:  stable = passed every run,  flaky = passed some and failed some,
     broken = never passed,  skipped = only skipped.  Flaky tests also get WHERE they failed
     (alone / shuffled / second run).
     A sample (file) is flaky if any of its tests is flaky; broken if none of its tests ever pass;
     partly_broken if some tests are broken and none flaky; stable otherwise.
  4. one extra run under coverage.py: line coverage of the target function
  5. remove the sample and reset the checkout, so samples never affect each other

Leftovers between the runs of ONE sample are kept on purpose (a test that leaves a file behind and
fails next time is flaky); they are cleaned before the next sample.

Paths to the checkouts and venvs are taken from pairs_verified.json (this machine), not from the
generations file. Samples of the same pair run one after another; different pairs run in parallel.

Outputs (in --out, default evaluation/):
  eval_samples.csv   one row per sample: label, counts, coverage, failure locations
  eval_tests.csv     one row per test function: pass counts per run type, label
  summary.csv        per condition: samples, usable, flaky rate, stable (pass) rate, broken rate,
                     mean coverage - at sample level and at test level
  eval_samples.jsonl full details (used to resume: finished samples are skipped)

Usage:
  python scripts/evaluate_generated.py generations/generations.jsonl data/pairs_verified.json
  python scripts/evaluate_generated.py generations/generations.jsonl data/pairs_verified.json --limit 6 --workers 2
"""
import argparse
import ast
import csv
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate_pairs as vp  # noqa: E402  (reuses the run-twice plugin and clean environment)

TIMEOUT_S = 120  # per pytest run; change with --run-timeout
MAX_TIMEOUTS = 2  # a sample whose runs time out this often is labelled broken (hangs) and stopped

SHUFFLE_PLUGIN = """
import os, random
def pytest_collection_modifyitems(items):
    random.Random(int(os.environ["EVAL_SHUFFLE_SEED"])).shuffle(items)
"""

LOCKS = defaultdict(threading.Lock)
OUT_LOCK = threading.Lock()

# --- Ctrl+C safety -------------------------------------------------------------------------
# Every child process runs in its OWN process group, so the terminal's Ctrl+C (which goes to the
# whole foreground group) cannot kill a pytest run in the middle of a sample and leave a damaged
# result. On Ctrl+C the main thread sets STOP, kills the live children itself, and the sample in
# progress is dropped without being recorded (it is simply evaluated again next time).
STOP = threading.Event()
LIVE = set()
LIVE_LOCK = threading.Lock()


class Interrupted(Exception):
    pass


def kill_group(proc):
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def kill_live():
    with LIVE_LOCK:
        procs = list(LIVE)
    for pr in procs:
        kill_group(pr)


def run_group(cmd, cwd=None, env=None, timeout=None, check_stop=True):
    """Run a command in its own process group. Returns (exit code or None if it timed out, output).
    A timeout kills the whole group (also anything the test started). Raises Interrupted after Ctrl+C."""
    proc = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, start_new_session=True)
    with LIVE_LOCK:
        LIVE.add(proc)
    try:
        out, _ = proc.communicate(timeout=timeout)
        code = proc.returncode
    except subprocess.TimeoutExpired:
        kill_group(proc)
        out, _ = proc.communicate()
        code = None
    finally:
        with LIVE_LOCK:
            LIVE.discard(proc)
    if check_stop and STOP.is_set():
        raise Interrupted()
    return code, out or ""


# ------------------------------------------------------------------ pytest runs

def run_pytest(py, repo, args, twice=False, shuffle_seed=None, timeout=None):
    """One fresh pytest process. Returns ({test_key: outcome}, collection_error_text)."""
    with tempfile.TemporaryDirectory() as tmp:
        xml = Path(tmp) / "r.xml"
        env = vp.clean_env()
        env["PYTHONPATH"] = tmp + os.pathsep + env.get("PYTHONPATH", "")
        extra = []
        if twice:
            (Path(tmp) / "eval_twice.py").write_text(vp.TWICE_PLUGIN)
            extra += ["-p", "eval_twice"]
        if shuffle_seed is not None:
            (Path(tmp) / "eval_shuffle.py").write_text(SHUFFLE_PLUGIN)
            env["EVAL_SHUFFLE_SEED"] = str(shuffle_seed)
            extra += ["-p", "eval_shuffle"]
        cmd = [py, "-m", "pytest", "-p", "no:randomly", "-p", "no:cacheprovider", "-q", "--no-header",
               "-o", "addopts=", f"--junitxml={xml}", *extra, *args]
        code, out = run_group(cmd, cwd=repo, env=env, timeout=timeout or TIMEOUT_S)
        if code is None:
            return None, "timeout"
        if not xml.exists():
            return {}, out[-1500:]
        results = {}
        for tc in ET.parse(xml).getroot().iter("testcase"):
            key = f"{tc.get('classname', '')}::{tc.get('name')}"
            if tc.find("failure") is not None:
                o = "failed"
            elif tc.find("error") is not None:
                o = "error"
            elif tc.find("skipped") is not None:
                o = "skipped"
            else:
                o = "passed"
            results[key] = o  # with run-twice the 2nd run overwrites the 1st
        return results, out[-1500:]


def sample_keys(results, stem):
    """Only the tests that belong to the generated file (matched by its unique file name, because
    pytest's class names are relative to its rootdir, which is not always the project root)."""
    return {k: v for k, v in results.items() if stem in k.split("::")[0].split(".")}


def defined_tests(code):
    """Names of tests DEFINED in the generated file: test functions and Test* classes.
    (A class imported from another test module would otherwise be collected again.)"""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return None
    funcs = {n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    classes = {n.name for n in tree.body if isinstance(n, ast.ClassDef)}
    return funcs, classes


def keep_defined(results, defined):
    if defined is None:
        return results
    funcs, classes = defined
    out = {}
    for k, v in results.items():
        cls_path, name = k.split("::", 1)
        base = name.split("[")[0]
        last = cls_path.split(".")[-1]
        if last in classes or (base in funcs and last not in classes):
            out[k] = v
    return out


def run_outcomes(r, stem, expected):
    """Outcomes of one run for the sample's tests. A run where the file did not even load
    (no results for it) counts as an error for every test."""
    if r is None:
        return {k: "timeout" for k in expected}
    got = sample_keys(r, stem)
    return got if got else {k: "error" for k in expected}


# ------------------------------------------------------------------ checkout handling

def reset_checkout(repo):
    run_group(["git", "-C", str(repo), "checkout", "-q", "--", "."], timeout=120, check_stop=False)
    # -d: untracked dirs too; no -x, so ignored files (e.g. *.egg-info of an editable install) stay
    run_group(["git", "-C", str(repo), "clean", "-q", "-f", "-d"], timeout=120, check_stop=False)


def target_lines(repo, target_file, target):
    """(start, end) line range of the target function in the checkout, or None."""
    try:
        tree = ast.parse((Path(repo) / target_file).read_text(errors="ignore"))
    except Exception:
        return None
    scope = tree.body
    parts = target.split(".")
    for c in parts[:-1]:
        cls = next((n for n in scope if isinstance(n, ast.ClassDef) and n.name == c), None)
        if cls is None:
            return None
        scope = cls.body
    fn = next((n for n in scope if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == parts[-1]), None)
    return (fn.lineno, fn.end_lineno) if fn else None


def coverage_of_target(py, repo, rel_test, target_file, target):
    rng = target_lines(repo, target_file, target)
    if not rng:
        return None
    run_group(["uv", "pip", "install", "-q", "--python", py, "coverage"], timeout=180)
    with tempfile.TemporaryDirectory() as tmp:
        env = vp.clean_env()
        env["COVERAGE_FILE"] = str(Path(tmp) / ".cov")
        # measure by PACKAGE, not by path: some projects are installed as a copy in site-packages,
        # and the tests import that copy instead of the checkout
        parts = Path(target_file).with_suffix("").parts
        parts = parts[1:] if parts and parts[0] == "src" else parts
        code, _ = run_group([py, "-m", "coverage", "run", f"--source={parts[0]}", "-m", "pytest",
                             "-q", "-p", "no:cacheprovider", "-p", "no:randomly", "-o", "addopts=", rel_test],
                            cwd=repo, env=env, timeout=TIMEOUT_S)
        if code is None:
            return None
        js = Path(tmp) / "c.json"
        run_group([py, "-m", "coverage", "json", "-o", str(js)], cwd=repo, env=env, timeout=120)
        if not js.exists():  # "no data": the tests never reached the target's file
            return 0.0
        files = json.loads(js.read_text()).get("files", {})
    suffix = "/".join(parts) + ".py"
    info = next((v for k, v in files.items() if k.replace("\\", "/").endswith(suffix)), None)
    if not info:
        return 0.0
    lo, hi = rng
    body = lambda ls: {l for l in ls if lo < l <= hi}  # skip the def line (runs at import)
    ex, miss = body(info.get("executed_lines", [])), body(info.get("missing_lines", []))
    return round(len(ex) / (len(ex) + len(miss)), 3) if (ex or miss) else None


# ------------------------------------------------------------------ one sample

def label_test(alone, shuffled, twice):
    allr = alone + shuffled + twice
    ran = [o for o in allr if o != "skipped" and o != "missing"]
    if not ran:
        return "skipped", ""
    ok = [o == "passed" for o in ran]
    if all(ok):
        return "stable", ""
    if not any(ok):
        return "broken", ""
    where = []
    if any(o in ("failed", "error", "timeout") for o in alone):
        where.append("alone")
    if any(o in ("failed", "error", "timeout") for o in shuffled):
        where.append("shuffled")
    if any(o in ("failed", "error", "timeout") for o in twice):
        where.append("second_run")
    return "flaky", "+".join(where)


def evaluate_sample(g, pair, a, seed_base):
    repo, py = Path(pair["repo_dir"]), pair["python"]
    res = {k: g.get(k) for k in ("prompt_id", "sample", "pair_id", "target_id", "condition", "project",
                                 "pattern", "target", "model")}
    if g.get("status") != "ok" or not g.get("code_file") or not Path(g["code_file"]).exists():
        res.update(label="invalid", reason=g.get("status", "no code"))
        return res, []
    rel = re.sub(r"\.py$", f"_s{g['sample']}.py", g["save_path"])
    stem = Path(rel).stem
    flaky_module = pair["test_file"]
    with LOCKS[str(repo)]:
        reset_checkout(repo)
        dest = repo / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(g["code_file"], dest)
        try:
            runs = {"alone": [], "shuffled": [], "twice": []}
            first, msg = run_pytest(py, repo, [rel])
            if first is None:
                res.update(label="broken", reason="timeout")
                return res, []
            defined = defined_tests(Path(g["code_file"]).read_text(errors="ignore"))
            first = keep_defined(sample_keys(first, stem), defined)
            if not first:
                res.update(label="broken", reason="does not run: " + last_line(msg))
                return res, []
            runs["alone"].append(first)
            timeouts = [0]

            def do(kind, args, **kw):
                """One run of the generated file on its own (alone / run-twice). A timeout here is the
                generated test's own fault: it counts as a failure, and two of them stop the sample."""
                if STOP.is_set():
                    raise Interrupted()
                r, _ = run_pytest(py, repo, args, **kw)
                if r is None:
                    timeouts[0] += 1
                runs[kind].append(run_outcomes(r, stem, first))
                return timeouts[0] < MAX_TIMEOUTS

            def hung():
                res.update(label="broken", reason=f"hangs (a run took over {TIMEOUT_S}s, {timeouts[0]} times)")
                return res, []

            for _ in range(a.alone - 1):
                if not do("alone", [rel]):
                    return hung()
            # Shuffled runs also contain the PROJECT's test module, and some project tests hang in
            # certain orders by themselves (e.g. volux starts sync threads that never stop). A shuffled
            # run that times out says nothing about the generated tests, so it is DISCARDED and replaced
            # by a run with the next seed (up to --shuffled extra attempts), and counted separately.
            sh_args = [rel] if flaky_module == rel else [rel, flaky_module]
            discarded, seed_i = 0, 0
            while len(runs["shuffled"]) < a.shuffled and seed_i < 2 * a.shuffled:
                if STOP.is_set():
                    raise Interrupted()
                r, _ = run_pytest(py, repo, sh_args, shuffle_seed=seed_base + seed_i)
                seed_i += 1
                if r is None:
                    discarded += 1
                    continue
                runs["shuffled"].append(run_outcomes(r, stem, first))
            res["discarded_shuffled_runs"] = discarded
            for _ in range(a.twice):
                if not do("twice", [rel], twice=True):
                    return hung()
            cov = None
            if not a.no_coverage and g.get("target_file"):
                reset_checkout(repo)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(g["code_file"], dest)
                cov = coverage_of_target(py, repo, rel, g["target_file"], g["target"])
        finally:
            if dest.exists():
                dest.unlink()
            reset_checkout(repo)

    tests = []
    for key in sorted(first):
        get = lambda lst: [r.get(key, "missing") for r in lst]
        al, sh, tw = get(runs["alone"]), get(runs["shuffled"]), get(runs["twice"])
        lab, where = label_test(al, sh, tw)
        p = lambda lst: f"{sum(o == 'passed' for o in lst)}/{len(lst)}"
        tests.append({"prompt_id": g["prompt_id"], "sample": g["sample"], "condition": g["condition"],
                      "pair_id": g["pair_id"], "test": key.split("::", 1)[1] if "::" in key else key,
                      "label": lab, "fails_in": where, "alone_pass": p(al), "shuffled_pass": p(sh),
                      "second_run_pass": p(tw)})
    labels = Counter(t["label"] for t in tests)
    if labels["flaky"]:
        lab = "flaky"
    elif labels["stable"] == 0 and labels["broken"]:
        lab = "broken"
    elif labels["broken"]:
        lab = "partly_broken"
    elif labels["stable"]:
        lab = "stable"
    else:
        lab = "skipped"
    res.update(label=lab, n_tests=len(tests), n_stable=labels["stable"], n_flaky=labels["flaky"],
               n_broken=labels["broken"], n_skipped=labels["skipped"],
               fails_in="+".join(sorted({w for t in tests for w in t["fails_in"].split("+") if w})),
               coverage=cov, python=py, repo_dir=str(repo))
    return res, tests


def last_line(msg):
    lines = [l for l in (msg or "").splitlines() if l.strip()]
    errs = [l for l in lines if l.startswith("E ") or "Error" in l]
    return (errs[-1] if errs else (lines[-1] if lines else ""))[:150]


# ------------------------------------------------------------------ summary

def summarize(samples, tests):
    rows = []
    by_cond = defaultdict(list)
    for s in samples:
        by_cond[s["condition"]].append(s)
    tests_by = defaultdict(list)
    for t in tests:
        tests_by[t["condition"]].append(t)
    for cond in sorted(by_cond, key=lambda c: ["N", "F", "X", "FX", "R", "S"].index(c) if c in "N F X FX R S".split() else 9):
        ss = by_cond[cond]
        usable = [s for s in ss if s["label"] != "invalid"]
        n = len(usable) or 1
        c = Counter(s["label"] for s in usable)
        tl = Counter(t["label"] for t in tests_by[cond] if t["label"] != "skipped")
        nt = sum(tl.values()) or 1
        covs = [s["coverage"] for s in usable if isinstance(s.get("coverage"), (int, float))]
        rows.append({
            "condition": cond, "samples": len(ss), "usable_samples": len(usable),
            "sample_flaky_rate": round(c["flaky"] / n, 3),
            "sample_stable_rate": round(c["stable"] / n, 3),
            "sample_broken_rate": round((c["broken"]) / n, 3),
            "sample_partly_broken_rate": round(c["partly_broken"] / n, 3),
            "tests": sum(tl.values()), "test_flaky_rate": round(tl["flaky"] / nt, 3),
            "test_pass_rate": round(tl["stable"] / nt, 3), "test_broken_rate": round(tl["broken"] / nt, 3),
            "mean_target_coverage": round(sum(covs) / len(covs), 3) if covs else "",
        })
    return rows


def write_csv(path, rows, fields=None):
    fields = fields or (list(rows[0].keys()) if rows else [])
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


# ------------------------------------------------------------------ main

def main():
    global TIMEOUT_S
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("generations")
    ap.add_argument("pairs_json")
    ap.add_argument("--prompts", default="prompts/prompts.jsonl", help="to look up target_file if missing")
    ap.add_argument("--alone", type=int, default=10)
    ap.add_argument("--shuffled", type=int, default=20)
    ap.add_argument("--twice", type=int, default=3)
    ap.add_argument("--seed", type=int, default=50000, help="shuffle seeds: seed + sample offset + run")
    ap.add_argument("--conditions", nargs="+")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--workers", type=int, default=4, help="pairs evaluated in parallel")
    ap.add_argument("--no-coverage", action="store_true")
    ap.add_argument("--run-timeout", type=int, default=TIMEOUT_S,
                    help="seconds before one pytest run is stopped; a sample that times out twice is labelled broken (hangs)")
    ap.add_argument("--out", default="evaluation")
    a = ap.parse_args()

    TIMEOUT_S = a.run_timeout
    gens = [json.loads(l) for l in open(a.generations) if l.strip()]
    gens = [g for g in gens if g.get("status") != "request_failed"]
    # keep the latest record per (prompt, sample, model)
    latest = {}
    for g in gens:
        latest[(g["prompt_id"], g["sample"], g.get("model"))] = g
    gens = list(latest.values())
    if a.conditions:
        gens = [g for g in gens if g["condition"] in a.conditions]
    if a.limit:
        gens = gens[:a.limit]

    pairs = {p["id"]: p for p in json.loads(Path(a.pairs_json).read_text())}
    tf = {}
    if Path(a.prompts).exists():
        for l in open(a.prompts):
            if l.strip():
                r = json.loads(l)
                tf[r["prompt_id"]] = r.get("target_file")
    for g in gens:
        g.setdefault("target_file", tf.get(g["prompt_id"]))

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    detail = out / "eval_samples.jsonl"
    done = {}
    if detail.exists():
        for l in detail.read_text().splitlines():
            r = json.loads(l)
            done[(r["prompt_id"], r["sample"], r.get("model"))] = r

    missing_pairs = sorted({g["pair_id"] for g in gens if g["pair_id"] not in pairs})
    if missing_pairs:
        print(f"WARNING: {len(missing_pairs)} pairs are not in {a.pairs_json}; their samples are skipped:")
        for m in missing_pairs:
            print("   ", m)
    todo = [g for g in gens if g["pair_id"] in pairs and (g["prompt_id"], g["sample"], g.get("model")) not in done]
    print(f"{len(gens)} samples, {len(gens) - len(todo)} already evaluated, evaluating {len(todo)} "
          f"({a.alone} alone + {a.shuffled} shuffled + {a.twice} run-twice each)", flush=True)

    t0 = time.time()
    n = [0]
    # sample index -> distinct seeds per sample, so shuffles differ between samples too
    def job(ix_g):
        ix, g = ix_g
        if STOP.is_set():
            return
        try:
            res, tests = evaluate_sample(g, pairs[g["pair_id"]], a, a.seed + 1000 * ix)
        except Interrupted:
            return
        except Exception as e:
            res, tests = ({k: g.get(k) for k in ("prompt_id", "sample", "pair_id", "target_id", "condition",
                                                 "project", "pattern", "target", "model")}
                          | {"label": "error", "reason": repr(e)[:200]}), []
        res["tests"] = tests
        with OUT_LOCK:
            if STOP.is_set():  # Ctrl+C arrived while this sample was finishing: do not trust it
                return
            with open(detail, "a") as f:
                f.write(json.dumps(res) + "\n")
            n[0] += 1
            eta = (time.time() - t0) / n[0] * (len(todo) - n[0])
            print(f"[{n[0]}/{len(todo)}] {res['label']:13} {g['prompt_id']} s{g['sample']}"
                  f"  tests={res.get('n_tests', '-')} flaky={res.get('n_flaky', '-')} cov={res.get('coverage', '-')}"
                  f"  {res.get('fails_in') or res.get('reason', '') or ''}  (~{eta/60:.0f} min left)", flush=True)

    # different pairs in parallel, same pair serial (they share a checkout)
    order = sorted(enumerate(todo), key=lambda x: (x[1]["pair_id"], x[1]["prompt_id"], x[1]["sample"]))
    by_pair = defaultdict(list)
    for item in order:
        by_pair[item[1]["pair_id"]].append(item)

    def pair_job(items):
        for it in items:
            if STOP.is_set():
                return
            job(it)

    ex = ThreadPoolExecutor(a.workers)
    try:
        list(ex.map(pair_job, by_pair.values()))
        ex.shutdown(wait=True)
    except KeyboardInterrupt:
        STOP.set()
        kill_live()
        print("\nStopping... the sample in progress is dropped (it is evaluated again next time); "
              "everything finished so far is saved. Run the same command to continue.", flush=True)
        try:
            ex.shutdown(wait=True, cancel_futures=True)
        except KeyboardInterrupt:
            os._exit(130)
        sys.exit(130)

    allres = [json.loads(l) for l in detail.read_text().splitlines()]
    keep = {(r["prompt_id"], r["sample"], r.get("model")): r for r in allres}
    samples = list(keep.values())
    tests = [t for s in samples for t in s.get("tests", [])]
    write_csv(out / "eval_samples.csv", samples,
              ["prompt_id", "sample", "condition", "pair_id", "project", "pattern", "target", "model", "label",
               "n_tests", "n_stable", "n_flaky", "n_broken", "n_skipped", "fails_in", "coverage",
               "discarded_shuffled_runs", "reason"])
    write_csv(out / "eval_tests.csv", tests,
              ["prompt_id", "sample", "condition", "pair_id", "test", "label", "fails_in", "alone_pass",
               "shuffled_pass", "second_run_pass"])
    summary = summarize(samples, tests)
    write_csv(out / "summary.csv", summary)
    print("\nSummary per condition:")
    for r in summary:
        print(f"  {r['condition']:3} samples={r['samples']:4} usable={r['usable_samples']:4} "
              f"flaky={r['sample_flaky_rate']:.1%} stable={r['sample_stable_rate']:.1%} "
              f"broken={r['sample_broken_rate']:.1%} | tests={r['tests']} test_flaky={r['test_flaky_rate']:.1%} "
              f"| coverage={r['mean_target_coverage']}")
    print(f"\nFiles in {out}/: eval_samples.csv, eval_tests.csv, summary.csv")


if __name__ == "__main__":
    main()
