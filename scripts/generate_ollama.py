#!/usr/bin/env python3
"""
Generate test samples for every prompt with a local Ollama model.

For each prompt in prompts.jsonl (from build_prompts.py) it asks the model --samples times
(default 3, temperature 0.8, a different fixed seed per sample so runs are reproducible),
extracts the Python code from the reply and saves it. Nothing is written into the project
checkouts: the evaluation step copies each sample to its `save_path` in the pre-fix checkout
when it runs it.

Output (in --out, default generations/):
  generations.jsonl          one line per sample: ids, condition, model, settings, timing,
                             token counts, extraction status, path of the code file
  code/<prompt>/sample_<k>.py  the extracted test code
  raw/<prompt>/sample_<k>.txt  the model's full reply (for checking extraction)

Re-running continues where it stopped (finished samples are skipped).

Setup:
  1. install Ollama (https://ollama.com) and start it (`ollama serve`, or the desktop app)
  2. ollama pull qwen2.5-coder:7b       (or any other model; pass it with --model)

Usage:
  python scripts/generate_ollama.py prompts/prompts.jsonl --model gemma4:latest --num-predict 8192
  python scripts/generate_ollama.py prompts/prompts.jsonl --model gemma4:latest --num-predict 8192 --limit 8   # quick trial
  python scripts/generate_ollama.py prompts/prompts_R.jsonl --model gemma4:latest --num-predict 8192
"""
import argparse
import ast
import json
import platform
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock

LOCK = Lock()


def safe_name(s):
    return re.sub(r"[^\w.-]+", "_", s).strip("_")[:150]


# ------------------------------------------------------------------ Ollama

def ollama_chat(host, model, prompt, options, timeout, think=None, progress=None):
    """Streamed chat call. Returns a dict shaped like Ollama's non-streamed reply.
    progress(phase, n_tokens) is called while tokens arrive (phase: 'thinking' or 'writing')."""
    payload = {"model": model, "messages": [{"role": "user", "content": prompt}],
               "stream": True, "options": options}
    if think is not None:
        payload["think"] = think
    req = urllib.request.Request(f"{host}/api/chat", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    content, thinking, last, n = [], [], {}, 0
    with urllib.request.urlopen(req, timeout=timeout) as r:
        for line in r:
            if not line.strip():
                continue
            chunk = json.loads(line)
            if "error" in chunk:
                raise ValueError(chunk["error"])
            msg = chunk.get("message", {})
            if msg.get("thinking"):
                thinking.append(msg["thinking"])
                n += 1
                if progress:
                    progress("thinking", n)
            if msg.get("content"):
                content.append(msg["content"])
                n += 1
                if progress:
                    progress("writing", n)
            if chunk.get("done"):
                last = chunk
    last["message"] = {"role": "assistant", "content": "".join(content), "thinking": "".join(thinking)}
    return last


def check_server(host, model):
    """Exit with a clear message if Ollama or the model is missing. Returns info on the exact build."""
    try:
        with urllib.request.urlopen(f"{host}/api/tags", timeout=10) as r:
            entries = json.loads(r.read()).get("models", [])
    except Exception as e:
        sys.exit(f"Cannot reach Ollama at {host} ({e}). Start it with `ollama serve`.")
    match = [m for m in entries if m.get("name") in (model, model + ":latest")]
    if not match:
        names = ", ".join(m.get("name", "?") for m in entries) or "none"
        sys.exit(f"Model {model!r} is not pulled. Run: ollama pull {model}\nAvailable: {names}")
    m = match[0]
    d = m.get("details") or {}
    info = {"model_digest": (m.get("digest") or "")[:12], "model_quantization": d.get("quantization_level", ""),
            "model_parameter_size": d.get("parameter_size", "")}
    print(f"Model build: {model}  id={info['model_digest'] or '?'}  quantization={info['model_quantization'] or '?'}"
          f"  size={info['model_parameter_size'] or '?'}", flush=True)
    return info


# ------------------------------------------------------------------ code extraction

def extract_code(text):
    """Return (code, status). status: ok | syntax_error | no_code."""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)  # reasoning models
    blocks = re.findall(r"```(?:python|py|Python)?[ \t]*\n(.*?)```", text, re.S)
    if not blocks:  # unterminated block (reply cut off) -> take what is there
        m = re.search(r"```(?:python|py)?[ \t]*\n(.*)", text, re.S)
        blocks = [m.group(1)] if m else []
    if not blocks and re.search(r"^\s*(import |from |def test)", text, re.M):
        blocks = [text]  # model answered with bare code
    if not blocks:
        return "", "no_code"
    # prefer blocks with tests in them, then the longest
    blocks.sort(key=lambda b: ("def test" in b, len(b)), reverse=True)
    code = blocks[0].strip() + "\n"
    try:
        ast.parse(code)
        status = "ok"
    except SyntaxError:
        status = "syntax_error"
    if "def test" not in code:
        status = "no_tests" if status == "ok" else status
    return code, status


# ------------------------------------------------------------------ main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prompts")
    ap.add_argument("--model", default="qwen2.5-coder:7b")
    ap.add_argument("--host", default="http://localhost:11434")
    ap.add_argument("--samples", type=int, default=3)
    ap.add_argument("--temperature", type=float, default=0.8)
    ap.add_argument("--num-ctx", type=int, default=16384,
                    help="context window in tokens; Ollama's default (2048-4096) silently cuts long prompts")
    ap.add_argument("--num-predict", type=int, default=2048, help="max tokens to generate")
    ap.add_argument("--seed", type=int, default=1000, help="sample k uses seed + k")
    ap.add_argument("--conditions", nargs="+")
    ap.add_argument("--skip-capped", action="store_true", help="skip prompts of capped PyGraph pairs")
    ap.add_argument("--limit", type=int, help="only the first N prompts (for a trial)")
    ap.add_argument("--workers", type=int, default=1,
                    help="parallel requests; >1 only helps if OLLAMA_NUM_PARALLEL is set on the server")
    ap.add_argument("--timeout", type=int, default=900, help="seconds per request")
    ap.add_argument("--think", choices=["auto", "on", "off"], default="auto",
                    help="for reasoning models: off = answer without a thinking phase (much faster)")
    ap.add_argument("--quiet", action="store_true", help="no live token counter")
    ap.add_argument("--out", default="generations")
    a = ap.parse_args()

    prompts = [json.loads(l) for l in open(a.prompts) if l.strip()]
    if a.conditions:
        prompts = [p for p in prompts if p["condition"] in a.conditions]
    if a.skip_capped:
        capped = {"test_get_all_vertex", "test_is_terminal", "test_num_edges", "test_true_regular_graph"}
        prompts = [p for p in prompts if not (p["project"] == "richecr/PyGraph"
                                              and p["flaky_test"].split("::")[-1] in capped)]
    if a.limit:
        prompts = prompts[:a.limit]

    out = Path(a.out)
    (out / "code").mkdir(parents=True, exist_ok=True)
    (out / "raw").mkdir(parents=True, exist_ok=True)
    manifest = out / "generations.jsonl"
    done = set()
    if manifest.exists():
        for l in manifest.read_text().splitlines():
            r = json.loads(l)
            if r.get("model") == a.model and r.get("status") != "request_failed":
                done.add((r["prompt_id"], r["sample"]))

    jobs = [(p, k) for p in prompts for k in range(a.samples) if (p["prompt_id"], k) not in done]
    print(f"{len(prompts)} prompts x {a.samples} samples; {len(jobs)} to generate with {a.model}", flush=True)
    if not jobs:
        return
    build = check_server(a.host, a.model)
    think = {"auto": None, "on": True, "off": False}[a.think]
    print("Sending the first request (the first one also loads the model, which can take a minute)...",
          flush=True)

    counter = {"n": 0}
    t_start = time.time()

    def run(job):
        p, k = job
        options = {"temperature": a.temperature, "seed": a.seed + k, "num_ctx": a.num_ctx,
                   "num_predict": a.num_predict}
        t0 = time.time()
        rec = {"prompt_id": p["prompt_id"], "sample": k, "pair_id": p["pair_id"], "target_id": p["target_id"],
               "condition": p["condition"], "project": p["project"], "pattern": p.get("pattern", ""),
               "target": p["target"], "target_file": p.get("target_file", ""),
               "save_path": p["save_path"], "repo_dir": p["repo_dir"],
               "python": p["python"], "prefix_commit": p.get("prefix_commit", ""),
               "model": a.model, **build, "machine": platform.node(), "os": platform.system(),
               # auto = not sent, so the model's own default applies (gemma4: thinking on)
               "think": a.think,
               "options": options}
        try:
            last_print = [0.0]

            def progress(phase, n):
                if a.quiet or a.workers > 1:
                    return
                now = time.time()
                if now - last_print[0] > 1.0:
                    last_print[0] = now
                    print(f"\r   {p['condition']:2} s{k} {phase}... {n} tokens, {now - t0:.0f}s   ",
                          end="", flush=True)

            resp = ollama_chat(a.host, a.model, p["prompt"], options, a.timeout, think, progress)
            if not a.quiet and a.workers == 1:
                print("\r" + " " * 70 + "\r", end="")
            text = resp.get("message", {}).get("content", "")
            code, status = extract_code(text)
            rec["thinking_chars"] = len(resp.get("message", {}).get("thinking", "") or "")
            pe = resp.get("prompt_eval_count") or 0
            rec.update(status=status, prompt_tokens=pe, output_tokens=resp.get("eval_count"),
                       seconds=round(time.time() - t0, 1),
                       prompt_maybe_truncated=bool(pe and pe >= a.num_ctx - 8),
                       output_maybe_truncated=resp.get("done_reason") == "length")
            folder = safe_name(p["prompt_id"])
            (out / "raw" / folder).mkdir(parents=True, exist_ok=True)
            (out / "raw" / folder / f"sample_{k}.txt").write_text(text)
            if code:
                (out / "code" / folder).mkdir(parents=True, exist_ok=True)
                cp = out / "code" / folder / f"sample_{k}.py"
                cp.write_text(code)
                rec["code_file"] = str(cp)
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
            rec.update(status="request_failed", error=str(e)[:300], seconds=round(time.time() - t0, 1))
        with LOCK:
            with open(manifest, "a") as f:
                f.write(json.dumps(rec) + "\n")
            counter["n"] += 1
            n = counter["n"]
            eta = (time.time() - t_start) / n * (len(jobs) - n)
            warn = " PROMPT CUT (raise --num-ctx)" if rec.get("prompt_maybe_truncated") else ""
            warn += " OUTPUT CUT (raise --num-predict)" if rec.get("output_maybe_truncated") else ""
            print(f"[{n}/{len(jobs)}] {rec['status']:13} {p['prompt_id']} s{k} "
                  f"({rec.get('seconds')}s, ~{eta/60:.0f} min left){warn}", flush=True)

    with ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(run, jobs))

    recs = [json.loads(l) for l in manifest.read_text().splitlines() if json.loads(l).get("model") == a.model]
    from collections import Counter
    print("\nstatus counts:", dict(Counter(r["status"] for r in recs)))
    print(f"manifest: {manifest}")


if __name__ == "__main__":
    main()
