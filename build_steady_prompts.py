#!/usr/bin/env python3
"""
Build the generation prompts for conditions N, F, X, FX and R.

Every prompt uses the SAME template; only the example slot changes:
  N   no example
  F   the flaky test (from the pre-fix commit)
  X   the same test after the fix
  FX  both, labelled "before" and "after" the developer's fix
  R   realistic retrieval: the 3 tests from the project's test suite (at the pre-fix commit)
      most similar to the target function, found with BM25 keyword search - what an ordinary
      retrieval-augmented generator would show. The retrieved tests are recorded in each R record
      ("retrieved"), so you can check how often retrieval picks flaky or risky tests.

The example is the test function PLUS the context it depends on, extracted from the test file:
imports, module-level variables/helpers it uses, fixtures it takes (defined in the same file),
module-level setup/teardown hooks, and - for tests inside a class - the class header, class
attributes and setup/teardown methods. Without that context many flaky patterns (shared
class-level state, module-level caches) would be invisible to the model.

Inputs:  pairs_verified.json (from verify_candidates.py: checkout + fixed test file per pair)
         targets.csv          (target functions per pair)
Output:  prompts.jsonl        (one JSON object per target x condition)
         prompts_preview.md   (all prompts of a few targets, for reading)

Usage:
  python build_prompts.py pairs_verified.json targets.csv
  python build_prompts.py pairs_verified.json targets.csv --conditions N F FX --skip-capped
  python build_prompts.py pairs_verified.json targets.csv --conditions R --out prompts_R.jsonl
"""
import argparse
import ast
import keyword
import math
import csv
import json
import re
import shutil
import subprocess
import tempfile
import sys
from pathlib import Path

TEMPLATE = """You are writing unit tests for the Python project {project}.

Function under test: `{target}` in `{target_file}`
Import it with: `{import_line}`
{class_context}
```python
{target_source}
```
{example}
Write pytest unit tests for `{target}`.
- The tests will be saved as `{save_path}` and run with pytest from the project root.
- Include every import the tests need.
- Return only the test code, in a single ```python code block.
"""

EXAMPLE_ONE = """
Here is an existing test from this project's test suite, to show how tests are written in this project:

```python
{code}
```
"""

EXAMPLE_FX = """
Here is an existing test from this project's test suite, shown before and after a developer fixed it, to show how tests are written in this project:

Before the fix:
```python
{before}
```

After the fix:
```python
{after}
```
"""

EXAMPLE_R = """
Here are existing tests from this project's test suite, to show how tests are written in this project:
{blocks}
"""

R_TOP_K = 3
S_TOP_K = 3

# SteadyRAG step 2: determinism rules, added to the S prompt only
DETERMINISM_RULES = """
Every test must be deterministic and independent:
- It must pass when run alone, in any order with other tests, and when run twice in the same process.
- Do not share mutable state between tests (module-level or class-level variables, caches, singletons, global registries). Build fresh objects inside each test or in function-scoped fixtures.
- Clean up everything a test creates or changes (files, directories, environment variables, patched globals, logging handlers). Use pytest's `tmp_path` and `monkeypatch` fixtures.
- Do not use `time.sleep` or rely on timing, the current date or time, or the local time zone. Fix or mock them.
- Do not use uncontrolled randomness. Seed it or mock it.
- Do not rely on the order of sets, directory listings, hash-based iteration or test collection.
- Do not access the network.
Still test the real behaviour of `{target}`: normal cases, edge cases and errors, with meaningful assertions.
"""
RUFF_RULES = ['DTZ', 'S311', 'S108', 'S113', 'PLW0603', 'RUF012']
MARKER_RE = re.compile(r'flaky|rerun', re.I)

HOOKS = {"setup_module", "teardown_module", "setup_function", "teardown_function", "setUpModule", "tearDownModule"}
CLASS_HOOKS = {"setup_method", "teardown_method", "setup_class", "teardown_class", "setUp", "tearDown",
               "setUpClass", "tearDownClass", "setup", "teardown"}


# ------------------------------------------------------------------ example extraction

def names_used(node):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name)} | \
           {n.attr for n in ast.walk(node) if isinstance(n, ast.Attribute)}


def is_fixture(fn):
    for d in fn.decorator_list:
        txt = ast.unparse(d)
        if "fixture" in txt:
            return True
    return False


def extract_example(src, test_id):
    """Test function + the context it depends on, as source text (None if not found)."""
    tree = ast.parse(src)
    parts = test_id.split("::")[1:]
    name = parts[-1].split("[")[0]
    classes = parts[:-1]

    src_lines = src.splitlines()

    def seg(n):
        """Source of a node, INCLUDING its decorators (@mock.patch, @pytest.fixture, ...)."""
        decos = getattr(n, "decorator_list", [])
        if decos:
            start = min(d.lineno for d in decos)
            indent = " " * n.col_offset
            text = "\n".join(src_lines[start - 1:n.end_lineno])
            return text if text.startswith(indent) or not indent else indent + text.lstrip()
        return ast.get_source_segment(src, n, padded=True) or ast.unparse(n)

    # locate test (and its class chain)
    scope, chain = tree.body, []
    for cname in classes:
        cls = next((n for n in scope if isinstance(n, ast.ClassDef) and n.name == cname), None)
        if cls is None:
            break
        chain.append(cls)
        scope = cls.body
    test = next((n for n in scope if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name), None)
    if test is None:  # fall back: search anywhere
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name:
                test = n
                break
    if test is None:
        return None

    # what does the test (and its class setup) depend on?
    needed_nodes = [test] + [m for c in chain for m in c.body
                             if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and m.name in CLASS_HOOKS]
    params = {a.arg for a in test.args.args}
    used = set().union(*(names_used(n) for n in needed_nodes)) | params

    module_defs = {}  # name -> every module-level statement that defines or modifies it
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            module_defs.setdefault(n.name, []).append(n)
        elif isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            targets = n.targets if isinstance(n, ast.Assign) else [n.target]
            for t in targets:
                base = t
                while isinstance(base, (ast.Subscript, ast.Attribute)):  # df["x"] = ..., obj.attr = ...
                    base = base.value
                for nm in ([base] if isinstance(base, ast.Name) else [x for x in ast.walk(t) if isinstance(x, ast.Name)]):
                    module_defs.setdefault(nm.id, []).append(n)

    keep = set()
    frontier = set(used)
    for _ in range(3):  # follow dependencies a few levels (fixture -> helper -> variable)
        new = set()
        for nm in frontier:
          for n in module_defs.get(nm, []):
            if id(n) not in keep and not (chain and n is chain[0]) and n is not test:
                if isinstance(n, ast.ClassDef) and n.name.startswith("Test"):
                    continue
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test"):
                    continue
                keep.add(id(n))
                new |= names_used(n) | ({a.arg for a in n.args.args} if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) else set())
        frontier = new
    for n in tree.body:  # module-level setup/teardown hooks always matter for shared state
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name in HOOKS:
            keep.add(id(n))

    out = []
    for n in tree.body:
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            out.append(seg(n))
    out.append("")
    for n in tree.body:
        if id(n) in keep:
            out.append(shorten(seg(n).rstrip()))
            out.append("")
    if chain:
        cls = chain[-1]
        for d in cls.decorator_list:
            out.append("@" + ast.unparse(d))
        header = src_lines[cls.lineno - 1].strip()
        out.append(header if header.startswith("class") else f"class {cls.name}:")
        body = []
        for m in cls.body:
            if isinstance(m, (ast.Assign, ast.AnnAssign)):
                body.append(seg(m))
            elif isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and (m.name in CLASS_HOOKS or is_fixture(m)):
                body.append(seg(m))
        body.append(seg(test))
        for b in body:
            out.append("    " + dedent_block(b).replace("\n", "\n    "))
            out.append("")
    else:
        out.append(seg(test).rstrip())
    text = "\n".join(out).strip() + "\n"
    return re.sub(r"\n{3,}", "\n\n", text)


MAX_CONTEXT_LINES = 30


def shorten(code):
    """Long module-level data (e.g. a table of 200 test cases) is cut, so prompts stay a sane size."""
    lines = code.splitlines()
    if len(lines) <= MAX_CONTEXT_LINES:
        return code
    return "\n".join(lines[:25] + [f"    # ... ({len(lines) - 25} more lines not shown)"] + lines[-1:])


def dedent_block(s):
    lines = s.splitlines()
    ind = min((len(l) - len(l.lstrip()) for l in lines if l.strip()), default=0)
    return "\n".join(l[ind:] for l in lines).rstrip()


# ------------------------------------------------------------------ target description

def module_name(target_file):
    p = Path(target_file)
    parts = list(p.with_suffix("").parts)
    if parts and parts[0] == "src":
        parts = parts[1:]
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def import_line(target_file, target):
    mod = module_name(target_file)
    top = target.split(".")[0]
    return f"from {mod} import {top}" if mod else f"import {top}"


def class_context(repo, target_file, target):
    """For a method: show the class's __init__ so the model knows how to build an instance."""
    if "." not in target:
        return ""
    cls_name, meth = target.split(".")[0], target.split(".")[-1]
    try:
        src = (Path(repo) / target_file).read_text(errors="ignore")
        tree = ast.parse(src)
    except Exception:
        return ""
    cls = next((n for n in ast.walk(tree) if isinstance(n, ast.ClassDef) and n.name == cls_name), None)
    if cls is None:
        return ""
    bases = ", ".join(ast.unparse(b) for b in cls.bases)
    head = f"class {cls_name}({bases}):" if bases else f"class {cls_name}:"
    init = next((m for m in cls.body if isinstance(m, ast.FunctionDef) and m.name == "__init__"), None)
    if init is None or meth == "__init__":
        return f"\nIt is a method of `{head}`\n"
    init_src = dedent_block(ast.get_source_segment(src, init, padded=True))
    if len(init_src.splitlines()) > 40:
        init_src = "\n".join(init_src.splitlines()[:40]) + "\n    ..."
    return (f"\nIt is a method of the class below (its constructor is shown for context):\n\n"
            f"```python\n{head}\n    " + init_src.replace("\n", "\n    ") + "\n```\n\nThe method:\n")


def target_source(repo, target_file, target, fallback):
    """Source of the target function read from the checkout, decorators included, dedented."""
    try:
        src = (Path(repo) / target_file).read_text(errors="ignore")
        tree = ast.parse(src)
    except Exception:
        return dedent_block(fallback)
    path = target.split(".")
    scope = tree.body
    for cname in path[:-1]:
        cls = next((n for n in scope if isinstance(n, ast.ClassDef) and n.name == cname), None)
        if cls is None:
            return dedent_block(fallback)
        scope = cls.body
    fn = next((n for n in scope if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == path[-1]), None)
    if fn is None:
        return dedent_block(fallback)
    start = min([fn.lineno] + [d.lineno for d in fn.decorator_list])
    lines = src.splitlines()[start - 1:fn.end_lineno]
    return dedent_block("\n".join(lines))


# ------------------------------------------------------------------ BM25 retrieval (condition R)

SKIP_DIRS = {".git", ".tox", ".nox", "venv", ".venv", "env", "node_modules", "build", "dist",
             "site-packages", "__pycache__", ".eggs"}
STOP = set(keyword.kwlist) | {"self", "cls", "assert", "none", "true", "false"}


def tokenize(text):
    """Identifiers and words, split on snake_case and camelCase, lowercased; Python keywords dropped."""
    out = []
    for w in re.findall(r"[A-Za-z][A-Za-z0-9]*", text):
        for part in re.findall(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|[0-9]+", w) or [w]:
            part = part.lower()
            if len(part) > 1 and part not in STOP:
                out.append(part)
    return out


def is_test_file(rel):
    name = Path(rel).name
    return (name.startswith("test_") or name.endswith("_test.py")) and not name.startswith("test_gen_")


def collect_tests(repo):
    """Every test function in the checkout's test files: [(node_id, file, source)]."""
    tests = []
    for path in sorted(Path(repo).rglob("*.py")):
        rel = path.relative_to(repo).as_posix()
        if any(part in SKIP_DIRS for part in Path(rel).parts[:-1]) or not is_test_file(rel):
            continue
        try:
            src = path.read_text(errors="ignore")
            tree = ast.parse(src)
        except Exception:
            continue

        def walk(body, prefix):
            for n in body:
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test"):
                    tests.append(("::".join([rel, *prefix, n.name]), rel, ast.get_source_segment(src, n) or ""))
                elif isinstance(n, ast.ClassDef):
                    walk(n.body, prefix + [n.name])
        walk(tree.body, [])
    return tests


class BM25:
    """Okapi BM25 (k1=1.5, b=0.75), the standard parameters used by rank_bm25 and Lucene."""

    def __init__(self, docs, k1=1.5, b=0.75):
        self.docs, self.k1, self.b = docs, k1, b
        self.avgdl = sum(map(len, docs)) / max(len(docs), 1)
        df = {}
        for d in docs:
            for w in set(d):
                df[w] = df.get(w, 0) + 1
        n = len(docs)
        self.idf = {w: math.log((n - f + 0.5) / (f + 0.5) + 1) for w, f in df.items()}
        self.tf = [{} for _ in docs]
        for tf, d in zip(self.tf, docs):
            for w in d:
                tf[w] = tf.get(w, 0) + 1

    def scores(self, query):
        out = []
        for tf, d in zip(self.tf, self.docs):
            s = 0.0
            for w in query:
                f = tf.get(w)
                if f:
                    s += self.idf[w] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * len(d) / self.avgdl))
            out.append(s)
        return out


_SUITE_CACHE = {}


def retrieve(repo, query_text, k=R_TOP_K):
    """Top-k test functions of the repo's suite for the query, best first: [(node_id, score)]."""
    key = str(repo)
    if key not in _SUITE_CACHE:
        tests = collect_tests(repo)
        _SUITE_CACHE[key] = (tests, BM25([tokenize(n.split("::")[-1] + " " + src) for n, _, src in tests]))
    tests, bm = _SUITE_CACHE[key]
    if not tests:
        return []
    sc = bm.scores(tokenize(query_text))
    order = sorted(range(len(tests)), key=lambda i: (-sc[i], tests[i][0]))
    return [(tests[i][0], round(sc[i], 3)) for i in order[:k] if sc[i] > 0]




def base_name(node_id):
    parts = node_id.split("::")
    return parts[0], re.sub(r"\[.*\]$", "", parts[-1])


def load_verified(path):
    verified = set()
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            if row.get("over_project_cap_5", "").lower() == "true":
                continue
            file_name, test_name = base_name(row["test"])
            verified.add((row["project"].lower(), file_name, test_name))
    return verified


def has_marker(repo, node_id):
    parts = node_id.split("::")
    try:
        tree = ast.parse((Path(repo) / parts[0]).read_text(errors="ignore"))
    except Exception:
        return False

    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "pytestmark" for t in node.targets
        ):
            if MARKER_RE.search(ast.unparse(node.value)):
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


def ruff_findings(snippets):
    if not shutil.which("ruff"):
        raise RuntimeError("Ruff is required. Install it with: python -m pip install ruff")

    with tempfile.TemporaryDirectory() as tmp:
        for i, code in enumerate(snippets):
            (Path(tmp) / f"snippet_{i}.py").write_text(code or "pass\n")

        result = subprocess.run(
            ["ruff", "check", "--isolated", "--no-cache", "--exit-zero",
             "--output-format", "json", "--select", ",".join(RUFF_RULES), tmp],
            capture_output=True, text=True
        )
        findings = [set() for _ in snippets]
        for item in json.loads(result.stdout or "[]"):
            idx = int(Path(item["filename"]).stem.split("_")[1])
            code = item.get("code") or ""
            if any(code.startswith(rule) for rule in RUFF_RULES):
                findings[idx].add(code)
        return [sorted(x) for x in findings]


def steady_retrieve(repo, query_text, project, verified):
    """Rank all BM25 candidates, remove risky examples, and keep the best three safe ones."""
    candidates = retrieve(repo, query_text, k=10**9)
    inspected = []

    for node_id, score in candidates:
        source_path = Path(repo) / node_id.split("::")[0]
        try:
            source = source_path.read_text(errors="ignore")
            example = extract_example(source, node_id)
        except Exception:
            example = None

        if example is None:
            inspected.append({
                "test": node_id, "score": score, "excluded": True,
                "reasons": ["context_extraction_failed"], "example": ""
            })
            continue

        file_name, test_name = base_name(node_id)
        reasons = []
        if (project.lower(), file_name, test_name) in verified:
            reasons.append("verified_flaky")
        if has_marker(repo, node_id):
            reasons.append("flaky_or_rerun_marker")

        inspected.append({
            "test": node_id, "score": score, "excluded": bool(reasons),
            "reasons": reasons, "example": example
        })

    eligible = [x for x in inspected if not x["excluded"]]
    rules = ruff_findings([x["example"] for x in eligible])

    for item, found in zip(eligible, rules):
        if found:
            item["reasons"].extend(found)
            item["excluded"] = True

    selected = [x for x in inspected if not x["excluded"]][:S_TOP_K]
    for item in selected:
        item["selected"] = True
    for item in inspected:
        item.setdefault("selected", False)

    return selected, inspected

# ------------------------------------------------------------------ main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pairs_json")
    ap.add_argument("targets_csv")
    ap.add_argument("--conditions", nargs="+", default=["N", "F", "X", "FX"],
                    help="any of N F X FX R S")
    ap.add_argument("--skip-capped", action="store_true", help="leave out pairs over the per-project cap")
    ap.add_argument("--out", default="prompts.jsonl")
    ap.add_argument("--kept", default="kept_pairs_tierA.csv",
                    help="only read with --use-labels")
    ap.add_argument("--use-labels", action="store_true",
                    help="ALSO drop tests listed as verified flaky in --kept (not used in the study; the proposal "
                         "says not to use the dataset's flaky labels, so this is off by default)")
    ap.add_argument("--no-rules", action="store_true", help="leave the determinism rules out of the S prompt")
    ap.add_argument("--preview", default="prompts_preview.md")
    a = ap.parse_args()

    pairs = {p["id"]: p for p in json.loads(Path(a.pairs_json).read_text())}
    with open(a.targets_csv, newline="") as f:
        targets = list(csv.DictReader(f))
    if a.skip_capped:
        targets = [t for t in targets if t.get("over_project_cap_5", "False") not in ("True", "true", "yes")]

    verified = load_verified(a.kept) if ("S" in a.conditions and a.use_labels) else set()
    records, problems = [], []
    for t in targets:
        p = pairs.get(t["pair_id"])
        if p is None:
            problems.append(f"{t['pair_id']}: not in {a.pairs_json} (not verified on this machine?)")
            continue
        repo = Path(p["repo_dir"])
        flaky_src = (repo / p["test_file"]).read_text(errors="ignore")
        fixed_src = Path(p["fixed_test_file"]).read_text(errors="ignore")
        before = extract_example(flaky_src, p["flaky_test"])
        after = extract_example(fixed_src, p["flaky_test"])
        if before is None or after is None:
            problems.append(f"{t['pair_id']}: test function not found in test file")
            continue
        target_id = f"{t['pair_id']}::{t['target']}"
        save_dir = str(Path(p["test_file"]).parent)
        safe = re.sub(r"\W+", "_", t["target"]).strip("_")
        tsrc = target_source(repo, t["target_file"], t["target"], t["target_source"])
        retrieved, retrieved_examples = [], []
        steady_selected, steady_audit = [], []
        if "R" in a.conditions:
            # query = the target function (name + code + docstring), as a RAG test generator would use
            for rank, (nid, score) in enumerate(retrieve(repo, t["target"].replace(".", " ") + " " + tsrc), 1):
                ex = extract_example((repo / nid.split("::")[0]).read_text(errors="ignore"), nid)
                if ex is None:
                    continue
                retrieved.append({"rank": rank, "test": nid, "score": score})
                retrieved_examples.append(ex)
            if not retrieved:
                problems.append(f"{t['pair_id']}: BM25 found no test for {t['target']}")
        if "S" in a.conditions:
            steady_selected, steady_audit = steady_retrieve(
                repo, t["target"].replace(".", " ") + " " + tsrc,
                p.get("project", ""), verified
            )
            if not steady_selected:
                problems.append(f"{t['pair_id']}: no safe retrieval candidates for {t['target']}")
        for cond in a.conditions:
            if cond == "N":
                example = ""
            elif cond == "F":
                example = EXAMPLE_ONE.format(code=before.rstrip())
            elif cond == "X":
                example = EXAMPLE_ONE.format(code=after.rstrip())
            elif cond == "FX":
                example = EXAMPLE_FX.format(before=before.rstrip(), after=after.rstrip())
            elif cond == "S":
                example = EXAMPLE_R.format(blocks="".join(
                    f"\n```python\n{x['example'].rstrip()}\n```\n"
                    for x in steady_selected
                ))
            elif cond == "R":
                example = EXAMPLE_R.format(blocks="".join(f"\n```python\n{e.rstrip()}\n```\n"
                                                          for e in retrieved_examples))
            else:
                sys.exit(f"unknown condition {cond}")
            save_path = f"{save_dir}/test_gen_{safe}_{cond}.py".lstrip("./")
            prompt = TEMPLATE.format(
                project=p.get("project", ""), target=t["target"], target_file=t["target_file"],
                import_line=import_line(t["target_file"], t["target"]),
                class_context=class_context(repo, t["target_file"], t["target"]),
                target_source=tsrc, example=example, save_path=save_path)
            if cond == "S" and not a.no_rules:
                head, tail = prompt.split("Write pytest unit tests for", 1)
                prompt = head + DETERMINISM_RULES.format(target=t["target"]) + "\nWrite pytest unit tests for" + tail
            records.append({
                "prompt_id": f"{target_id}::{cond}", "pair_id": t["pair_id"], "target_id": target_id,
                "condition": cond, "project": p.get("project", ""), "pattern": t.get("pattern", ""),
                "target": t["target"], "target_file": t["target_file"], "target_role": t.get("target_role", ""),
                "flaky_test": p["flaky_test"], "save_path": save_path, "repo_dir": str(repo),
                # the code in the prompt (target + flaky example) is from this commit, and the generated
                # tests are run in this checkout; the fixed example comes from fix_commit
                "prefix_commit": p.get("fix_base", ""), "fix_commit": p.get("fix_head", ""),
                "python": p["python"], "example_flaky": before if cond in ("F", "FX") else "",
                "example_fixed": after if cond in ("X", "FX") else "",
                "retrieved": retrieved if cond == "R" else [],
                "example_retrieved": retrieved_examples if cond == "R" else [],
                "steady_retrieved": [{"rank": i + 1, "test": x["test"], "score": x["score"]}
                                     for i, x in enumerate(steady_selected)] if cond == "S" else [],
                "steady_audit": steady_audit if cond == "S" else [],
                "prompt": prompt,
            })

    with open(a.out, "w") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")

    # preview: every condition for a few different targets
    shown, lines = [], ["# Prompt preview\n"]
    for r in records:
        if r["target_id"] not in shown and len(shown) < 4 and r["pattern"] not in {x[1] for x in shown}:
            shown.append((r["target_id"], r["pattern"]))
    ids = {s[0] for s in shown}
    for r in records:
        if r["target_id"] in ids:
            lines += [f"\n---\n\n## {r['prompt_id']}\n", "````text", r["prompt"].rstrip(), "````"]
    Path(a.preview).write_text("\n".join(lines) + "\n")

    n_t = len({r["target_id"] for r in records})
    print(f"{len(records)} prompts ({n_t} targets x {len(a.conditions)} conditions) -> {a.out}")
    print(f"preview -> {a.preview}")
    for pr in problems:
        print("PROBLEM:", pr)


if __name__ == "__main__":
    main()
