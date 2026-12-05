#!/bin/sh
# Harbor verifier for one sales book. tools/build_tasks.py copies this file to
# tests/test.sh, grader/grade.py to tests/grade.py, the book's scenario.json to
# tests/scenario.json, and solve()'s output to tests/oracle.json, so the grader
# reads the trusted fixture rather than the seller's working copy.
set -eu
ORACLE=""
if [ -f /tests/oracle.json ]; then ORACLE="--oracle /tests/oracle.json"; fi
python3 /tests/grade.py \
  --scenario /tests/scenario.json \
  --run-dir /logs/revenue-benchmark \
  --out /logs/verifier $ORACLE
