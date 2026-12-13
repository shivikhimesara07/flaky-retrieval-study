#!/usr/bin/env python3
"""
End-to-end check of IDoFT candidates: for every row of idoft_shortlist.csv (default: tier A)

  1. clone the project (once per project, blobless) and check out the PRE-FIX commit
     (fix_base = parent of the fix PR's first commit) into its own folder
  2. save the FIXED version of the test file (from the fix PR's head commit)
  3. create a virtualenv with uv, trying Python versions that fit the commit's date,
     install pytest + the project (requirements files, setup.py / pyproject) until the
     flaky test can actually be collected and run
  4. run the checks from validate_pairs.py for its category (NIO, NOD, OD, OD-Vic, OD-Brit)
  5. write one row per candidate to verify_results.csv, plus a ready-to-use pairs.json
     entry for every KEEP

Re-running skips candidates already in the results file (use --redo to force).

Requirements on your machine: git, uv (https://docs.astral.sh/uv/), Linux or macOS.
uv downloads Python 3.8+ by itself; projects that need 3.6/3.7 usually end as install_failed.

Usage:
  python scripts/verify_candidates.py data/idoft_shortlist.csv                     # tier A
  python scripts/verify_candidates.py data/idoft_shortlist.csv --tiers A B --workers 4
  python scripts/verify_candidates.py data/idoft_shortlist.csv --only-project PyGraph --redo
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import traceback
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate_pairs as vp  # noqa: E402

KIND = {"NIO": "NIO", "NOD": "NOD", "ID": "NOD", "OD": "OD", "OD-Vic": "OD-Vic", "OD-Brit": "OD-Brit"}
REQ_FILES = ["requirements.txt", "requirements-dev.txt", "requirements_dev.txt", "dev-requirements.txt",
             "requirements-test.txt", "requirements_test.txt", "test-requirements.txt",
             "test_requirements.txt", "requirements-tests.txt", "tests/requirements.txt"]
FIELDS = ["id", "project", "test", "category", "tier", "stage", "decision", "python",
          "flaky_alone", "flaky_after_other", "fixed_alone", "fixed_after_other",
          "notes", "workdir", "log"]

# import name -> PyPI name, for auto-installing modules a test needs but nobody declared
PYPI_NAME = {"yaml": "pyyaml", "cv2": "opencv-python-headless", "PIL": "pillow", "sklearn": "scikit-learn",
             "bs4": "beautifulsoup4", "dateutil": "python-dateutil", "Crypto": "pycryptodome",
             "jwt": "PyJWT", "attr": "attrs", "dotenv": "python-dotenv", "magic": "python-magic",
             "serial": "pyserial", "git": "GitPython", "OpenSSL": "pyOpenSSL", "skimage": "scikit-image",
             "google.protobuf": "protobuf", "docx": "python-docx", "Levenshtein": "python-Levenshtein",
             "jose": "python-jose", "multipart": "python-multipart", "slugify": "python-slugify"}

MAX_INSTALL_MIN = 25  # stop trying new environments for a candidate after this

LOCK = threading.Lock()
PROJECT_LOCKS = {}


def sh(cmd, cwd=None, timeout=900, env=None, log=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)
    if log is not None:
        log.write(f"$ {' '.join(map(str, cmd))}\n{r.stdout[-4000:]}{r.stderr[-4000:]}\n[exit {r.returncode}]\n\n")
        log.flush()
    return r


def slug(url):
    return url.rstrip("/").split("github.com/")[1].replace("/", "__")


def project_lock(name):
    with LOCK:
        return PROJECT_LOCKS.setdefault(name, threading.Lock())


# ------------------------------------------------------------------ git

def get_clone(url, root, log):
    d = root / "clones" / slug(url)
    with project_lock(slug(url)):
        if not d.exists():
            r = sh(["git", "clone", "-q", "--filter=blob:none", "--no-checkout", url + ".git", str(d)], log=log)
            if r.returncode:
                shutil.rmtree(d, ignore_errors=True)
                raise RuntimeError("clone failed (repo deleted or private?)")
    return d


def checkout(clone, row, wd, log):
    """Pre-fix checkout in wd/repo + fixed test file in wd/fixed_test.py."""
    with project_lock(clone.name):
        pr = re.search(r"/pull/(\d+)", row["pr"]).group(1)
        sh(["git", "-C", str(clone), "fetch", "-q", "origin", f"+refs/pull/{pr}/head:refs/remotes/pr/{pr}"], log=log)
        for c in (row["fix_base"], row["fix_head"]):
            if sh(["git", "-C", str(clone), "cat-file", "-e", c + "^{commit}"]).returncode:
                raise RuntimeError(f"commit {c[:10]} not available")
        repo = wd / "repo"
        if repo.exists():
            sh(["git", "-C", str(clone), "worktree", "remove", "--force", str(repo)], log=log)
            shutil.rmtree(repo, ignore_errors=True)
        sh(["git", "-C", str(clone), "worktree", "prune"])
        r = sh(["git", "-C", str(clone), "worktree", "add", "-f", "--detach", str(repo), row["fix_base"]], log=log)
        if r.returncode:
            raise RuntimeError("checkout failed: " + r.stderr.strip()[-200:])
        test_file = row["test"].split("::")[0]
        fixed = sh(["git", "-C", str(clone), "show", f"{row['fix_head']}:{test_file}"])
        if fixed.returncode:
            raise RuntimeError("fixed test file not found at fix commit")
        (wd / "fixed_test.py").write_text(fixed.stdout)
        date = sh(["git", "-C", str(clone), "log", "-1", "--format=%cs", row["fix_base"]]).stdout.strip()
    sh(["git", "-C", str(repo), "submodule", "update", "--init", "--depth", "1"], log=log, timeout=600)
    return repo, test_file, date


def resolve_test_id(repo, test, log):
    """IDoFT sometimes leaves out the class (file::test instead of file::Class::test).
    Look the test up in its file and return a node ID pytest will find."""
    import ast
    parts = test.split("::")
    path = repo / parts[0]
    name = parts[-1].split("[")[0]
    try:
        tree = ast.parse(path.read_text(errors="ignore"))
    except Exception:
        return test
    funcs = (ast.FunctionDef, ast.AsyncFunctionDef)
    if len(parts) == 2 and any(isinstance(n, funcs) and n.name == name for n in tree.body):
        return test  # module-level test, ID is fine
    def find(body, path_so_far):
        for n in body:
            if isinstance(n, ast.ClassDef):
                for m in n.body:
                    if isinstance(m, funcs) and m.name == name:
                        return path_so_far + [n.name]
                hit = find(n.body, path_so_far + [n.name])
                if hit:
                    return hit
        return None
    classes = find(tree.body, [])
    if classes and parts[1:-1] != classes:
        fixed = "::".join([parts[0], *classes, parts[-1]])
        log.write(f"test ID corrected: {test} -> {fixed}\n")
        return fixed
    return test


# ------------------------------------------------------------------ environment

def python_order(date):
    """Python versions to try, the one that was current at the commit's date first."""
    try:
        year = dt.date.fromisoformat(date).year
    except ValueError:
        year = 2020
    if year <= 2020:
        return ["3.8", "3.9", "3.10"]
    if year == 2021:
        return ["3.9", "3.8", "3.10"]
    if year == 2022:
        return ["3.10", "3.9", "3.11"]
    return ["3.11", "3.12", "3.10"]


# Python release dates; packages only ship wheels for a version a few months after its release
PY_RELEASE = {"3.8": "2019-10-14", "3.9": "2020-10-05", "3.10": "2021-10-04",
              "3.11": "2022-10-24", "3.12": "2023-10-02"}


def dated_cutoff(commit_date, pyver):
    """Dependency cutoff: the commit date, but at least ~4 months after this Python's release."""
    try:
        d = dt.date.fromisoformat(commit_date)
    except ValueError:
        return None
    earliest = dt.date.fromisoformat(PY_RELEASE.get(pyver, "2019-10-14")) + dt.timedelta(days=120)
    return max(d, earliest).isoformat()


def build_env(repo, venv, pyver, log, cutoff=None):
    """Create venv and install the project. Returns path to its python.
    cutoff='YYYY-MM-DD': resolve the project's dependencies as they were on that date
    (uv --exclude-newer), so old code doesn't get today's incompatible package versions."""
    if venv.exists():
        shutil.rmtree(venv)
    if sh(["uv", "venv", "-q", "--seed", "--python", pyver, str(venv)], log=log).returncode:
        raise RuntimeError(f"could not create Python {pyver} venv")
    py = str(venv / "bin" / "python")
    base_pip = ["uv", "pip", "install", "-q", "--python", py]
    pip = base_pip + (["--exclude-newer", f"{cutoff}T23:59:59Z"] if cutoff else [])
    env = dict(os.environ)
    log.write(f"===== Python {pyver}, dependencies as of {cutoff or 'today'} =====\n")
    # pytest from the same period as the project's plugins if possible (new pytest breaks old
    # plugins such as old pytest-benchmark); the validator needs pytest >= 6 either way
    if sh(pip + ["pytest>=6"], log=log, env=env).returncode:
        sh(base_pip + ["pytest>=6"], log=log, env=env)
    sh(base_pip + ["setuptools<70", "wheel"], log=log, env=env)
    sh(pip + ["mock"], log=log, env=env)
    # Pipfile (some old setup.py files even import pipenv to read it)
    if (repo / "Pipfile").exists():
        try:
            import tomllib
            pf = tomllib.loads((repo / "Pipfile").read_text())
            names = list(pf.get("packages", {})) + list(pf.get("dev-packages", {}))
            for n in names:
                sh(pip + [n], log=log, env=env)
            sh(pip + ["pipenv"], log=log, env=env)
        except Exception as e:
            log.write(f"Pipfile not parsed: {e}\n")
    for f in REQ_FILES:
        if (repo / f).exists():
            # install line by line so one dead pin doesn't block everything
            r = sh(pip + ["-r", str(repo / f)], cwd=repo, log=log, env=env)
            if r.returncode:
                for line in (repo / f).read_text(errors="ignore").splitlines():
                    line = line.split("#")[0].strip()
                    if line and not line.startswith(("-", "git+", "http")):
                        sh(pip + [line], cwd=repo, log=log, env=env)
    if any((repo / f).exists() for f in ("setup.py", "pyproject.toml", "setup.cfg")):
        ok = False
        for target in ("-e .[test,tests,testing,dev]", "-e .", "."):
            r = sh(pip + target.split(), cwd=repo, log=log, env=env)
            if r.returncode == 0:
                ok = True
                break
        if not ok:  # try without build isolation (old setup.py using setuptools features)
            sh(pip + ["--no-build-isolation", "-e", "."], cwd=repo, log=log, env=env)
    # make sure a modern-enough pytest wins over old pins (validator needs pytest >= 6)
    if sh(pip + ["pytest>=6"], log=log, env=env).returncode:  # undo old pins from requirements
        sh(base_pip + ["pytest>=6"], log=log, env=env)
    # put the checkout (and src/) on the import path even if installing the project failed
    site = sh([py, "-c", "import sysconfig; print(sysconfig.get_paths()['purelib'])"]).stdout.strip()
    (Path(site) / "_checkout.pth").write_text(f"{repo}\n{repo / 'src'}\n")
    return py


def fix_missing_modules(py, repo, test, log, rounds=6, cutoff=None):
    """Install modules the test fails to import ('No module named X'), a few rounds."""
    out = "missing"
    for _ in range(rounds):
        ok, out = collectable(py, repo, test, log)
        if ok:
            return True, out
        m = re.search(r"No module named '([\w.]+)'", vp.LAST_OUTPUT["stdout"])
        if not m:
            return False, out
        mod = m.group(1)
        top = mod.split(".")[0]
        if (repo / top).exists() or (repo / f"{top}.py").exists() or (repo / "src" / top).exists():
            return False, out + f" (cannot import project module {mod})"
        pkg = PYPI_NAME.get(mod) or PYPI_NAME.get(top) or top
        dated = ["--exclude-newer", f"{cutoff}T23:59:59Z"] if cutoff else []
        r = sh(["uv", "pip", "install", "-q", "--python", py, *dated, pkg], log=log)
        if r.returncode:
            return False, out + f" (needs {mod}; pip install {pkg} failed)"
    return collectable(py, repo, test, log)


def last_error(txt):
    """Last 'E   ...' line (or ERROR line) of pytest output, for the results file."""
    lines = [l.strip() for l in txt.splitlines() if l.startswith("E ") or l.startswith("ERROR")]
    return lines[-1][:120] if lines else ""


def collectable(py, repo, test, log):
    """Run the test once; 'missing'/'error' with a collection problem means the env is bad."""
    out = vp.run_pytest(py, repo, [test])[test]
    log.write(f"--- single run of {test}: {out}\n{vp.LAST_OUTPUT['stdout']}\n\n")
    log.flush()
    txt = vp.LAST_OUTPUT["stdout"]
    import_problem = re.search(r"ModuleNotFoundError|ImportError|errors? during collection|"
                               r"SyntaxError|not found:|no tests ran", txt)
    if out in ("passed", "failed") and not (out == "failed" and import_problem and "Error" in txt[:2000]):
        return True, out
    return False, out


# ------------------------------------------------------------------ one candidate

def verify(row, root, nod_runs, od_runs):
    cid = row["id"]
    wd = root / "work" / cid
    wd.mkdir(parents=True, exist_ok=True)
    res = {"id": cid, "project": row["url"].split("github.com/")[1], "test": row["test"],
           "category": row["cat"], "tier": row["tier"][:1], "workdir": str(wd), "log": str(wd / "log.txt")}
    with open(wd / "log.txt", "w") as log:
        try:
            res["stage"] = "clone"
            clone = get_clone(row["url"], root, log)
            res["stage"] = "checkout"
            repo, test_file, date = checkout(clone, row, wd, log)
            row = dict(row, test=resolve_test_id(repo, row["test"], log))
            res["test"] = row["test"]

            res["stage"] = "install"
            py, tried = None, []
            # each Python version: first with dependencies as of the commit date, then current ones
            attempts = [(v, c) for v in python_order(date) for c in (dated_cutoff(date, v), None)]
            deadline = dt.datetime.now() + dt.timedelta(minutes=MAX_INSTALL_MIN)
            for pyver, cutoff in attempts:
                if dt.datetime.now() > deadline:
                    tried.append(f"gave up after {MAX_INSTALL_MIN} min")
                    break
                label = f"{pyver}{'/dated' if cutoff else '/latest'}"
                venv = wd / f"venv{pyver}"
                try:
                    cand = build_env(repo, venv, pyver, log, cutoff)
                except Exception as e:
                    tried.append(f"{label}: {e}")
                    continue
                ok, out = fix_missing_modules(cand, repo, row["test"], log, cutoff=cutoff)
                if ok:
                    py = cand
                    res["python"] = label
                    break
                tried.append(f"{label}: {out} {last_error(vp.LAST_OUTPUT['stdout'])}")
                shutil.rmtree(venv, ignore_errors=True)
            if not py:
                res.update(decision="DROP", notes="install_failed - " + " | ".join(tried))
                return res

            res["stage"] = "validate"
            kind = KIND.get(row["cat"], "OD")
            pair = {"id": cid, "kind": kind, "python": py, "repo_dir": str(repo),
                    "test_file": test_file, "flaky_test": row["test"],
                    "fixed_test_file": str(wd / "fixed_test.py"),
                    "polluter": "auto", "state_setter": "auto"}
            out = vp.validate(pair, nod_runs, od_runs)
            res.update({k: out.get(k, "") for k in
                        ("decision", "flaky_alone", "flaky_after_other", "fixed_alone", "fixed_after_other", "notes")})
            res["stage"] = "done"
            if out["decision"] == "KEEP":
                pair.update(project=res["project"], category=row["cat"], pr=row["pr"],
                            fix_base=row["fix_base"], fix_head=row["fix_head"], kind=out["kind"])
                (wd / "pair.json").write_text(json.dumps(pair, indent=1))
        except Exception as e:
            res.update(decision="DROP", notes=f"{res.get('stage')}_failed - {e}")
            log.write(traceback.format_exc())
    return res


# ------------------------------------------------------------------ main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("shortlist")
    ap.add_argument("--tiers", nargs="+", default=["A"])
    ap.add_argument("--only-project", help="substring of the project URL")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--workers", type=int, default=3, help="candidates checked in parallel")
    ap.add_argument("--nod-runs", type=int, default=30)
    ap.add_argument("--od-runs", type=int, default=5)
    ap.add_argument("--root", default="verify_work", help="where clones, checkouts and venvs go")
    ap.add_argument("--out", default="data/verify_results.csv")
    ap.add_argument("--redo", action="store_true")
    a = ap.parse_args()

    for tool in ("git", "uv"):
        if not shutil.which(tool):
            sys.exit(f"{tool} not found on PATH")
    root = Path(a.root).resolve()
    root.mkdir(exist_ok=True)

    with open(a.shortlist, newline="") as f:
        rows = list(csv.DictReader(f))
    for i, r in enumerate(rows):
        name = r["url"].rstrip("/").split("/")[-1]
        r["id"] = f"{name}__{r['test'].split('::')[-1]}"[:80].replace("/", "_")
        r["id"] = re.sub(r"[^\w.-]", "_", r["id"]) + f"__{i}"
    rows = [r for r in rows if r["tier"][:1] in a.tiers and r.get("fix_base")]
    if a.only_project:
        rows = [r for r in rows if a.only_project.lower() in r["url"].lower()]
    if a.limit:
        rows = rows[:a.limit]

    # earlier results are always kept; --redo only re-checks the candidates selected now
    done = {}
    if Path(a.out).exists():
        with open(a.out, newline="") as f:
            done = {r["id"]: r for r in csv.DictReader(f)}
    todo = rows if a.redo else [r for r in rows if r["id"] not in done]
    print(f"{len(rows)} candidates selected, checking {len(todo)} "
          f"({len(rows) - len(todo)} already in {a.out})", flush=True)

    results = dict(done)

    def save():
        with open(a.out, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
            w.writeheader()
            w.writerows(results.values())
        keeps = []
        for r in results.values():
            pj = Path(r.get("workdir", "")) / "pair.json"
            if r.get("decision") == "KEEP" and pj.exists():
                keeps.append(json.loads(pj.read_text()))
        Path(a.out).with_name("pairs_verified.json").write_text(json.dumps(keeps, indent=1))

    n_done = [0]

    def job(r):
        res = verify(r, root, a.nod_runs, a.od_runs)
        with LOCK:
            results[res["id"]] = res
            save()
            n_done[0] += 1
            print(f"[{n_done[0]}/{len(todo)}] {res['decision']:4} {res['id']}  ({res.get('notes', '')[:110]})",
                  flush=True)

    with ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(job, todo))
    save()
    kept = sum(r.get("decision") == "KEEP" for r in results.values())
    print(f"\nKEEP {kept}/{len(results)}.  Results: {a.out}   Usable pairs: {Path(a.out).with_name('pairs_verified.json')}")


if __name__ == "__main__":
    main()
