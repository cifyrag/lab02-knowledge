#!/usr/bin/env bash
# Runs every query of queries.json once in modes oneshot, rag and agent.
# Console logs and the JSON results go to results/raw/. Usage: bash results/run_experiment.sh [id ...]
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
RAW="$ROOT/results/raw"
mkdir -p "$RAW"
PAUSE="${PAUSE:-10}"
ids=("$@")
[ ${#ids[@]} -eq 0 ] && ids=(1 2 3 4 5)
cd "$ROOT/kb-agent"
for id in "${ids[@]}"; do
  q=$(python3 -c "import json,sys;print(next(x['query'] for x in json.load(open(sys.argv[1])) if x['id']==int(sys.argv[2])))" "$ROOT/results/queries.json" "$id")
  echo "== $id: $q"
  for mode in oneshot rag agent; do
    uv run python main.py "$q" --mode "$mode" > "$RAW/q${id}_${mode}.log" 2>&1
    saved=$(grep -oE '(result|trace) saved: \S+' "$RAW/q${id}_${mode}.log" | awk '{print $3}')
    [ -n "$saved" ] && cp "$saved" "$RAW/q${id}_${mode}.json"
    sleep "$PAUSE"
  done
done
echo done
