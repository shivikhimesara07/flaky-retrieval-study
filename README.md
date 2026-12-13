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
| `idoft_shortlist.csv` | IDoFT Python candidates after screening (`screen_fixes.py`) |
| `kept_pairs_tierA.csv` | the 35 verified flaky/fixed pairs, with pattern, category and fix description |
| `verify_results.csv`, `my_tier_A_results.csv` | KEEP/DROP result of every tier-A candidate |
| `pairs_verified.json` | verified pairs: checkout, venv and fixed test file per pair (paths are machine-specific, see below) |
| `targets.csv` | hand-picked target functions (42 used after the per-project cap) |
| `prompts.jsonl`, `prompts_preview.md` | prompts for N, F, X, FX |
| `prompts_R.jsonl` | R prompts, with the 3 BM25-retrieved tests recorded per target (`retrieved`) |
| `retrieval_report.csv` | per target: which tests BM25 retrieved, and whether they are the pair's own flaky test, a verified flaky test, or risky (`analyze_retrieval.py`) |
| `prompts_S_ranked.jsonl` | S prompts after the static check, with the full BM25 ranking per target (input to the S rerun check) |
| `prompts_S.jsonl` | final S prompts (after the rerun check) |
| `example_rerun_checks.csv` | every candidate example S checked, and why it was admitted or dropped |
| `generations_N_F_R/`, `generations_X_FX/`, `generations_S/` | generated tests: `code/` (extracted test files), `raw/` (full model replies), `generations.jsonl` (one line per sample) |
| `evaluation_N_F_R_matched42/`, `evaluation_X_FX_matched42/`, `evaluation_S/` | evaluation results on the 42 analysed targets: `eval_samples.csv` (per file), `eval_tests.csv` (per test), `summary.csv` (per condition) |
| `evaluation_N_F_R/`, `evaluation_X_FX/` | N / F / R and X / FX evaluations on all 46 targets (before the per-project cap) |
| `logs/` | run logs |
| `demo/` | toy project with one pair of each flakiness kind, for trying `validate_pairs.py` |
| `docs/PIPELINE.md` | detailed notes on every pipeline step |


## Requirements

Linux or macOS, git, Python 3.11+ for the scripts, [uv](https://docs.astral.sh/uv/) for the project
environments, [Ollama](https://ollama.com) for generation, and `ruff` (`pip install ruff`) for SteadyRAG's
static check.

## Reproducing the study

1. **Verify the pairs** (clones each project, builds a venv dated to the fix commit, checks the flakiness):

       python verify_candidates.py idoft_shortlist.csv --workers 6

   Writes `verify_results.csv`, `pairs_verified.json` and checkouts in `verify_work/` (several GB, not in the repo).

2. **Choose target functions** (`targets.csv` in the repo is our hand-picked list):

       python find_targets.py pairs_verified.json --top 3

3. **Build the prompts:**

       python build_prompts.py pairs_verified.json targets.csv --skip-capped                          # N F X FX
       python build_prompts.py pairs_verified.json targets.csv --skip-capped --conditions R \
              --out prompts_R.jsonl                                                                         # R (BM25)
       python build_steady_prompts.py pairs_verified.json targets.csv --conditions S --skip-capped \
              --out prompts_S_ranked.jsonl                                                                  # S, static check

4. **Generate tests** (all conditions with the same model build, on one machine):

       ollama pull gemma4:latest
       python generate_ollama.py prompts.jsonl --model gemma4:latest --num-predict 8192 --out generations

5. **Evaluate:**

       python evaluate_generated.py generations/generations.jsonl pairs_verified.json --out evaluation

6. **Retrieval analysis (RQ3):** how often BM25 picks the pair's own flaky test, a verified flaky test, or a
   risky one (flaky marker or Ruff rule), and R vs. N flakiness:

       python analyze_retrieval.py prompts_R.jsonl pairs_verified.json --kept kept_pairs_tierA.csv \
              --eval evaluation_N_F_R_matched42/eval_samples.csv \
              --eval-tests evaluation_N_F_R_matched42/eval_tests.csv

   The evaluation files must hold both R and N rows, as `evaluation_N_F_R_matched42/` does.

7. **SteadyRAG end to end** (rerun check on the examples, then generation and evaluation):

       bash run_S.sh

   This runs `select_steady_examples.py` (3 runs alone, 3 twice in one process, 5 shuffled per candidate;
   stops at 3 admitted examples), then the same generation and evaluation as the other conditions.

**Paths.** Records store each pair's checkout (`repo_dir`) and venv (`python`), which only exist on the machine
that ran step 1. On a new machine, run step 1, then rewrite the paths:

    python remap_paths.py pairs_verified.json prompts.jsonl generations/generations.jsonl

## Results

Over 42 targets (126 generated files per condition), the share of flaky files was N 2.5%, F 15.2%, X 7.3%,
FX 8.0%, R 9.8% and S 8.0%. The per-condition numbers are in each evaluation folder's `summary.csv`;
the report explains how files were filtered to the 42 analysed targets.

**Note on `generations_N_F_R/generations.jsonl`.** Three N samples (`parso__test_permission_error__9::Grammar.parse::N`
sample 0 and `yamicache__test_main__16::Cache.cached::N` samples 1 and 2) have no line in this file; their
test files are in `code/` and `raw/`, and they are evaluated like every other sample.
