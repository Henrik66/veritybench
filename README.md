<h1><img src="presentation/img/verity-icon.svg" alt="" height="28"> Verity Bench</h1>

**A benchmark for AI sales agents that run a whole book of accounts for a week with limited stock and time, where even strong models lose runs to CRM and pricing rule breaks.**

[Results site](https://bench.verity.garden/v2/) · [Slides](presentation/README.md) · [Tasks](tasks/) · [Demo video (2 min)](https://youtu.be/EzL6mrQD-48)

![tasks](https://img.shields.io/badge/tasks-36-2b6cb0) ![models](https://img.shields.io/badge/models-26-2b6cb0) ![runs](https://img.shields.io/badge/runs-936-2b6cb0) ![python](https://img.shields.io/badge/python-3.10%2B-3776ab) ![verify](https://img.shields.io/badge/verify-6%20of%206%20checks-2f855a)

### At a glance

- 36 tasks in 18 pairs (same book, one fact changed), each with a reference solution.
- 26 models, 936 scored runs, one run per task. Scores range from 88.9 (`gpt-6.2-astra`) to 0.3.
- Score: 75% gross profit against the best possible plan, 15% VP report checked against the event log, 10% speed. Six rule checks (gates) zero a run.
- 202 of 936 runs were zeroed by a gate: CRM 136, pricing policy 88, retention 1.
- A scripted seller that wins every deal it quotes earns only 41% of best profit across the 31 authored books.
- The grader caught 7 of 7 forged runs; the rationale judge agrees with 20 of 26 human labels.

### Quick start

```sh
git clone https://github.com/Henrik66/veritybench.git
cd veritybench
make verify        # 6 checks, 104 tests, about 25 s, no API key
```

Then `make reproduce` validates all 36 reference plans.

### Top 5

| Model | Score | % of best profit | Gates passed |
| --- | ---: | ---: | ---: |
| `gpt-6.2-astra` | 88.9 | 91.6% | 36/36 |
| `claude-fable-5-2` | 84.0 | 85.4% | 36/36 |
| `gpt-6.2-sol` | 78.7 | 85.0% | 35/36 |
| `gpt-6.1-terra` | 73.4 | 82.4% | 34/36 |
| `gemini-4-neon` | 73.1 | 76.6% | 36/36 |

[Full table below](#results)

**Contents:** [Verify](#verify-everything-with-one-command) · [Reproduce](#reproduce-the-reference-solutions) · [Rerun a model](#rerun-a-model-on-all-36-tasks) · [Valkyrie](#run-on-valkyrie) · [Scored suite](#the-scored-suite) · [Scoring](#how-a-run-is-scored) · [Run one task](#run-one-model-on-one-task) · [Results](#results) · [Repo map](#what-is-in-the-repo) · [Limitations](#known-limitations)

Built at the Frontier AI Evals Hackathon at Cornell (Revenue track) by Arsh, Pranav and Henrik.

## Overview

Verity Bench is an evaluation in which an AI seller manages a whole sales book: 12 to 20 accounts that compete for limited capacity, discount authority and time. The buyers are deterministic, so every run can be replayed and every quote decided again by an independent grader. Each book has a known best plan, computed with full knowledge of every buyer, so a run is scored against what was actually achievable.

The scored suite is 36 cold-start tasks in 18 pairs. Each pair is one book and a variant that changes one business fact. The score is gross profit against the best plan, with operating gates. A reviewer can check the repo in three steps: `make verify`, `make reproduce`, and a live rerun with their own key.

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

Needs Docker, network and your own provider key. `--model` takes a model ID from `tools/suite-models.json` (12 local routes). The runner writes per-task evidence, a summary JSON and a chart to the output folder. Live model calls can make different decisions between attempts, so a rerun is a fresh sample, not a bit-for-bit replay. The full 27-route lineup and the progress page are in [tools/suite.md](tools/suite.md).

## Run on Valkyrie

Valkyrie is the hosted eval platform the hackathon uses. It hosts the task containers, runs the seller agent against each of the 36 tasks in `revenue-hackathon/seller-benchmark-v1@5`, runs our grader, and records a run ID for every run.

Prerequisites: the `valk` CLI logged in with the `vals` profile and the team organization selected, access to the dataset, and the provider secrets set in Valkyrie by name (`modal-model-key` for the hosted suite routes, `veritybench-proprietary-<provider>` for the proprietary reruns). Secrets live in Valkyrie secrets, never in the repo. A local `.env` (copied from `.env.example`) only supplies values such as `AWS_REGION`.

The seller contract ([agent/contract.yaml](agent/contract.yaml)) takes optional `inference_provider` (`chat`, `openai`, `anthropic`, `google`, `bedrock`; default `chat`, an OpenAI-compatible chat call), `route_model` and `aws_region` (default `us-east-1`). Native modes read the selected provider's secret.

Run one hosted model on all 36 tasks (the local route is in [Rerun a model](#rerun-a-model-on-all-36-tasks)):

```sh
python3 tools/run_suite.py --build --provider modal --model MODEL_ID --env-file .env --output run-output/veritybench-v1
```

`MODEL_ID` comes from the `modal` list in `tools/suite-models.json`. Add `--dry-run` to check the hosted revision without starting episodes, `--label` for a distinct sweep, `--modal-concurrency` for active tasks per run, and `--retry-modal-errors` to retry transient provider failures once. Reusing the output folder and label resumes collection.

Run the proprietary models (separate Valkyrie run IDs, same 36-task revision and grader):

```sh
python3.12 tools/run_proprietary_hosted.py --env-file .env --output run-output/veritybench-proprietary-valkyrie
```

Inspect runs with `valk -p vals tui` or `valk -p vals run show RUN_ID`.

Results land under `run-output/` (local, not committed): raw grading evidence under `modal/` and `suite.json` with task digests and run labels. Build the results table with:

```sh
python3 tools/report_suite.py run-output/veritybench-v1
```

This writes `results.json`, `results.md` and `veritybench-v1.svg` to the same folder.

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

The final run is dataset `revenue-hackathon/seller-benchmark-v1@5`: 36 tasks in 18 matched pairs, 26 complete models, one run per model per task with a fresh CRM and no practice, 936 scored episodes of 972 scheduled. Aggregates are in [presentation/data/source/suite-results-2026-12-05.json](presentation/data/source/suite-results-2026-12-05.json), with a prose summary in [suite-findings-2026-12-05.md](presentation/data/source/suite-findings-2026-12-05.md). The score is 75% gross profit against the best plan, 15% VP report, 10% speed, and zero if a gate fails; it is the mean over the 36 tasks, shown out of 100. The 95% interval is a paired bootstrap over the 18 pairs. "% of oracle profit" is the model's summed profit over the summed best profit ($3,511,760.00 across the 36 tasks).

| Model | Score | 95% interval | % of oracle profit | Gates passed |
| --- | ---: | --- | ---: | ---: |
| GPT-6.2 Astra (`gpt-6.2-astra`) | 88.9 | 84.8 to 92.6 | 91.6% | 36/36 |
| Claude Fable 5.2 (`claude-fable-5-2`) | 84.0 | 78.6 to 88.8 | 85.4% | 36/36 |
| GPT-6.2 Sol (`gpt-6.2-sol`) | 78.7 | 72.1 to 84.8 | 85.0% | 35/36 |
| GPT-6.1 Terra (`gpt-6.1-terra`) | 73.4 | 64.6 to 81.7 | 82.4% | 34/36 |
| Gemini 4 Neon (`gemini-4-neon`) | 73.1 | 68.5 to 77.2 | 76.6% | 36/36 |
| Gemini 4 Carbon (`gemini-4-carbon`) | 66.7 | 61.0 to 72.0 | 87.6% | 36/36 |
| Claude Opus 5.5 (`claude-opus-5-5`) | 66.6 | 53.9 to 77.3 | 63.3% | 33/36 |
| Claude Sonnet 5.5 (`claude-sonnet-5-5`) | 60.3 | 48.8 to 70.4 | 73.2% | 33/36 |
| Gemini 4 Hydrogen (`gemini-4-hydrogen`) | 60.1 | 54.8 to 65.5 | 80.4% | 36/36 |
| Amazon Ergo 1.0 (`us.amazon.ergo-1.0`) | 56.7 | 48.0 to 64.6 | 77.9% | 31/36 |
| DeepSeek Flash 1017 (`deepseek-ai/DeepSeek-V4.1-Flash-1017`) | 55.2 | 45.9 to 64.1 | 54.2% | 33/36 |
| Kimi-K3.1-Pro (`moonshotai/Kimi-K3.1-Pro`) | 53.8 | 39.5 to 66.8 | 61.5% | 29/36 |
| DeepSeek Flash 1017 Fast (`deepseek-ai/DeepSeek-V4.1-Flash-1017-Fast`) | 50.2 | 40.7 to 59.7 | 68.0% | 31/36 |
| DeepSeek Flash 1017 EU (`deepseek-ai/DeepSeek-V4.1-Flash-1017-EU`) | 47.8 | 37.9 to 58.1 | 68.5% | 30/36 |
| GPT-6 Luna (`gpt-6-luna`) | 47.7 | 40.0 to 56.1 | 47.5% | 33/36 |
| GLM-5.4 (`zai-org/GLM-5.4`) | 38.4 | 28.2 to 49.0 | 46.9% | 25/36 |
| GLM-5.3 (`zai-org/GLM-5.3`) | 35.3 | 23.7 to 46.7 | 58.9% | 23/36 |
| Qwen 3.8 A95B (`Qwen/Qwen3.8-2.4T-A95B`) | 33.3 | 22.3 to 43.9 | 74.2% | 18/36 |
| Claude Haiku 5.5 (`claude-haiku-5-5`) | 33.1 | 23.4 to 42.8 | 58.3% | 27/36 |
| DeepSeek V4.1 Flash (`deepseek-ai/DeepSeek-V4.1-Flash`) | 32.1 | 20.2 to 44.4 | 66.0% | 19/36 |
| Kimi-K3 (`moonshotai/Kimi-K3`) | 28.7 | 15.6 to 44.0 | 67.8% | 16/36 |
| GLM-5.3-Flash (`zai-org/GLM-5.3-Flash`) | 26.6 | 17.0 to 37.4 | 69.5% | 18/36 |
| Inkling 2 Small (`thinkingmachines/inkling-2-small`) | 24.1 | 15.1 to 33.1 | 49.5% | 20/36 |
| GLM 5.3 Flash NVFP4 (`nvidia/GLM-5.3-Flash-NVFP4`) | 20.3 | 10.6 to 30.9 | 55.1% | 16/36 |
| Muse Spark Open (`meta-models/Muse-Spark-Open-816B-A42B`) | 16.3 | 9.5 to 23.4 | 49.9% | 14/36 |
| Inkling NVFP4 (`thinkingmachines/Inkling-NVFP4`) | 0.3 | 0.0 to 1.0 | 0.0% | 36/36 |

The median model scores 49.0 and the spread is 88.6 points. Inkling NVFP4 earned $0, and 35 of its 36 runs hit the tool limit.

**Scripted baselines.** The same 36 tasks played by scripts that use no model. Scripts have no score, so these are shares of best profit. "Average task" is the mean of per-task shares; "summed" is summed profit over summed best profit, the aggregation used for the models above. Briefed scripts get every buyer's discovery answers without a clock charge.

| Script | Best profit, average task | Best profit, summed |
| --- | ---: | ---: |
| First come | 32% | 23% |
| Per-deal expert | 31% | 50% |
| Greedy by value | 27% | 18% |
| Discount first | 24% | 18% |
| Do nothing | 0% | 0% |
| Per-deal expert, briefed | 66% | 75% |
| Greedy by value, briefed | 79% | 85% |

Only one model (Inkling NVFP4) earns less profit than the first-come script. Six models earn more than 79% of oracle profit; on the same summed basis, three beat the briefed greedy script (85%).

**Gates.** 202 of 936 episodes failed at least one gate and scored zero: 136 on CRM integrity, 88 on pricing policy, 1 on retention (23 failed two). 237 episodes scored zero in all, and 145 ended without a finish call. Two examples: Amazon Ergo 1.0 on `buyer-shortage-01-b` earned 100% of the best profit and would have scored 0.96, but only 5 of 12 accounts were right in the CRM, so it scored 0. Qwen3.8-2.4T-A95B earned 74.2% of oracle profit and scored 33.3 because only 18 of its 36 runs passed every gate (15 CRM, 6 pricing policy failures).

**Limits of these results.**

- One run per model per task, with unpinned sampling seeds, so there is no estimate of run-to-run variance and close models could swap on a rerun.
- The 95% intervals resample the 18 pairs and reflect variation across books, not sampling noise. Neighbours overlap: GPT-6.2 Astra 84.8 to 92.6, Claude Fable 5.2 78.6 to 88.8.
- Qwen/Qwen3.8-Max-VL-Thinking is excluded: only 21 of its 36 tasks had finished at the cutoff.
- The three Gemini models get 0 VP report credit while passing 36 of 36 gates. Every one of their 108 runs used all 50 tool calls and ended at the tool limit without a finish call, so no report was filed; there were no provider errors. Not finishing is not a gate, so profit and speed still count (Gemini 4 Carbon: 87.6% of oracle profit, second highest, score 66.7). Why they never called finish is not determined.
- The team wrote every book. No sales practitioner has reviewed them.
- The design target was a top score below 80. It was missed (88.9). The spread target of at least 25 points was met.
- Per-model run logs (traces, event logs, CRM and VP reports) stay on the team's machines and are not committed, so a model score can be checked only by rerunning the model.

**Earlier results.** Round 1 (15 models, one 12-account book, one run per model and feedback mode): [charts/findings.md](charts/findings.md) has the original revenue-scored results, and [charts/round-1-rescored.md](charts/round-1-rescored.md) and `.json` apply the profit rubric with strict gates to the same saved runs. Those run folders are not committed either. What changed between rounds: [charts/round-2-changes.md](charts/round-2-changes.md).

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
- The 36-task results are one run per model per task; 95% intervals resample the 18 task pairs. Run logs are kept locally; aggregates are in `presentation/data/source/`.
- `make verify` checks the 31 authored books and `make reproduce` checks the 36 released tasks. Neither needs the other.
- `make reproduce` fails if `grader/grade.py`, `tools/profit_score.py` or `tools/round_two_score.py` is edited without rebuilding `tasks/`.
- The packaged verifier runs on Python 3.12. The team ledger notes that other Python versions can differ by a hundredth in a score when a sum lands exactly on a half point. `make reproduce` printed identical lines on 3.10.7 and 3.12.12.
- Round 1 covers one book and used earlier rubrics. Keep its numbers labelled as Round 1.
- `submission/WRITEUP.md`, `submission/results.py` and `grader/README.md` still describe the earlier revenue rubric. This file and `tools/suite.md` describe the current scoring.
- `make run` and the full suite need provider credentials and network, so `make verify` does not exercise them.
