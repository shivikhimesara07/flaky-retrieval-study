#!/usr/bin/env python3
"""
Point prompts.jsonl / generations.jsonl at the checkouts on THIS machine.

repo_dir (the pair's pre-fix checkout) and python (its venv) are machine-specific paths.
This rewrites them, matching by pair_id, from the pairs_verified.json that
verify_candidates.py wrote on this machine. A .bak copy of every file is kept.

Usage:
  python scripts/remap_paths.py data/pairs_verified.json prompts/prompts.jsonl
  python scripts/remap_paths.py data/pairs_verified.json prompts/prompts.jsonl generations/generations.jsonl
"""
import json
import shutil
import sys
from pathlib import Path


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    pairs = {p["id"]: p for p in json.loads(Path(sys.argv[1]).read_text())}
    for name in sys.argv[2:]:
        path = Path(name)
        lines = [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
        changed, missing = 0, set()
        for r in lines:
            p = pairs.get(r.get("pair_id"))
            if p is None:
                missing.add(r.get("pair_id"))
                continue
            if r.get("repo_dir") != p["repo_dir"] or r.get("python") != p["python"]:
                r["repo_dir"], r["python"] = p["repo_dir"], p["python"]
                changed += 1
        shutil.copyfile(path, path.with_name(path.name + ".bak"))
        path.write_text("".join(json.dumps(r) + "\n" for r in lines))
        print(f"{name}: {changed} of {len(lines)} records updated (backup: {path.name}.bak)")
        if missing:
            print(f"  WARNING: {len(missing)} pairs are not in {sys.argv[1]} (not verified on this machine):")
            for m in sorted(missing):
                print("   ", m)
    exists = [p for p in pairs.values() if not Path(p["repo_dir"]).is_dir()]
    if exists:
        print(f"WARNING: {len(exists)} repo_dir folders from {sys.argv[1]} do not exist here.")


if __name__ == "__main__":
    main()
