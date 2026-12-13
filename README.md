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
Source: `evaluation/matched_42_targets/` (`summary.csv`, `eval_samples.csv`, `eval_tests.csv`).
Retrieval (RQ3): BM25 put the pair's own flaky test in the top 3 for 31 of the 42 targets
(`results/retrieval_report.csv`).

## Repository layout

Folders follow the pipeline: `data/` → `prompts/` → `generations/` → `evaluation/` → `results/`.
Every condition lives in the same files; the `condition` column (N, F, X, FX, R, S) tells them apart.

```
scripts/                    all code (run from the repository root, see the table below)
data/
  idoft_shortlist.csv       188 IDoFT Python tests with a GitHub fix PR, screened into tiers A-E
  verify_results.csv        KEEP/DROP result of every tier-A candidate (also my_tier_A_results.csv)
  kept_pairs_tierA.csv      the 35 verified flaky/fixed pairs: pattern, category, fix description
  pairs_verified.json       per pair: checkout, venv and fixed test file (paths are machine-specific)
  targets.csv               hand-picked target functions; over_project_cap_5 marks the 4 capped pairs
prompts/
  prompts.jsonl             N, F, X, FX prompts (46 targets); prompts_preview.md shows samples
  prompts_R.jsonl           R prompts (46 targets), with the retrieved tests in "retrieved"
  prompts_S_ranked.jsonl    S after the static check, with the full BM25 ranking per target
  prompts_S.jsonl           final S prompts (42 targets), after the rerun check
  example_rerun_checks.csv  every candidate example S checked, and why it was admitted or dropped
generations/
  code/<target>_<cond>/     extracted test files, sample_0.py ... sample_2.py
  raw/<target>_<cond>/      full model replies
  generations.jsonl         one line per generated file, all conditions
  generations_matched_42.jsonl   the same, restricted to the 42 analysed targets
evaluation/
  matched_42_targets/       the reported results: all six conditions on the 42 analysed targets
  all_46_targets/           N, F, X, FX, R on all 46 targets, before the per-project cap
                            (each: eval_samples.csv per file, eval_tests.csv per test function,
                             eval_samples.jsonl per file with details, summary.csv per condition)
results/
  retrieval_report.csv      per target and rank: the retrieved test, and whether it is the pair's own
                            flaky test, a verified flaky test, or risky
logs/                       run logs (S, and the X / FX 42-target evaluation)
demo/                       toy project with one pair of each flakiness kind (pairs.example.json, pairs.json)
docs/PIPELINE.md            detailed notes on every step
```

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

## Run it on your machine

Every command runs from the repository root. Steps 1-5 set up the tools; steps 6-14 rerun the study.
The repo already contains every output, so you can also stop after any step and compare.

**1. Get the code**

    git clone https://github.com/shivikhimesara07/flaky-retrieval-study.git
    cd flaky-retrieval-study

**2. Check git and Python** (Linux or macOS; Python 3.11+ is best for the scripts)

    git --version
    python3 --version

**3. Install uv.** The scripts use it to build each project's Python environment with the package versions
of its fix date (it also downloads the old Python versions the projects need).

    curl -LsSf https://astral.sh/uv/install.sh | sh
    source $HOME/.local/bin/env
    uv --version

(or `brew install uv` on macOS)

**4. Install Ollama and the model** (from https://ollama.com/download), then check it is serving:

    ollama pull gemma4:latest
    ollama list                        # gemma4:latest should be listed
    curl http://localhost:11434        # should print "Ollama is running"

If `curl` fails, start the Ollama app (or `ollama serve` in another terminal).

**5. Install ruff** (SteadyRAG's static check and the retrieval analysis). If plain `pip install` refuses with
an "externally managed environment" error, use uv:

    uv tool install ruff
    ruff --version

(`pandas` is only needed to redo the IDoFT screening, `scripts/screen_fixes.py`; nothing else needs extra packages.)

**6. Verify the flaky pairs** (about 25-40 minutes; downloads the projects into `verify_work/`, several GB):

    python3 scripts/verify_candidates.py data/idoft_shortlist.csv --workers 4

- Clones each tier-A project at the commit before its fix, builds a venv with the packages of that date
  (`uv --exclude-newer`), and keeps a pair only if the test is flaky before the fix and passes after.
- Results: `data/verify_results.csv` (KEEP/DROP per test) and `data/pairs_verified.json` (kept pairs, with the
  paths of your checkouts and venvs). These replace the repo's copies; the next steps need your paths.
- Expect about 35 KEEP out of 46. If it stops, run the same command again: it continues where it left off.

**7. Prepare the project environments.** Generated tests may use coverage and pytest-mock's `mocker`
fixture, so install both into every pair's venv:

    python3 -c "import json; print('\n'.join(p['python'] for p in json.load(open('data/pairs_verified.json'))))" \
      | xargs -I{} uv pip install -q --python {} coverage pytest-mock

**8. Choose target functions** (optional: `data/targets.csv` is our final, hand-checked list, and this command
overwrites it):

    python3 scripts/find_targets.py data/pairs_verified.json --top 3

It scores each function the flaky test executes (+3 called directly, +2 executed, +1 docstring, +1 five lines
or more, +1 public, -2 under three lines, -2 special method); we then checked the top candidates by hand.
PyGraph had 9 pairs, so it is capped at 5 (`over_project_cap_5` in `targets.csv`): 31 pairs, 42 targets.

**9. Build the prompts** (with your own paths). First move our outputs aside: generation and evaluation resume
from whatever is already in their folders, so with our files in place they would skip every sample.

    mkdir -p ../our_outputs
    mv generations evaluation results prompts/prompts_S.jsonl prompts/example_rerun_checks.csv ../our_outputs/

Then:

    python3 scripts/build_prompts.py data/pairs_verified.json data/targets.csv
    python3 scripts/build_prompts.py data/pairs_verified.json data/targets.csv --conditions R \
            --out prompts/prompts_R.jsonl --preview prompts/prompts_R_preview.md
    cat prompts/prompts.jsonl prompts/prompts_R.jsonl > prompts/prompts_all.jsonl

- `prompts/prompts.jsonl`: 184 prompts (N, F, X, FX for 46 targets), plus `prompts/prompts_preview.md` to read
  some of them. `prompts/prompts_R.jsonl`: 46 R prompts, with the 3 tests BM25 retrieved for each.
- All 46 targets are built; step 12 restricts the results to 42 (`--skip-capped` would build only the 42).

**10. Generate tests with Ollama.** Try a few first:

    python3 scripts/generate_ollama.py prompts/prompts.jsonl --model gemma4:latest --num-predict 8192 \
            --conditions N F --limit 4 --out generations

It shows live progress; results go to `generations/` (`code/` test files, `raw/` replies,
`generations.jsonl`). Then the full runs, with the study's settings (3 samples per prompt, temperature 0.8,
seeds 1000-1002, context 16384, up to 8192 output tokens), all on one machine:

    python3 scripts/generate_ollama.py prompts/prompts.jsonl   --model gemma4:latest --num-predict 8192 --out generations
    python3 scripts/generate_ollama.py prompts/prompts_R.jsonl --model gemma4:latest --num-predict 8192 --out generations

Generation resumes where it stopped. A reply that was cut off is reported; delete its line from
`generations/generations.jsonl` and run the command again to regenerate it.

**11. Evaluate** (each file: 10 runs alone, 20 shuffled with the flaky test's module, 3 with each test run twice;
then one coverage run). Try a few first, then everything:

    python3 scripts/evaluate_generated.py generations/generations.jsonl data/pairs_verified.json \
            --prompts prompts/prompts_all.jsonl --limit 6 --out /tmp/eval_trial
    python3 scripts/evaluate_generated.py generations/generations.jsonl data/pairs_verified.json \
            --conditions N F X FX R --prompts prompts/prompts_all.jsonl --out evaluation/all_46_targets

`--prompts` must contain every condition being evaluated (it is where each target's source file is looked up
for coverage). Evaluation resumes where it stopped, and prints the rates per condition at the end.

**12. Restrict to the 42 analysed targets:**

    python3 scripts/filter_matched42.py data/targets.csv --generations generations/generations.jsonl \
            --out generations/generations_matched_42.jsonl
    python3 scripts/filter_matched42.py data/targets.csv --eval evaluation/all_46_targets \
            --out evaluation/matched_42_targets

Drops the 4 capped PyGraph pairs and recomputes `summary.csv`; this gives the N, F, X, FX and R rows of the
results table. (In the repo, X and FX were re-evaluated from `generations_matched_42.jsonl` instead of
filtered; both ways give the same numbers.)

**13. SteadyRAG (S)** on the 42 targets. Run it after step 12: it adds S to `evaluation/matched_42_targets/`.

    python3 scripts/build_steady_prompts.py data/pairs_verified.json data/targets.csv --conditions S --skip-capped
    bash scripts/run_S.sh

The first command ranks each target's test suite with BM25 and drops candidates with a flaky marker or a Ruff
finding (`prompts/prompts_S_ranked.jsonl`). `run_S.sh` reruns the remaining candidates (3 runs alone, 3 twice in
one process, 5 shuffled with their module; a candidate is admitted only if it passes every run, up to 3 per
target), then generates and evaluates S with the same settings.

**14. Retrieval analysis (RQ3):** how often BM25 picks the pair's own flaky test, a verified flaky test or a
risky one, and R vs. N flakiness, overall and per target:

    python3 scripts/analyze_retrieval.py prompts/prompts_R.jsonl data/pairs_verified.json \
            --kept data/kept_pairs_tierA.csv \
            --eval evaluation/matched_42_targets/eval_samples.csv \
            --eval-tests evaluation/matched_42_targets/eval_tests.csv

Writes `results/retrieval_report.csv`.

**Reusing our files instead.** `prompts/` and `generations/` in the repo store the checkout and venv paths of
the machine that made them. To evaluate our generated tests on your machine without regenerating, run steps 6-7,
then rewrite those paths:

    python3 scripts/remap_paths.py data/pairs_verified.json prompts/prompts.jsonl prompts/prompts_R.jsonl \
            prompts/prompts_S.jsonl generations/generations.jsonl

**Without cloning anything,** you can try the flakiness checks on a toy project:
`cd demo && python3 ../scripts/validate_pairs.py pairs.json` (after setting `"python"` in `demo/pairs.json`).

## Notes

- `generations/generations.jsonl` has no line for three N samples
  (`parso__test_permission_error__9::Grammar.parse::N` sample 0 and `yamicache__test_main__16::Cache.cached::N`
  samples 1 and 2). Their test files are in `code/` and `raw/`, and they are evaluated like every other sample.
- Flakiness that depends on timing or randomness rarely reproduced during verification, so the dataset covers
  shared-state flakiness: non-idempotent tests (25 pairs) and order-dependent ones (10).
