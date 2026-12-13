# Does Retrieval Spread Flakiness?

Code and data for *Does Retrieval Spread Flakiness? A Controlled Study of Retrieval-Augmented Test Generation*
(CS 59300 final project, Purdue University; Mehak Jain, Shruti Priya, Shivi Khimesara).

We ask whether a flaky test, shown to an LLM as an example in the prompt, makes the model write flaky tests,
how often ordinary BM25 retrieval puts such a test in the prompt, and whether a safeguarded generator
(SteadyRAG) prevents it. Only the example slot of the prompt changes between conditions:

| Condition | Example in the prompt |
|---|---|
| N  | none |
| F  | the known flaky test |
| X  | the same test after the developer's fix |
| FX | both, labelled before / after the fix |
| R  | the 3 tests BM25 ranks most similar to the target function |
| S  | SteadyRAG: R's ranking, but each example must pass a static check (flaky markers, Ruff rules) and a rerun check (alone, twice in one process, shuffled with its module); the prompt adds determinism rules |

Every generated test file is run 33 times (10 alone, 20 shuffled with the flaky test's module, 3 with each
test run twice in one process) and labelled stable, flaky or broken.

## Repository layout

| Path | What it is |
|---|---|
| `scripts/` | all code (run from the repository root; see `docs/PIPELINE.md` for each script) |
| `data/idoft_shortlist.csv` | IDoFT Python candidates after screening (`screen_fixes.py`) |
| `data/kept_pairs_tierA.csv` | the 35 verified flaky/fixed pairs, with pattern, category and fix description |
| `data/verify_results.csv`, `data/my_tier_A_results.csv` | KEEP/DROP result of every tier-A candidate |
| `data/pairs_verified.json` | verified pairs: checkout, venv and fixed test file per pair (paths are machine-specific, see below) |
| `data/targets.csv` | hand-picked target functions (42 used after the per-project cap) |
| `prompts/prompts.jsonl`, `prompts/prompts_preview.md` | prompts for N, F, X, FX |
| `prompts/prompts_R.jsonl` | R prompts, with the BM25-retrieved tests recorded per target |
| `prompts/prompts_S_ranked.jsonl` | S prompts after the static check, with the full BM25 ranking per target (input to the S rerun check) |
| `prompts/prompts_S.jsonl` | final S prompts (after the rerun check) |
| `prompts/example_rerun_checks.csv` | every candidate example S checked, and why it was admitted or dropped |
| `generations/` | generated tests of all conditions: `code/` (extracted test files), `raw/` (full model replies), `generations.jsonl` (one line per sample), `generations_matched_42.jsonl` (the 42 analysed targets) |
| `evaluation/matched_42_targets/` | evaluation results on the 42 analysed targets: `eval_samples.csv` (per file), `eval_tests.csv` (per test), `summary.csv` (per condition) |
| `evaluation/all_46_targets/` | N, F, X, FX, R on all 46 targets (before the per-project cap) |
| `results/retrieval_report.csv` | which tests BM25 retrieved per target, and whether each is the pair's own flaky test, a verified flaky test, or risky |
| `logs/` | run logs |
| `demo/` | toy project with one pair of each flakiness kind, for trying `validate_pairs.py` |
| `docs/PIPELINE.md` | detailed notes on every pipeline step |

## Requirements

Linux or macOS, git, Python 3.11+ for the scripts, [uv](https://docs.astral.sh/uv/) for the project
environments, [Ollama](https://ollama.com) for generation, and `ruff` for SteadyRAG's static check:

    curl -LsSf https://astral.sh/uv/install.sh | sh     # or: brew install uv
    ollama pull gemma4:latest                          # Ollama must be running: curl localhost:11434
    uv tool install ruff

## Reproducing the study

Run every command from the repository root. The repo already holds all outputs; to regenerate them, first move
`generations/`, `evaluation/`, `results/`, `prompts/prompts_S.jsonl` and `prompts/example_rerun_checks.csv`
aside, since generation and evaluation skip samples they find already done.

1. **Verify the pairs** (clones each project, builds a venv dated to the fix commit, checks the flakiness;
   about 25-40 minutes, about 35 of 46 kept; rerun the command to continue if it stops):

       python3 scripts/verify_candidates.py data/idoft_shortlist.csv --workers 4

   Writes `data/verify_results.csv`, `data/pairs_verified.json` and checkouts in `verify_work/` (several GB,
   not in the repo). Then install what generated tests need into every pair's venv:

       python3 -c "import json; print('\n'.join(p['python'] for p in json.load(open('data/pairs_verified.json'))))" \
         | xargs -I{} uv pip install -q --python {} coverage pytest-mock

2. **Choose target functions** (`data/targets.csv` in the repo is our hand-picked list):

       python3 scripts/find_targets.py data/pairs_verified.json --top 3

3. **Build the prompts:**

       python3 scripts/build_prompts.py data/pairs_verified.json data/targets.csv                     # N F X FX
       python3 scripts/build_prompts.py data/pairs_verified.json data/targets.csv --conditions R \
               --out prompts/prompts_R.jsonl --preview prompts/prompts_R_preview.md                 # R (BM25)
       python3 scripts/build_steady_prompts.py data/pairs_verified.json data/targets.csv \
               --conditions S --skip-capped                                                         # S, static check
       cat prompts/prompts.jsonl prompts/prompts_R.jsonl > prompts/prompts_all.jsonl

4. **Generate tests** (all conditions with the same model and settings, on one machine; add `--limit 4` for a trial):

       python3 scripts/generate_ollama.py prompts/prompts.jsonl   --model gemma4:latest --num-predict 8192 --out generations
       python3 scripts/generate_ollama.py prompts/prompts_R.jsonl --model gemma4:latest --num-predict 8192 --out generations

5. **Evaluate**, then keep the 42 analysed targets (drops the 4 capped PyGraph pairs):

       python3 scripts/evaluate_generated.py generations/generations.jsonl data/pairs_verified.json \
               --conditions N F X FX R --prompts prompts/prompts_all.jsonl --out evaluation/all_46_targets
       python3 scripts/filter_matched42.py data/targets.csv --eval evaluation/all_46_targets \
               --out evaluation/matched_42_targets

6. **SteadyRAG end to end** (rerun check on the examples, then generation and evaluation into
   `evaluation/matched_42_targets/`):

       bash scripts/run_S.sh

   This runs `select_steady_examples.py` (3 runs alone, 3 twice in one process, 5 shuffled per candidate;
   stops at 3 admitted examples), then the same generation and evaluation as the other conditions.

7. **Retrieval analysis** (how often BM25 picks flaky or risky tests, and R vs. N):

       python3 scripts/analyze_retrieval.py prompts/prompts_R.jsonl data/pairs_verified.json \
               --kept data/kept_pairs_tierA.csv --eval evaluation/matched_42_targets/eval_samples.csv \
               --eval-tests evaluation/matched_42_targets/eval_tests.csv

**Paths.** Records store each pair's checkout (`repo_dir`) and venv (`python`), which only exist on the machine
that ran step 1. To reuse our prompts and generations on a new machine, run step 1, then rewrite the paths:

    python3 scripts/remap_paths.py data/pairs_verified.json prompts/prompts.jsonl prompts/prompts_R.jsonl \
            prompts/prompts_S.jsonl generations/generations.jsonl

## Results

Over 42 targets (126 generated files per condition), the share of flaky files was N 2.5%, F 15.2%, X 7.3%,
FX 8.0%, R 9.8% and S 8.0%. BM25 put the pair's own flaky test in the top 3 for 31 of the 42 targets.
The per-condition numbers (flaky tests, pass rate, coverage) are in `evaluation/matched_42_targets/summary.csv`.
