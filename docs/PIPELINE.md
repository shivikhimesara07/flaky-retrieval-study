# Flaky dataset tools

Requirements: Linux or macOS, git, Python 3.11+ (to run the scripts), and uv
(`curl -LsSf https://astral.sh/uv/install.sh | sh`). uv downloads Python 3.8+ for the projects
by itself; projects that only work on Python 3.6/3.7 end as install failures.

## Main step: verify every candidate

    python verify_candidates.py idoft_shortlist.csv                  # tier A (start here)
    python verify_candidates.py idoft_shortlist.csv --tiers A B      # add the backups
    python verify_candidates.py idoft_shortlist.csv --only-project PyGraph --redo

For each candidate it:
1. clones the project and checks out the commit just before the fix, and saves the fixed test file
2. corrects the test ID if IDoFT left out the class name
3. builds a venv: for each Python version that fits the commit date, it first installs the
   project's dependencies as they were on that date (uv --exclude-newer), then current versions;
   it reads requirements files, Pipfile, setup.py / pyproject, and installs modules the test is
   missing; it stops trying after 25 minutes per candidate
4. runs the checks for the category:
   - NIO: passes once, fails when run twice in one process; fixed version passes twice
   - NOD/ID: 30 runs, must fail at least once; fixed version passes all 30
   - OD (victim): passes alone, fails when run after the rest of its file / test folder;
     fixed version passes both ways
   - OD (brittle): fails alone, passes in the suite's normal order; fixed version passes alone

Outputs (saved after every candidate, so you can stop and restart; finished candidates are skipped,
`--redo` re-checks the selected ones and keeps everything else):
- verify_results.csv  : KEEP/DROP per candidate, the stage reached, Python used, pass counts, reason
- pairs_verified.json : every KEEP, ready for the next steps (checkout, venv python, fixed test)
- verify_work/work/<id>/log.txt : every install command and test run with output

Expect roughly 20-40 minutes for tier A with `--workers 6` (pingouin's test file is the slow one).

## Reading DROPs
- "install_failed" with a display error (pyglet): the test needs a screen; on Linux run the whole
  script under `xvfb-run` if you want those.
- "fails on its first run -> broken": often needs the network or an external service.
- "...did not fail" / "never failed": the flakiness does not reproduce on your machine.
Look in log.txt before giving up on a project you want; a pinned dependency is often a quick fix.

## Choosing target functions
    python find_targets.py pairs_verified.json --top 3
Runs each flaky test under coverage.py, lists the project functions it executes or calls, and
scores them (called by the test, executed, has a docstring, size, public). Writes
target_candidates.csv (all) and targets.csv (top N). Review by hand: targets.csv shipped here is
our hand-picked list (one primary target per pair, plus a secondary one where useful).

## Building the prompts (conditions N, F, X, FX)
    python build_prompts.py pairs_verified.json targets.csv               # all targets
    python build_prompts.py pairs_verified.json targets.csv --skip-capped # leave out capped PyGraph pairs
Writes prompts.jsonl (one line per target x condition, with the prompt text, the pair's checkout,
venv python and where to save the generated test) and prompts_preview.md (readable samples).
All conditions share one template; only the example slot changes. Examples are the test function
plus the context it depends on (imports, module-level state, fixtures, class attributes, setup).

## Condition R (BM25 retrieval) and the retrieval analysis
    python build_prompts.py pairs_verified.json targets.csv --skip-capped --conditions R --out prompts_R.jsonl
    python generate_ollama.py prompts_R.jsonl --model gemma4:latest --num-predict 8192 --out generations
    python evaluate_generated.py generations/generations.jsonl pairs_verified.json --prompts prompts_R.jsonl --out evaluation
    python analyze_retrieval.py prompts_R.jsonl pairs_verified.json --kept kept_pairs_tierA.csv \
           --eval evaluation_N_F_R_matched42/eval_samples.csv --eval-tests evaluation_N_F_R_matched42/eval_tests.csv
(In the repo, N, F and R share one generations and one evaluation folder: generations_N_F_R/,
evaluation_N_F_R/ for all 46 targets, evaluation_N_F_R_matched42/ for the 42 analysed ones.)
R shows the 3 tests of the pre-fix test suite most similar to the target (BM25, k1=1.5, b=0.75; query =
target name + code; every test function in the suite is a candidate, flaky ones included). Each record
keeps the ranked tests in `retrieved`. analyze_retrieval.py reports how often retrieval picks the pair's
own flaky test, a verified flaky test of any of our pairs, or a risky test (flaky marker, or Ruff
DTZ/S311/S108/S113/PLW0603/RUF012), and, with evaluation files holding R and N rows, R vs. N flakiness
(flaky files, flaky tests, flaky among passing, coverage, per target). Writes retrieval_report.csv.
Needs ruff (pip install ruff).

## Generating tests with Ollama
    ollama pull qwen2.5-coder:7b
    python generate_ollama.py prompts.jsonl --model qwen2.5-coder:7b --conditions N F --limit 4   # trial
    python generate_ollama.py prompts.jsonl --model qwen2.5-coder:7b --skip-capped                 # full run
3 samples per prompt at temperature 0.8 (seed 1000+k, so runs repeat). Saves the extracted code in
generations/code/, the full replies in generations/raw/, and one line per sample in
generations/generations.jsonl (status ok / syntax_error / no_code / no_tests / request_failed).
It stops and resumes safely. Nothing is written into the checkouts; evaluation copies each sample to
its save_path in the pre-fix checkout. --num-ctx defaults to 16384 because Ollama's own default is
small and silently cuts long prompts; a warning is printed if a prompt or reply was cut.

## Evaluating the generated tests
    python evaluate_generated.py generations/generations.jsonl pairs_verified.json
    python evaluate_generated.py generations/generations.jsonl pairs_verified.json --limit 6   # trial
For each sample: copies it into the pair's pre-fix checkout, runs it 10x alone, 20x shuffled together
with the flaky test's module (new seed each run), and 3x with every test run twice in one process
(catches NIO). Each test function is labelled stable / flaky / broken (flaky ones also say where they
failed: alone, shuffled, second_run); each sample is flaky if any of its tests is. One extra coverage.py
run gives line coverage of the target function. The checkout is reset after every sample.
Outputs in evaluation/: eval_samples.csv, eval_tests.csv, summary.csv (rates per condition).
Resumes where it stopped. Checkout paths come from pairs_verified.json on this machine.

## Paths on your machine (repo_dir, python)
Every prompt/generation record stores the pair's pre-fix checkout (repo_dir) and its venv (python).
They come from pairs_verified.json, so they are only right on the machine that ran verify_candidates.py.
On a new machine: run verify_candidates.py, then either rebuild the prompts (build_prompts.py) or
rewrite the paths in existing files:
    python remap_paths.py pairs_verified.json prompts.jsonl generations/generations.jsonl

## Other scripts
- validate_pairs.py : the checks themselves; also works on a hand-written pairs.json
  (see pairs.example.json; demo/ has one toy pair of each kind:
  `cd demo && python ../validate_pairs.py pairs.json` after setting "python" in demo/pairs.json).
- screen_fixes.py   : produced the screening columns of idoft_shortlist.csv from IDoFT's py-data.csv.
