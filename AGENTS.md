# Working in this repo (read this first, every session)

Four people and their AI agents are building on `main` at the same time.
We coordinate through one file: `LEDGER.md`.

## Before you start work
1. `git pull --rebase`
2. Read `LEDGER.md` from the last entry you remember to the end.
3. Read `revenue-benchmark-build-spec.md` if you have not.

## While you work
- Edit only the paths your computer owns (table below). If you need a change
  in someone else's path, write a ledger entry asking for it. Do not make it.
- Shared interfaces (tool names, response fields, event fields, file paths,
  money units) change only after a ledger entry marked `INTERFACE CHANGE`.

## Every time you push
1. Add an entry at the BOTTOM of `LEDGER.md` (format is at the top of that file).
2. `git pull --rebase`, then `git push`. Push small and often.
3. If `LEDGER.md` conflicts, keep both entries, in time order. Never delete
   or rewrite someone else's entry.
4. Do not force-push. Do not rewrite history on `main`.

## Who owns what

| Computer | Owns | Do not touch |
| --- | --- | --- |
| 1 · Sales world | `scenarios/`, `agent/simulator/`, `tests/test_simulator.py` | everything else |
| 2 · Seller and hosted runs | `agent/contract.yaml`, `agent/seller/`, `tools/`, `tasks/` | everything else |
| 3 · Grader and submission | `grader/`, `evaluation-fixtures/`, `submission/` | everything else |
| Landing page | `landing/` (or its own folder) | everything else |

Shared files anyone may edit: `LEDGER.md` (append only), `AGENTS.md` and the
build spec (after a ledger entry).

## Where things are
- Scenario format and quote rules: `scenarios/README.md`
- Shared catalog and buyer patterns: `scenarios/WORLD.md`
- Simulator: `agent/simulator/` (`Simulator`, `load_scenario`, `solve`)
- Tests: `python3 -m unittest discover -s tests`
