#!/usr/bin/env bash
# SteadyRAG (S): example selection with static + rerun checks -> generate -> standard evaluation.
# Same model and settings as R: gemma4:latest, temperature 0.8, num_ctx 16384, seeds 1000-1002, 3 samples.
# Re-running continues where it stopped (generation and evaluation resume; selection reruns, cached per run).
# Run it after evaluation/matched_42_targets/ exists (README step 12): S is added to that folder.
set -euo pipefail
PY="${PYTHON:-python3}"
cd "$(dirname "$0")/.."
mkdir -p logs
if [ ! -f prompts/prompts_S.jsonl ]; then
  "$PY" scripts/select_steady_examples.py prompts/prompts_S_ranked.jsonl data/pairs_verified.json \
      --out prompts/prompts_S.jsonl.tmp --audit prompts/example_rerun_checks.csv 2>&1 | tee -a logs/select_S.log
  mv prompts/prompts_S.jsonl.tmp prompts/prompts_S.jsonl
fi
"$PY" scripts/generate_ollama.py prompts/prompts_S.jsonl --model gemma4:latest --num-predict 8192 \
    --out generations 2>&1 | tee -a logs/generate_S.log
"$PY" scripts/evaluate_generated.py generations/generations.jsonl data/pairs_verified.json \
    --conditions S --prompts prompts/prompts_S.jsonl --out evaluation/matched_42_targets 2>&1 | tee -a logs/evaluate_S.log
