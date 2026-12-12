#!/usr/bin/env bash
# SteadyRAG (S): example selection with static + rerun checks -> generate -> standard evaluation.
# Same model and settings as R: gemma4:latest, temperature 0.8, num_ctx 16384, seeds 1000-1002, 3 samples.
# Re-running continues where it stopped (generation and evaluation resume; selection reruns, cached per run).
set -euo pipefail
PY="${PYTHON:-python3}"
cd "$(dirname "$0")"
mkdir -p logs
if [ ! -f prompts_S.jsonl ]; then
  "$PY" select_steady_examples.py prompts_S_ranked.jsonl pairs_verified.json \
      --out prompts_S.jsonl.tmp --audit example_rerun_checks.csv 2>&1 | tee -a logs/select_S.log
  mv prompts_S.jsonl.tmp prompts_S.jsonl
fi
"$PY" generate_ollama.py prompts_S.jsonl --model gemma4:latest --num-predict 8192 \
    --out generations_S 2>&1 | tee -a logs/generate_S.log
"$PY" evaluate_generated.py generations_S/generations.jsonl pairs_verified.json \
    --prompts prompts_S.jsonl --out evaluation_S 2>&1 | tee -a logs/evaluate_S.log
