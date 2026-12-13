# Does Retrieval Spread Flakiness?

Code and data for *Does Retrieval Spread Flakiness? A Controlled Study of Retrieval-Augmented Test Generation*
(CS 59300 final project, Purdue University; Mehak Jain, Shruti Priya, Shivi Khimesara).

We ask whether a flaky test, shown to an LLM as an example in the prompt, makes the model write flaky tests,
how often ordinary BM25 retrieval puts such a test in the prompt, and whether a safeguarded generator
(SteadyRAG) prevents it. Only the example slot of the prompt changes between conditions:

| Condition | Example in the prompt |
|---|---|
| N  | none (baseline) |
| F  | the known flaky test |
| X  | the same test after the developer's fix (matched control) |
| FX | both, labelled before / after the fix |
| R  | the 3 tests BM25 ranks most similar to the target function |
| S  | SteadyRAG: R's ranking, but each example must pass a static check (flaky markers, Ruff rules) and a rerun check (alone, twice in one process, shuffled with its module); the prompt adds determinism rules |

Every generated test file is run 33 times (10 alone, 20 shuffled with the flaky test's module, 3 with each
test run twice in one process). Each test function is labelled stable (passes every run), flaky (passes
some runs) or broken (never passes); a file is flaky if any of its tests is flaky.

## Results

42 target functions from 31 flaky/fixed pairs in 18 projects; 3 generated files per target, 126 per condition.

| Condition | Files | Usable | Flaky files | Flaky tests | Flaky among passing tests | Tests stable (pass rate) | Target coverage |
|---|---|---|---|---|---|---|---|
| N  | 126 | 120 | 3 (2.5%)   | 9 (1.4%)  | 3.0%  | 46.2% | 50.1% |
| F  | 126 | 125 | 19 (15.2%) | 37 (6.1%) | 12.0% | 44.5% | 70.3% |
| X  | 126 | 123 | 9 (7.3%)   | 16 (2.7%) | 5.1%  | 49.7% | 74.7% |
| FX | 126 | 125 | 10 (8.0%)  | 34 (5.3%) | 9.3%  | 51.3% | 76.6% |
| R  | 126 | 123 | 12 (9.8%)  | 27 (4.2%) | 8.5%  | 45.8% | 77.8% |
| S  | 126 | 125 | 10 (8.0%)  | 27 (3.7%) | 7.4%  | 46.7% | 63.4% |

*Usable*: the reply contained valid Python with at least one test; all rates are over usable files.
*Flaky among passing*: flaky tests out of tests that passed at least once (stable + flaky).
Sources: `evaluation_N_F_R_matched42/`, `evaluation_X_FX_matched42/`, `evaluation_S/` (`summary.csv`,
`eval_samples.csv`, `eval_tests.csv`). Retrieval (RQ3): BM25 put the pair's own flaky test in the top 3 for
31 of the 42 targets (`retrieval_report.csv`).

## Repository layout

| Path | What it is |
|---|---|
| **Dataset** | |
| `idoft_shortlist.csv` | 188 IDoFT Python tests with a GitHub fix PR, screened into tiers A-E (`screen_fixes.py`) |
| `verify_results.csv`, `my_tier_A_results.csv` | KEEP/DROP result of every tier-A candidate |
| `kept_pairs_tierA.csv` | the 35 verified flaky/fixed pairs, with pattern, category and fix description |
| `pairs_verified.json` | verified pairs: checkout, venv and fixed test file per pair (paths are machine-specific, see *Paths*) |
| `targets.csv` | hand-picked target functions; `over_project_cap_5` marks the 4 capped PyGraph pairs (42 targets used) |
| **Prompts** | |
| `prompts.jsonl`, `prompts_preview.md` | prompts for N, F, X, FX |
| `prompts_R.jsonl` | R prompts, with the BM25-retrieved tests recorded per target (`retrieved`) |
| `retrieval_report.csv` | per target and rank: the retrieved test, and whether it is the pair's own flaky test, a verified flaky test, or risky |
| `prompts_S_ranked.jsonl` | S prompts after the static check, with the full BM25 ranking (input to the rerun check) |
| `prompts_S.jsonl` | final S prompts (after the rerun check) |
| `example_rerun_checks.csv` | every candidate example S checked, and why it was admitted or dropped |
| **Generated tests** | `code/` extracted test files, `raw/` full model replies, `generations.jsonl` one line per sample, `generations_matched_42.jsonl` the 42-target subset |
| `generations_N_F_R/` | N, F, R (46 targets) |
| `generations_X_FX/` | X, FX (46 targets) |
| `generations_S/` | S (42 targets) |
| **Evaluation** | `eval_samples.csv` per file, `eval_tests.csv` per test function, `eval_samples.jsonl` per file with details, `summary.csv` per condition |
| `evaluation_N_F_R_matched42/`, `evaluation_X_FX_matched42/`, `evaluation_S/` | **the 42 analysed targets (reported results)** |
| `evaluation_N_F_R/`, `evaluation_X_FX/` | all 46 targets, before the per-project cap |
| **Other** | |
| `logs/` | run logs (S, and the X / FX 42-target evaluation) |
| `demo/` | toy project with one pair of each flakiness kind, for trying `validate_pairs.py` |
| `docs/PIPELINE.md` | detailed notes on every step |

### Scripts, in pipeline order

| Script | Step |
|---|---|
| `screen_fixes.py` | screens IDoFT candidates with a fix PR into tiers (what the fix touched, diff size) |
| `verify_candidates.py` (uses `validate_pairs.py`) | clones each project, builds a venv dated to the fix, checks the test is flaky before the fix and fixed after |
| `find_targets.py` | runs each flaky test under coverage.py and scores the functions it calls or executes |
| `build_prompts.py` | prompts for N, F, X, FX and R (BM25) |
| `build_steady_prompts.py`, `select_steady_examples.py`, `run_S.sh` | SteadyRAG (S): static check, rerun check, prompts, generation, evaluation |
| `generate_ollama.py` | generates the test files with a local Ollama model |
| `evaluate_generated.py` | runs each generated file 33 times and labels tests and files |
| `filter_matched42.py` | restricts generations or evaluation results to the 42 analysed targets |
| `analyze_retrieval.py` | RQ3: what BM25 retrieves, and R vs. N flakiness |
| `remap_paths.py` | rewrites checkout and venv paths for a new machine |

## Requirements

- Linux or macOS, git, Python 3.11+ for the scripts (standard library only, except `pandas` for `screen_fixes.py`)
- [uv](https://docs.astral.sh/uv/): builds each project's environment with the package versions of its fix date
- [Ollama](https://ollama.com) with `gemma4:latest` (Gemma 4 E4B, about 8B parameters) for generation
- `ruff` (`pip install ruff`) for SteadyRAG's static check and `analyze_retrieval.py`

## Reproducing the study

Steps 1-2 build the dataset (already in the repo); steps 3-8 produce every result above.

1. **Screen and verify the pairs.** `idoft_shortlist.csv` holds the IDoFT `py-data.csv` rows that have a
   GitHub fix PR, screened with `screen_fixes.py` (see `docs/PIPELINE.md`). Verify tier A:

       python verify_candidates.py idoft_shortlist.csv --workers 6

   Clones each project at the commit before its fix, builds a venv with the packages of that date
   (`uv --exclude-newer`), and keeps a pair only if the test is flaky before the fix and passes after.
   Writes `verify_results.csv`, `pairs_verified.json` and checkouts in `verify_work/` (several GB, not in
   the repo). 35 pairs from 18 projects pass; `kept_pairs_tierA.csv` lists them.

2. **Choose target functions** (`targets.csv` in the repo is our final, hand-checked list):

       python find_targets.py pairs_verified.json --top 3

   Scores each function the flaky test executes (+3 called directly, +2 executed, +1 docstring, +1 five
   lines or more, +1 public, -2 under three lines, -2 special method); the top candidates were then checked
   by hand. PyGraph had 9 pairs, so it is capped at 5 (`over_project_cap_5` in `targets.csv`): 31 pairs,
   42 targets.

3. **Prepare the project environments for evaluation.** Generated tests may use coverage and pytest-mock's
   `mocker` fixture, so install both into every pair's venv:

       python -c "import json; print('\n'.join(p['python'] for p in json.load(open('pairs_verified.json'))))" \
         | xargs -I{} uv pip install -q --python {} coverage pytest-mock

4. **Build the prompts:**

       python build_prompts.py pairs_verified.json targets.csv --skip-capped                     # N F X FX
       python build_prompts.py pairs_verified.json targets.csv --skip-capped --conditions R \
              --out prompts_R.jsonl                                                              # R (BM25)
       python build_steady_prompts.py pairs_verified.json targets.csv --conditions S --skip-capped \
              --out prompts_S_ranked.jsonl                                                       # S, static check

   (Without `--skip-capped`, all 46 targets are built; the repo's `prompts.jsonl` and `prompts_R.jsonl`
   hold all 46, and step 7 restricts the results to 42.)

5. **Generate tests.** Same model and settings for every condition: 3 samples per prompt, temperature 0.8,
   seeds 1000-1002, context 16384, up to 8192 output tokens, all on one machine:

       ollama pull gemma4:latest
       python generate_ollama.py prompts.jsonl   --model gemma4:latest --num-predict 8192 --conditions N F --out generations_N_F_R
       python generate_ollama.py prompts_R.jsonl --model gemma4:latest --num-predict 8192 --out generations_N_F_R
       python generate_ollama.py prompts.jsonl   --model gemma4:latest --num-predict 8192 --conditions X FX --out generations_X_FX

   Generation resumes where it stopped. A reply that was cut off is reported; delete its line from
   `generations.jsonl` and run the same command again to regenerate it.

6. **Evaluate** (each file: 10 runs alone, 20 shuffled with the flaky test's module, 3 run twice; then one
   coverage run):

       cat prompts.jsonl prompts_R.jsonl > prompts_all.jsonl
       python evaluate_generated.py generations_N_F_R/generations.jsonl pairs_verified.json --prompts prompts_all.jsonl --out evaluation_N_F_R
       python evaluate_generated.py generations_X_FX/generations.jsonl  pairs_verified.json --prompts prompts.jsonl --out evaluation_X_FX

   `--prompts` must contain every condition being evaluated: evaluation looks up each target's source file
   there to measure coverage. Evaluation also resumes where it stopped.

7. **Restrict to the 42 analysed targets:**

       python filter_matched42.py targets.csv --eval evaluation_N_F_R --out evaluation_N_F_R_matched42
       python filter_matched42.py targets.csv --eval evaluation_X_FX  --out evaluation_X_FX_matched42

   Drops the 4 capped PyGraph pairs and recomputes `summary.csv`. (In the repo, `evaluation_X_FX_matched42/`
   was made by re-evaluating `generations_X_FX/generations_matched_42.jsonl`, which `filter_matched42.py
   --generations` produces; both ways restrict the same 252 samples.)

8. **SteadyRAG (S)** end to end, on the 42 targets (rerun check on the examples, then generation and
   evaluation with the same settings):

       bash run_S.sh

   Runs `select_steady_examples.py` (per candidate example: 3 runs alone, 3 twice in one process, 5 shuffled
   with its module; it stops at 3 admitted examples), then `generate_ollama.py` and `evaluate_generated.py`
   into `generations_S/` and `evaluation_S/`.

9. **Retrieval analysis (RQ3):** how often BM25 picks the pair's own flaky test, a verified flaky test or a
   risky one (flaky marker or Ruff rule), and R vs. N flakiness, overall and per target:

       python analyze_retrieval.py prompts_R.jsonl pairs_verified.json --kept kept_pairs_tierA.csv \
              --eval evaluation_N_F_R_matched42/eval_samples.csv \
              --eval-tests evaluation_N_F_R_matched42/eval_tests.csv

   Writes `retrieval_report.csv`. The evaluation files must hold both R and N rows, as
   `evaluation_N_F_R_matched42/` does.

**Paths.** Records store each pair's checkout (`repo_dir`) and venv (`python`), which only exist on the machine
that ran step 1. On a new machine, run step 1, then rewrite the paths in the files you want to reuse:

    python remap_paths.py pairs_verified.json prompts.jsonl prompts_R.jsonl generations_N_F_R/generations.jsonl

To try the checks without cloning anything: `cd demo && python ../validate_pairs.py pairs.json` (after setting
`"python"` in `demo/pairs.json`).

## Notes

- `generations_N_F_R/generations.jsonl` has no line for three N samples
  (`parso__test_permission_error__9::Grammar.parse::N` sample 0 and `yamicache__test_main__16::Cache.cached::N`
  samples 1 and 2). Their test files are in `code/` and `raw/`, and they are evaluated like every other sample.
- Flakiness that depends on timing or randomness rarely reproduced during verification, so the dataset covers
  shared-state flakiness: non-idempotent tests (25 pairs) and order-dependent ones (10).
