#!/bin/sh
# Verifier for one sales book. tools/build_tasks.py copies grader/ to the task's
# tests/ and puts the book's trusted scenario.json beside this script.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
python3 "$HERE/grade.py" \
  --scenario "$HERE/scenario.json" \
  --run-dir /logs/revenue-benchmark \
  --out /logs/verifier
