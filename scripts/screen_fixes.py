#!/usr/bin/env python3
"""
Stage 2 screening of IDoFT candidates (automatic part).

For every candidate row with a GitHub PR link:
  * blobless-clone the repo once, fetch refs/pull/<N>/head
  * PR commits ~= commits on the PR head, not reachable from SHA Detected, by the PR head's
    author (walk back until a different author)  -> heuristic, flagged in the output
  * record which files the fix touched, whether it touched ONLY test files, diff size
  * extract the flaky test function before and after the fix (ast) and flag risky
    patterns visible in the test's own code

Usage: python scripts/screen_fixes.py stage1_all.csv stage2_screened.csv [--workers 8]
"""
import argparse, ast, concurrent.futures as cf, re, subprocess, sys
from pathlib import Path
import pandas as pd

CACHE = Path("repos")
PATTERNS = {
    "sleep": r"\bsleep\(",
    "time/datetime": r"datetime\.(now|utcnow|today)|time\.time\(|date\.today",
    "random": r"\brandom\.|np\.random|uuid4",
    "set/dict order": r"\bset\(|\.keys\(\)|\.values\(\)|\.items\(\)|\{[^}:]*,[^}:]*\}|frozenset|os\.listdir|glob\(",
    "global/shared state": r"\bglobal\b|os\.environ|sys\.modules|setattr\(|\.cache|_instance|registry|singleton",
    "files/tmp": r"/tmp|open\(|os\.remove|shutil|mkdir|tempfile",
    "network": r"requests\.|urlopen|socket|http",
}


def git(repo, *args, timeout=600):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=timeout)
    if r.returncode:
        raise RuntimeError(r.stderr.strip()[-300:])
    return r.stdout


def is_test_path(p):
    name = Path(p).name
    return ("test" in Path(p).parts[0:-1] or any(s in ("tests", "test", "testing") for s in Path(p).parts)
            or name.startswith("test_") or name.endswith("_test.py") or name == "conftest.py")


def func_source(src, test_id):
    """Source of the test function named in the node id (class-aware), or None."""
    parts = test_id.split("::")[1:]
    if not parts:
        return None
    name = re.sub(r"\[.*\]$", "", parts[-1])
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return None
    scopes = [tree]
    for cls in parts[:-1]:
        nxt = [n for s in scopes for n in ast.iter_child_nodes(s) if isinstance(n, ast.ClassDef) and n.name == cls]
        scopes = nxt or scopes
    for s in scopes:
        for n in ast.walk(s):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name:
                return ast.get_source_segment(src, n)
    return None


def prepare_repo(url):
    slug = url.rstrip("/").split("github.com/")[1]
    d = CACHE / slug.replace("/", "__")
    if not d.exists():
        r = subprocess.run(["git", "clone", "-q", "--filter=blob:none", "--no-checkout", url + ".git", str(d)],
                           capture_output=True, text=True, timeout=900)
        if r.returncode:
            raise RuntimeError("clone failed: " + r.stderr.strip()[-200:])
    return d


def screen_repo(url, rows):
    out = []
    try:
        repo = prepare_repo(url)
    except Exception as e:
        return [dict(r, screen_error=str(e)) for r in rows]
    for r in rows:
        res = dict(r)
        try:
            m = re.search(r"/pull/(\d+)", str(r["pr"]))
            if not m:
                raise RuntimeError("no PR link")
            n = m.group(1)
            git(repo, "fetch", "-q", "origin", f"+refs/pull/{n}/head:refs/remotes/pr/{n}")
            head = git(repo, "rev-parse", f"pr/{n}").strip()
            try:
                git(repo, "cat-file", "-e", r["sha"] + "^{commit}")
                cand = git(repo, "rev-list", head, "--not", r["sha"]).split()
            except Exception:
                cand = git(repo, "rev-list", "--max-count=20", head).split()
            author = git(repo, "log", "-1", "--format=%ae", head).strip()
            commits = []
            for c in cand[:20]:
                if git(repo, "log", "-1", "--format=%ae", c).strip() != author:
                    break
                commits.append(c)
            base = commits[-1] + "^"
            files = [f for f in git(repo, "diff", "--name-only", base, head).split("\n") if f]
            stat = git(repo, "diff", "--shortstat", base, head).strip()
            test_file = r["test"].split("::")[0]
            res.update(
                pr_commits=len(commits),
                files_changed=";".join(files),
                n_files=len(files),
                only_tests=all(is_test_path(f) for f in files) if files else False,
                touches_test_file=test_file in files,
                diffstat=stat,
                fix_base=git(repo, "rev-parse", base).strip(),
                fix_head=head,
            )
            try:
                before = func_source(git(repo, "show", f"{base}:{test_file}"), r["test"])
                after = func_source(git(repo, "show", f"{head}:{test_file}"), r["test"])
            except Exception:
                before = after = None
            res["test_src_before"] = before
            res["test_src_after"] = after
            res["test_func_changed"] = (before is not None and after is not None and before != after)
            if before:
                res["visible_patterns"] = ";".join(k for k, p in PATTERNS.items() if re.search(p, before))
        except Exception as e:
            res["screen_error"] = str(e)[:300]
        out.append(res)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out"); ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    CACHE.mkdir(exist_ok=True)
    df = pd.read_csv(a.inp)
    df = df[df.pr.astype(str).str.contains("/pull/")]
    groups = {u: g.to_dict("records") for u, g in df.groupby("url")}
    results = []
    with cf.ThreadPoolExecutor(a.workers) as ex:
        futs = {ex.submit(screen_repo, u, rows): u for u, rows in groups.items()}
        for i, f in enumerate(cf.as_completed(futs), 1):
            results += f.result()
            print(f"{i}/{len(groups)} {futs[f]}", file=sys.stderr, flush=True)
    pd.DataFrame(results).to_csv(a.out, index=False)


if __name__ == "__main__":
    main()
