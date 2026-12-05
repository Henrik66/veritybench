#!/bin/sh
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
python3 "$HERE/profit_score.py" \
  --scenario "$HERE/scenario.json" \
  --run-dir /logs/revenue-benchmark \
  --out /logs/verifier
