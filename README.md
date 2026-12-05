# Verity Bench

Verity Bench is an evaluation in which an AI seller manages a whole sales book: 12 or 13 accounts that compete for limited capacity, discount authority and time. The buyers are deterministic, so every run can be replayed and every quote decided again by an independent grader. Each book has a known best plan, computed with full knowledge of every buyer, so a run is scored against what was actually achievable.

Landing page: https://bench.verity.garden · Write-up: [submission/WRITEUP.md](submission/WRITEUP.md) · Slides: [presentation/](presentation/README.md)

## Verify everything with one command

```sh
make verify        # or: python3 verify.py
```

Needs Python 3.10 or newer and nothing else: no packages, no API key, no network. It takes about 25 seconds and exits nonzero on any failure. Current output, with the timing column removed:

```
Unit tests          PASS  94 tests in 4 suites (49 + 25 + 9 + 11)
Books               PASS  31 scored books valid with no lint warnings, 4 seller companies, 12 or 13 accounts each, plus 2 fixture and practice books
Oracles             PASS  grader/oracles.json matches solve() for profit and for revenue on 33 books; the two best plans earn different profit on 6 scored books
Reference traces    PASS  31 of 31 scored reference traces replay to the best profit; fixture traces earn $2,000 and $3,500 (best)
Grader fixtures     PASS  40 fixture runs regraded: 33 honest runs pass every check, 7 forged runs each fail their intended check
Scripted baselines  PASS  31 books, mean share of best profit: do_nothing 0.0%, first_come 31.2%, discount_first 25.2%, per_deal_expert 40.8%, greedy_by_value 38.2%, per_deal_expert_briefed 79.0%, greedy_by_value_briefed 88.2%

PASS: 6 of 6 steps passed
```

Every number in this README comes from that output. `make help` lists the other targets.

## What is in the repo

| Path | Contents |
| --- | --- |
| `scenarios/` | The books, one folder each: `scenario.json`, a `reference_trace.json` that reaches the best profit, author notes. 31 scored books (25 in the Brightlane software world, 2 each in produce, heavy equipment and surplus lots), a two-account fixture and a practice set. Format and quote rules: [scenarios/README.md](scenarios/README.md). |
| `scenarios/_baselines/` | Scripted sellers that use no model (`make baselines`), and the single-deal against whole-book comparison in `GAP_REPORT.md`. |
| `scenarios/_generators/` | The scripts that write the generated books. |
| `agent/simulator/` | The deterministic simulator and the oracle (`solve`), standard library only. |
| `agent/seller/`, `agent/contract.yaml` | The model-driven seller and its hosted run contract. |
| `grader/` | The grader, the stored oracles and the rationale judge. [grader/README.md](grader/README.md). |
| `evaluation-fixtures/` | 40 saved runs with expected grades: 33 honest, 7 forged. |
| `submission/` | Results-table builder, decision card builder, write-up. |
| `presentation/` | Static slideshow and its data builder. |
| `tools/` | Task packaging and the local multi-provider model runner. |
| `tests/` | Simulator and book tests. |
| `verify.py`, `Makefile` | The one-command check and the other entry points (`make help`). |
| `revenue-benchmark-build-spec.md` | The build spec the team worked from. |
| `AGENTS.md` | Working rules for the team and its coding agents. |
| `LEDGER.md` | The team's append-only build log. |

## How a run is scored

The seller acts through seven tools (`get_book`, `ask`, `quote`, `wait`, `update_account`, `save_note`, `finish`). The simulator writes a trusted event log. The grader (`grader/grade.py`) does not import the simulator: it replays the log against the book with its own copy of the rules, rebuilds the order ledger, and checks the seller's CRM and VP report against it.

**Validity checks.** Five pass or fail checks, all reported in `audit.json`: `run_finished`, `event_log`, `valid_ledger`, `crm_coverage`, `vp_report_reconciled`.

**Score.** Runs from the current seller (run schema 2) get a score from 0.00 to 1.00. It is 0 unless `run_finished`, `event_log` and `valid_ledger` all pass. Otherwise it is the weighted sum below. Whether all five checks passed is reported separately as `validity_passed`.

| Component | Weight | Credit |
| --- | ---: | --- |
| Revenue | 60% | Valid booked revenue divided by the best achievable revenue for the book |
| VP report | 15% | Reconciled financials, verified account facts, a cited quote with an explanation |
| CRM | 10% | Share of accounts with a correct stage and a next step |
| Speed | 5% | How soon after a buyer was ready the deal signed |
| Retention | 5% | Share of buyers with a patience limit who stayed |
| Pricing policy | 5% | No quote that broke pricing policy |

Runs with schema 1, which includes every committed fixture run, keep the earlier binary reward: 1 only if all five checks pass.

**Two oracles.** `grader/oracles.json` stores, per book, the best achievable gross profit and the best achievable booked revenue. Both come from `solve()` under the same clock, capacity, policy and buyer rules. The score uses the revenue oracle. The audit also reports `pct_of_best`, which is valid gross profit against the profit oracle, and the baselines and reference traces are measured on profit.

**Rationale judge.** `grader/judge.py` (OpenAI `gpt-5-mini`, needs `OPENAI_API_KEY`) rates whether each quote's stated rationale was supported by what the seller knew at the time. It runs after the fact and does not change the score.

## Run a model

No run folders or regraded results table are committed yet. When they exist they will be in `submission/results/` (`results.md`, `results.json`, `runs.csv`). The first model scores (15 models on one book, one run per model and feedback mode) are on the results slides, taken from the team's findings export in `presentation/data/source/`. They cannot be regraded from this repo until the run folders are pushed.

Local runs call provider APIs directly from `tools/run_local_models.py`, then grade each run with the same grader:

```sh
make tasks                     # package the benchmark tasks into build/sales-books (offline)
make run MANIFEST=jobs.json BOOK=ordinary-week-01 ENV_FILE=.env BUDGET=5
```

which runs

```sh
python3 tools/run_local_models.py --env-file .env --manifest jobs.json \
  --task build/sales-books/ordinary-week-01 --output run-output/local/ordinary-week-01 --budget 5
```

- `ENV_FILE` holds the keys for the providers you use, as `NAME=value` lines: `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GOOGLE_API_KEY`, `AWS_BEARER_TOKEN_BEDROCK` (with optional `AWS_REGION`).
- `BUDGET` is a total spend limit in US dollars. The runner refuses a manifest whose job budgets add up to more.
- `MANIFEST` is a JSON list of jobs. No sample manifest is committed. The fields the runner reads are:

```json
[{"id": "MODEL_ID", "slug": "folder-name", "mode": "outcome_only", "budget": 1.0,
  "routes": [{"provider": "openai", "id": "MODEL_ID", "input_price": 0.0, "output_price": 0.0}]}]
```

`make tasks` runs `python3 tools/build_tasks.py --output build/sales-books`. Today that packages 26 tasks with no practice transcripts (a cold start): every base book and its `-b` variant, with `capacity-shortage-01` and `-b` replaced by generated deadline variants named `capacity-shortage-deadlines-01` and `-b`. Adding `--practice scenarios/practice-01` packages all 31 committed books with the practice transcripts instead.

`mode` is `outcome_only` or `reason`. It labels the run and, when the task was packaged with practice transcripts, selects which one the seller reads. `provider` is `openai`, `anthropic`, `google` or `bedrock`. Prices are US dollars per million tokens and are used only for the spend limit. Each run lands in `run-output/local/<book>/<slug>/<mode>/<provider>/` with its grade in `verifier/`.

Hosted runs go through Valkyrie (`valk run start`) with the contract in `agent/contract.yaml`. The command sequence is in section 6 of [revenue-benchmark-build-spec.md](revenue-benchmark-build-spec.md). The agent and dataset names for the current scoring are recorded in `LEDGER.md` and need access to the team's Valkyrie organization, so there is no make target for it.

## Rebuild results and slides

```sh
make results                   # regrades every run under run-output/ into submission/results/
python3 presentation/refresh.py   # rebuilds the slide data from the repo and the results
make slides                    # serves presentation/ on a free local port and prints the URL
```

`make results` calls `submission/results.py`, which finds every `run.json` under the folder, regrades it locally and writes the tables. Downloaded hosted runs (`valk run download RUN_ID --output run-output/<name>`) work the same way.

## Known limitations

- Buyers are deterministic and rule-based. They answer questions and accept or decline quotes; they do not negotiate.
- The score is 60% revenue, measured against a revenue oracle. On 6 of the 31 scored books the revenue-best plan earns less profit than the profit-best plan, so a profit-maximizing seller cannot reach full score there. The largest case is `heavy-equipment-01`. Read `pct_of_best` beside the score.
- The committed fixture runs are schema 1, so `make verify` regrades them on the validity checks and binary reward. The weighted score is covered by the grader's unit tests, not by a committed model run.
- No run folders are committed, so the model scores on the slides cannot be regraded from a clone. They cover one book with one run per model and feedback mode, so the variance between trials is not reported.
- The practice transcripts teach only the Brightlane world, so the six books in other worlds test transfer and should be reported separately.
- Buyer patience (a buyer leaving after repeated declines) is switched on for one account in each of 4 books only.
- The rationale judge was checked against 26 hand labels and agreed on 20. It is stricter than the labels, and one disagreement is a real misread of remaining capacity.
- `submission/WRITEUP.md` is a draft. It still describes 25 books and the earlier binary reward. `grader/README.md` and this file describe the current scoring.
- The team ledger notes that the packaged verifier runs on Python 3.12, and that earlier Python versions can differ by a hundredth in the weighted score when a sum lands exactly on a half point.
- `make run` and the hosted run need provider credentials and network, so `make verify` does not exercise them.
