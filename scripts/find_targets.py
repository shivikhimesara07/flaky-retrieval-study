#!/usr/bin/env python3
"""
Suggest target functions (the code the model will be asked to test) for every verified pair.

For each pair in pairs_verified.json (written by verify_candidates.py) it:
  1. runs the flaky test under coverage.py in the pair's checkout + venv, to see which
     project functions the test actually executes
  2. reads the flaky test's code to see which functions it calls by name
  3. lists every project function/method (non-test files) that is executed or called, and
     scores it: called directly by the test, executed, has a docstring, big enough to test,
     public
  4. writes all candidates to target_candidates.csv and the top N per pair to targets.csv

Review targets.csv by hand: the score is a starting point, not the final choice.

Usage:
  python scripts/find_targets.py data/pairs_verified.json            # top 2 per pair
  python scripts/find_targets.py data/pairs_verified.json --top 3
"""
import argparse
import ast
import csv
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SKIP_DIRS = {"tests", "test", "testing", "__tests__", "docs", "doc", "examples", "example",
             "build", "dist", ".git", ".tox", "venv", ".venv", "benchmarks", "scripts"}


def is_test_or_skipped(rel):
    parts = Path(rel).parts
    name = Path(rel).name
    return (any(p in SKIP_DIRS or p.startswith(".") for p in parts[:-1])
            or name.startswith("test_") or name.endswith("_test.py") or name in ("conftest.py", "setup.py")
            or "test" in name.lower() and name.lower().startswith("test"))


def functions_in(path):
    """Yield (qualname, node, class_name) for every function/method in a file."""
    try:
        tree = ast.parse(path.read_text(errors="ignore"))
    except SyntaxError:
        return
    def walk(body, prefix, cls):
        for n in body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                q = f"{prefix}{n.name}"
                yield q, n, cls
                yield from walk(n.body, q + ".<locals>.", cls)
            elif isinstance(n, ast.ClassDef):
                yield from walk(n.body, f"{prefix}{n.name}.", n.name)
    yield from walk(tree.body, "", None)


def names_called(src):
    """Function/method/class names the test code calls or references."""
    try:
        tree = ast.parse("if True:\n" + "\n".join("    " + l for l in src.splitlines()))
    except SyntaxError:
        return set()
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Name):
                out.add(f.id)
            elif isinstance(f, ast.Attribute):
                out.add(f.attr)
        elif isinstance(n, ast.Attribute):
            out.add(n.attr)
    return out


def test_source(repo, test_id):
    """Source of the test function (class-aware)."""
    parts = test_id.split("::")
    path = Path(repo) / parts[0]
    name = parts[-1].split("[")[0]
    try:
        src = path.read_text(errors="ignore")
        tree = ast.parse(src)
    except Exception:
        return ""
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name:
            return ast.get_source_segment(src, n) or ""
    return ""


def executed_lines(pair):
    """Run the flaky test once under coverage; return {relative file: set(lines)}."""
    py, repo = pair["python"], pair["repo_dir"]
    subprocess.run(["uv", "pip", "install", "-q", "--python", py, "coverage"], capture_output=True)
    with tempfile.TemporaryDirectory() as tmp:
        data = Path(tmp) / ".coverage"
        js = Path(tmp) / "cov.json"
        env = dict(os.environ, COVERAGE_FILE=str(data))
        env.pop("PYTHONHASHSEED", None)
        subprocess.run([py, "-m", "coverage", "run", f"--source={repo}", "-m", "pytest", "-q",
                        "-p", "no:cacheprovider", "-p", "no:randomly", "-o", "addopts=", pair["flaky_test"]],
                       cwd=repo, env=env, capture_output=True, text=True, timeout=600)
        subprocess.run([py, "-m", "coverage", "json", "-o", str(js)], cwd=repo, env=env,
                       capture_output=True, text=True)
        if not js.exists():
            return {}
        files = json.loads(js.read_text()).get("files", {})
    out = {}
    for f, info in files.items():
        p = Path(f)
        rel = str(p.relative_to(repo)) if p.is_absolute() else f
        out[rel] = set(info.get("executed_lines", []))
    return out


def candidates(pair):
    repo = Path(pair["repo_dir"])
    cov = executed_lines(pair)
    tsrc = test_source(repo, pair["flaky_test"])
    called = names_called(tsrc)
    rows = []
    for path in repo.rglob("*.py"):
        rel = str(path.relative_to(repo))
        if is_test_or_skipped(rel):
            continue
        lines = cov.get(rel, set())
        for qual, node, cls in functions_in(path):
            if "<locals>" in qual:
                continue
            body_start = node.body[0].lineno
            if isinstance(node.body[0], ast.Expr) and isinstance(getattr(node.body[0], "value", None), ast.Constant) \
                    and len(node.body) > 1:
                body_start = node.body[1].lineno
            end = node.end_lineno
            executed = any(body_start <= l <= end for l in lines)
            direct = node.name in called or (node.name == "__init__" and cls in called)
            if not (executed or direct):
                continue
            n_lines = end - node.lineno + 1
            doc = ast.get_docstring(node) or ""
            dunder = node.name.startswith("__") and node.name.endswith("__")
            private = node.name.startswith("_") and not dunder
            score = (3 * direct + 2 * executed + 1 * bool(doc) + 1 * (n_lines >= 5)
                     + 1 * (not private and not dunder) - 2 * (n_lines < 3) - 2 * dunder)
            rows.append({
                "pair_id": pair["id"], "project": pair.get("project", ""), "flaky_test": pair["flaky_test"],
                "target_file": rel, "target": qual, "class": cls or "",
                "called_by_test": direct, "executed_by_test": executed,
                "has_docstring": bool(doc), "lines": n_lines, "private": private or dunder,
                "score": score, "docstring": doc.split("\n")[0][:150],
                "source": ast.get_source_segment(path.read_text(errors="ignore"), node) or "",
            })
    rows.sort(key=lambda r: (-r["score"], -r["lines"]))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pairs_json")
    ap.add_argument("--top", type=int, default=2)
    ap.add_argument("--out", default="data/targets.csv")
    ap.add_argument("--all-out", default="data/target_candidates.csv")
    a = ap.parse_args()
    pairs = json.loads(Path(a.pairs_json).read_text())
    all_rows, top_rows = [], []
    for i, p in enumerate(pairs, 1):
        try:
            rows = candidates(p)
        except Exception as e:
            print(f"[{i}/{len(pairs)}] {p['id']}: ERROR {e}", flush=True)
            continue
        for rank, r in enumerate(rows, 1):
            r["rank"] = rank
        all_rows += rows
        top_rows += rows[:a.top]
        print(f"[{i}/{len(pairs)}] {p['id']}: {len(rows)} candidates; top: "
              + ", ".join(r["target"] for r in rows[:a.top]), flush=True)
    fields = ["pair_id", "project", "flaky_test", "rank", "target_file", "target", "class", "called_by_test",
              "executed_by_test", "has_docstring", "lines", "private", "score", "docstring", "source"]
    for path, rows in ((a.all_out, all_rows), (a.out, top_rows)):
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)
    print(f"\n{len(top_rows)} targets -> {a.out}   all candidates -> {a.all_out}")


if __name__ == "__main__":
    sys.exit(main())
