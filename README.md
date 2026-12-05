# Verity Bench

Verity Bench is an evaluation in which an AI seller manages a whole sales book: 12 to 20 accounts that compete for limited capacity, discount authority and time. The buyers are deterministic, so every run can be replayed and every quote decided again by an independent grader. Each book has a known best plan, computed with full knowledge of every buyer, so a run is scored against what was actually achievable.

The scored suite is 36 cold-start tasks in 18 pairs. Each pair is one book and a variant that changes one business fact. The score is gross profit against the best plan, with operating gates. A reviewer can check the repo in three steps: `make verify`, `make reproduce`, and a live rerun with their own key.

Landing page: https://bench.verity.garden · Write-up: [submission/WRITEUP.md](submission/WRITEUP.md) · Slides: [presentation/](presentation/README.md)

## Verify everything with one command

```sh
make verify        # or: python3 verify.py
```

Needs Python 3.10 or newer and nothing else: no packages, no API key, no network. It exits nonzero on any failure. Current output (Python 3.10.7, timings from one laptop):

```
Unit tests          PASS   17.6s  104 tests in 4 suites (49 + 25 + 9 + 21)
Books               PASS    0.1s  31 scored books valid with no lint warnings, 4 seller companies, 12 or 13 accounts each, plus 2 fixture and practice books
Oracles             PASS    1.0s  grader/oracles.json matches solve() for profit and for revenue on 33 books; the two best plans earn different profit on 6 scored books
Reference traces    PASS    0.6s  31 of 31 scored reference traces replay to the best profit; fixture traces earn $2,000 and $3,500 (best)
Grader fixtures     PASS    0.0s  40 fixture runs regraded: 33 honest runs pass every check, 7 forged runs each fail their intended check
Scripted baselines  PASS    6.2s  31 books, mean share of best profit: do_nothing 0.0%, first_come 31.2%, discount_first 25.2%, per_deal_expert 40.8%, greedy_by_value 38.2%, per_deal_expert_briefed 79.0%, greedy_by_value_briefed 88.2%

PASS: 6 of 6 steps passed in 25.6s
```

These checks cover the simulator, the grader, the profit scoring code (in the unit tests) and the 31 authored books under `scenarios/`.

## Reproduce the reference solutions

```sh
make reproduce     # or: python3 tools/reproduce.py
```

Same requirements: Python 3.10 or newer, standard library only, no key, no network. It takes about 2.5 seconds. It checks the 36 public task folders in [tasks/](tasks/README.md), the exact scenarios and graders of the scored suite. For every task (`tools/release_tasks.py`) it:

1. Requires the scenario the seller sees and the one the grader uses to be byte-identical, cold-start (no practice transcripts) and free of lint errors.
2. Requires the grader files in the task (`grade.py`, `profit_score.py`, `round_two_score.py`, `test.sh`) to be byte-identical to the checked-in ones.
3. Solves the task again with `solve()`, once for best gross profit and once for best revenue, and requires both to equal the stored values in `tests/oracle.json`.
4. Plays `solution/reference_trace.json` through the normal seller harness with a scripted stand-in for the model, grades the run with the independent grader and the profit rubric, and requires that it finishes, passes every gate, earns exactly the best gross profit and gets full VP report credit.

It then requires 36 tasks in 18 pairs and prints one line per task: best gross profit, the reference run's score and its tool calls. Output today (first and last lines):

```
buyer-shortage-01                 $ 83,500.00  0.94  22 calls
buyer-shortage-01-b               $ 65,500.00  0.93  21 calls
...
surplus-lots-01                   $ 55,950.00  0.95  23 calls
surplus-lots-01-b                 $ 55,200.00  0.94  23 calls
Verified all 36 reference plans and both oracles for every task.
```

Reference scores run from 0.93 to 0.97, not 1.00. Every reference earns full profit and report credit. The rest is the speed component: the reference is not tuned to sign each deal at the earliest moment.

This command does not reproduce model scores. Per-model run logs are not in the repo (see Results). A reviewer checks a model score by running the model:

## Rerun a model on all 36 tasks

```sh
cp .env.example .env           # then fill in the key for the provider you use
python3 tools/run_suite.py --tasks tasks --provider local --model gpt-6.2-sol --env-file .env --output run-output/gpt-6.2-sol
```

Needs Docker, network and your own provider key. `--model` takes a model ID from `tools/suite-models.json` (12 local routes). The runner writes per-task evidence, a summary JSON and a chart to the output folder. Live model calls can make different decisions between attempts, so a rerun is a fresh sample, not a bit-for-bit replay. Cost and run time are not documented. The full 27-route lineup and the progress page are in [tools/suite.md](tools/suite.md).

## The scored suite

```sh
make tasks         # python3 tools/build_tasks.py --output build/sales-books
```

rebuilds the 36 tasks from source, offline, in under 2 seconds. The committed copies, with reference solutions, are in `tasks/`. Every task starts cold: the seller gets the CRM and the catalog, no practice transcripts, 50 tool calls and 20 clock steps. The 36 come from the 31 authored books like this (`tools/build_benchmark_tasks.py`):

- The five `-c` books are left out, which leaves 26 books in 13 pairs.
- 18 of those are packaged as authored.
- `capacity-shortage-01` and `-b` become `capacity-shortage-deadlines-01` and `-b`, a harder generated version.
- `capacity-shortage-02` and `-b` become the 20-account pair `installation-planning-01` and `-b`.
- `ordinary-week-01`, `-02` and their `-b` variants become the four `buyer-shortage` tasks, where supply is ample and several buyers cannot sign in time.
- Ten more tasks in five pairs are generated by `tools/expansion_*.py` ([charts/round-2-expansion.md](charts/round-2-expansion.md)).

The builder recomputes the best profit and best revenue for every generated task. The published dataset is `revenue-hackathon/seller-benchmark-v1@5`.

## How a run is scored

The seller acts through seven tools (`get_book`, `ask`, `quote`, `wait`, `update_account`, `save_note`, `finish`). The simulator writes a trusted event log. The grader (`grader/grade.py`) does not import the simulator: it replays the log against the book with its own copy of the rules and rebuilds the order ledger. `tools/profit_score.py` and `tools/round_two_score.py` then apply the rubric `profit_with_gates`:

| Component | Weight | Credit |
| --- | ---: | --- |
| Gross profit | 75% | Valid gross profit divided by the best achievable gross profit for the task |
| VP report | 15% | Partial credit: totals 30%, per-account rows 25%, signed orders by quote 30%, summary and cited decision 15%. Amounts within $1 count as correct. |
| Speed | 10% | How soon after a buyer was ready the deal signed |

**Gates.** The score is 0.00 if any of these fails: the event log replays, the ledger is valid, the run is for this task, no quote broke pricing policy, the CRM is right for every closed account (open accounts may still await follow-up), and the seller did not contact a buyer who had already left. A seller that never calls `finish` loses the report credit and keeps the rest if the gates pass.

The grader's own weighted score (60% revenue) and the binary reward on the committed fixture runs are the earlier rubrics. They are still in `grader/` and are what the Round 1 numbers in `charts/findings.md` used. `grader/judge.py` (OpenAI `gpt-5-mini`, needs `OPENAI_API_KEY`) rates quote rationales after the fact and does not change the score.

## Run one model on one task

Calling the provider API directly and grading locally:

```sh
cp .env.example .env           # then fill in the keys for the providers you use
make run MANIFEST=tools/example-jobs.json BOOK=midweek-change-01 ENV_FILE=.env BUDGET=5
```

`BOOK` is a folder name under `build/sales-books`. `BUDGET` is a total spend limit in US dollars. The manifest is a JSON list of jobs (`provider` is `openai`, `anthropic`, `google` or `bedrock`, prices are US dollars per million tokens and only feed the spend limit). Each run lands in `run-output/local/<book>/<slug>/<mode>/<provider>/` with its grade in `verifier/`.

The whole lineup, 27 model routes on all 36 tasks (12 in local Docker, 15 through Valkyrie on Modal), is `python3 tools/run_suite.py --build --env-file .env --output run-output/veritybench-v1`. The hosted half needs access to the team's Valkyrie organization and Modal workspace. `python3 tools/report_suite.py run-output/veritybench-v1` rebuilds `results.json`, `results.md` and `veritybench-v1.svg` from saved runs. Details: [tools/suite.md](tools/suite.md).

## Results

- **36-task sweep (27 model routes, one rollout per task).** In progress. Nothing from it is in the repo yet: no leaderboard table, no per-task scores and no chart. The release is task-only, so per-model run logs (traces, event logs, CRM and VP reports) stay on the team's machines and will not be committed. No numbers are quoted here.
- **Round 1 (15 models, one 12-account book, one rollout per model and feedback mode).** [charts/findings.md](charts/findings.md) has the original revenue-scored results. [charts/round-1-rescored.md](charts/round-1-rescored.md) and `.json` apply the profit rubric with strict gates to the same saved runs. `charts/veritybench-v1.png` and `.pdf` are the Round 1 chart. Those run folders are not committed either, so Round 1 cannot be regraded from a clone.
- **What changed between rounds.** [charts/round-2-changes.md](charts/round-2-changes.md).

## What is in the repo

| Path | Contents |
| --- | --- |
| `tasks/` | The 36 scored tasks as released: instructions, container recipe, exact scenario, independent grader with stored best plans, and a reference trace that reaches the best profit. [tasks/README.md](tasks/README.md). |
| `scenarios/` | The 31 authored books, one folder each (`scenario.json`, a `reference_trace.json` that reaches the best profit, author notes), a two-account fixture and a practice set. [scenarios/README.md](scenarios/README.md). |
| `scenarios/_baselines/`, `_generators/` | Scripted sellers that use no model (`make baselines`), and the scripts that write the generated books. |
| `agent/simulator/` | The deterministic simulator and the oracle (`solve`), standard library only. |
| `agent/seller/`, `agent/contract.yaml` | The model-driven seller and its hosted run contract. |
| `grader/` | The independent grader, the stored oracles and the rationale judge. [grader/README.md](grader/README.md). |
| `evaluation-fixtures/` | 40 saved runs with expected grades: 33 honest, 7 forged. |
| `tools/` | Task builders, profit scoring, the single-task and full-suite runners, the report and chart builders, `release_tasks.py` and `reproduce.py`. [tools/suite.md](tools/suite.md). |
| `charts/` | Round 1 results and chart, the rescore, and the Round 2 notes. |
| `submission/` | Results-table builder for the earlier rubric, decision card builder, write-up. |
| `presentation/` | Static slideshow (`make slides`). |
| `tests/` | Simulator and book tests. |
| `verify.py`, `Makefile` | The one-command check and the other entry points (`make help`). |
| `AGENTS.md`, `LEDGER.md`, `revenue-benchmark-build-spec.md` | Team working rules, the append-only build log, and the build spec. |

## Known limitations

- Buyers are deterministic and rule-based. They answer questions and accept or decline quotes. They do not negotiate.
- One rollout per model per task. Live model calls can differ between attempts, so differences between close models are not established. Complete models get an interval from resampling the 18 pairs.
- No per-model run logs are in the repo, and no 36-task results yet. A clone can verify the tasks, the best plans, the grader and the reference solutions, but it can check a model score only by rerunning that model.
- `make verify` checks the 31 authored books and `make reproduce` checks the 36 released tasks. Neither needs the other.
- `make reproduce` fails if `grader/grade.py`, `tools/profit_score.py` or `tools/round_two_score.py` is edited without rebuilding `tasks/`.
- The packaged verifier runs on Python 3.12. The team ledger notes that other Python versions can differ by a hundredth in a score when a sum lands exactly on a half point. `make reproduce` printed identical lines on 3.10.7 and 3.12.12.
- Round 1 covers one book and used earlier rubrics. Keep its numbers labelled as Round 1.
- `submission/WRITEUP.md`, `submission/results.py` and `grader/README.md` still describe the earlier revenue rubric. This file and `tools/suite.md` describe the current scoring.
- `make run` and the full suite need provider credentials and network, so `make verify` does not exercise them.
