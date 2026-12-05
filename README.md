# Verity Bench

Verity Bench is an evaluation in which an AI seller manages a whole sales book: 12 to 20 accounts that compete for limited capacity, discount authority and time. The buyers are deterministic, so every run can be replayed and every quote decided again by an independent grader. Each book has a known best plan, computed with full knowledge of every buyer, so a run is scored against what was actually achievable.

The scored suite is 36 cold-start tasks in 18 pairs. Each pair is one book and a variant that changes one business fact. The score is gross profit against the best plan, with operating gates.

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

These checks cover the simulator, the grader, the profit scoring code (in the unit tests) and the 31 authored books under `scenarios/`. They do not replay model runs. That is the next command.

## Reproduce the leaderboard

```sh
make reproduce     # or: python3 tools/reproduce.py
```

This recomputes the model leaderboard from the released grading evidence, `charts/veritybench-v1-replay.json.gz`. The bundle holds, for every task, the exact scenario and its stored best plans, and for every scored episode, the files the grader reads (`run.json`, `events.jsonl`, `crm.json`, `vp_report.json`) with the published score.

**The bundle is not published yet.** It will be assembled when the 27-model sweep finishes. Until then the command stops at once with exit code 2, printing its usage line and this message:

```
reproduce.py: error: Missing replay evidence at <repo>/charts/veritybench-v1-replay.json.gz.
```

With the bundle in place, `tools/reproduce.py`:

1. Checks that `grader/grade.py`, `tools/profit_score.py` and `tools/round_two_score.py` in your checkout have the same SHA-256 as the ones used in the sweep, and that each scenario matches its recorded checksum.
2. Solves every task again with the simulator's `solve()`, once for best gross profit and once for best revenue, and requires both to equal the stored best plans.
3. Regrades every scored episode with the independent grader and the profit rubric, and requires the score, each score component and each gate to equal the published values.
4. Rebuilds each model's statistics and requires its mean score and scored-episode count to equal the published ones.
5. Writes `build/reproduced-v1/results.json` and the chart `build/reproduced-v1/veritybench-v1.svg`, and prints one ranked line per model with a score on every task.

Any mismatch stops the run with an error that names the task and model. It needs Python 3.10 or newer, standard library only, no API key and no network. `--archive` and `--output` change the input and output paths. The run time has not been measured on the full bundle yet. Building and solving all 36 tasks takes about 2 seconds, so the time will be mostly regrading.

## The scored suite

```sh
make tasks         # python3 tools/build_tasks.py --output build/sales-books
```

packages 36 tasks, offline, in under 2 seconds. Every task starts cold: the seller gets the CRM and the catalog, no practice transcripts, 50 tool calls and 20 clock steps. The 36 come from the 31 authored books like this (`tools/build_benchmark_tasks.py`):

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

## Run a model

One model on one task, calling the provider API directly and grading locally:

```sh
cp .env.example .env           # then fill in the keys for the providers you use
make run MANIFEST=tools/example-jobs.json BOOK=midweek-change-01 ENV_FILE=.env BUDGET=5
```

`BOOK` is a folder name under `build/sales-books`. `BUDGET` is a total spend limit in US dollars. The manifest is a JSON list of jobs (`provider` is `openai`, `anthropic`, `google` or `bedrock`, prices are US dollars per million tokens and only feed the spend limit). Each run lands in `run-output/local/<book>/<slug>/<mode>/<provider>/` with its grade in `verifier/`.

The full suite, 27 model routes on all 36 tasks (12 routes in local Docker, 15 through Valkyrie on Modal):

```sh
python3 tools/run_suite.py --build --env-file .env --output run-output/veritybench-v1
```

This needs Docker, provider keys, and access to the team's Valkyrie organization and Modal workspace for the hosted half. `--dry-run` checks the task bundle and the pinned dataset without starting episodes, and `--provider local` runs only the Docker half. `python3 tools/report_suite.py run-output/veritybench-v1` rebuilds `results.json`, `results.md` and `veritybench-v1.svg` from the saved runs. Details: [tools/suite.md](tools/suite.md).

## Results

- **Full suite (36 tasks, 27 model routes, one rollout per task).** In progress. The results and the replay bundle will be in `charts/` when the sweep is verified. No numbers are quoted here until then.
- **Round 1 (15 models, one 12-account book, one rollout per model and feedback mode).** [charts/findings.md](charts/findings.md) has the original revenue-scored results. [charts/round-1-rescored.md](charts/round-1-rescored.md) and `.json` apply the profit rubric with strict gates to the same saved runs. `charts/veritybench-v1.png` and `.pdf` are the Round 1 chart. The run folders are not committed, so Round 1 cannot be regraded from a clone.
- **What changed between rounds.** [charts/round-2-changes.md](charts/round-2-changes.md).

## What is in the repo

| Path | Contents |
| --- | --- |
| `scenarios/` | The 31 authored books, one folder each (`scenario.json`, a `reference_trace.json` that reaches the best profit, author notes), a two-account fixture and a practice set. [scenarios/README.md](scenarios/README.md). |
| `scenarios/_baselines/`, `_generators/` | Scripted sellers that use no model (`make baselines`), and the scripts that write the generated books. |
| `agent/simulator/` | The deterministic simulator and the oracle (`solve`), standard library only. |
| `agent/seller/`, `agent/contract.yaml` | The model-driven seller and its hosted run contract. |
| `grader/` | The independent grader, the stored oracles and the rationale judge. [grader/README.md](grader/README.md). |
| `evaluation-fixtures/` | 40 saved runs with expected grades: 33 honest, 7 forged. |
| `tools/` | Task builders, profit scoring, the single-task and full-suite runners, the report and chart builders, and `reproduce.py`. [tools/suite.md](tools/suite.md). |
| `charts/` | Round 1 results and chart, the rescore, and the Round 2 notes. The replay bundle goes here. |
| `submission/` | Results-table builder for the earlier rubric, decision card builder, write-up. |
| `presentation/` | Static slideshow (`make slides`). |
| `tests/` | Simulator and book tests. |
| `verify.py`, `Makefile` | The one-command check and the other entry points (`make help`). |
| `AGENTS.md`, `LEDGER.md`, `revenue-benchmark-build-spec.md` | Team working rules, the append-only build log, and the build spec. |

## Known limitations

- Buyers are deterministic and rule-based. They answer questions and accept or decline quotes. They do not negotiate.
- One rollout per model per task. Live model calls can differ between attempts, so differences between close models are not established. Complete models get an interval from resampling the 18 pairs.
- The replay bundle and full-suite results are not published yet, so today a clone can verify the benchmark but not a model score.
- `make verify` checks the 31 authored books. 18 of the 36 packaged tasks are generated at build time. Their best plans are recomputed by the builder and again by `make reproduce`, not by `make verify`.
- `make reproduce` requires the three scoring files to be byte-identical to the ones used in the sweep, so it has to run on the commit the bundle was captured from, or a later one that leaves them untouched.
- Scores are compared exactly. The team ledger notes that the packaged verifier runs on Python 3.12 and that other Python versions can differ by a hundredth when a sum lands exactly on a half point.
- Round 1 covers one book and used earlier rubrics. Keep its numbers labelled as Round 1.
- `submission/WRITEUP.md`, `submission/results.py` and `grader/README.md` still describe the earlier revenue rubric. This file and `tools/suite.md` describe the current scoring.
- `make run` and the full suite need provider credentials and network, so `make verify` does not exercise them.
