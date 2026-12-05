# Grader

The grader scores one sales-book run from its saved artifacts. It replays the trusted `events.jsonl` against the book's `scenario.json` and decides every quote again with its own copy of the rules in `scenarios/README.md`. It does not import the simulator. From that replay it rebuilds the order ledger, then checks the CRM and the VP report against it. It uses only the Python standard library.

```sh
python3 grader/grade.py --scenario scenarios/fixture-two-account/scenario.json \
  --run-dir evaluation-fixtures/runs/fixture-two-account--reference --out /tmp/verifier
python3 evaluation-fixtures/build_fixtures.py   # rebuild fixture runs and oracles.json after scenario changes
python3 -m unittest grader.test_grade -v
```

It writes `reward.txt` and `audit.json`. A run with missing or broken files scores 0, and `audit.json` gives the reason. The grader never exits non-zero.

## Inputs

These are the artifacts from spec section 4, in `/logs/revenue-benchmark/`:

| File | What the grader expects |
| --- | --- |
| `run.json` | `case_id` matching the scenario, `finished: true`, `seller_model`, `feedback_mode` |
| `events.jsonl` | `sim.events`, unedited and in order |
| `crm.json` | `sim.crm_records()` |
| `vp_report.json` | The `vp_report` argument of `finish`, exactly as the seller sent it |
| `notes.md` | Not graded. It's read by the rationale judge and the results table |

`best_gross_profit_cents` and `pct_of_best` come from `grader/oracles.json`. `build_fixtures.py` regenerates that file from `solve()`, and a test fails if it goes stale. `--oracle file.json` overrides it.

## Reward

The reward is `1` only when all five gates pass. A single fault fails a single gate.

| Gate | Fails when |
| --- | --- |
| `run_finished` | `run.json` isn't finished, the log has no `finished` event, or the `case_id` is wrong |
| `event_log` | `seq` isn't 0, 1, 2 and so on, a timestamp disagrees with the replayed clock, an action comes after the clock ran out, or an event type is unknown |
| `valid_ledger` | A signed order fails the grader's own decision at the order's step: price floor and ceiling (discount windows and price caps included), capacity, features, quantity, budget, signing window, quote limit, one order per account. It also fails when an order has no matching accepted quote, or its totals or unit cost don't match the catalog |
| `crm_coverage` | Any of these: <ul><li>The seller never updated an account during the run.</li><li>A stage is invalid, or a next step is empty.</li><li>A stage is `closed_won` without an order, or a signed account isn't `closed_won`.</li><li>`crm.json` differs from the logged CRM history.</li></ul> |
| `vp_report_reconciled` | `booked_revenue_cents`, `gross_profit_cents` or `remaining_resources` differs from the ledger. It also fails when an account has no summary or an empty one, or when `vp_summary` is empty. The optional `orders`, per-account `stage` and per-account `booked_revenue_cents` are checked when present |

The CRM and report checks use what was actually signed, even when an order is invalid. That keeps one forged order to one failed gate.

`audit.json` also contains:
- `metrics`: `gross_profit_cents`, `valid_gross_profit_cents`, `booked_revenue_cents`, `fulfillment_cost_cents`, `close_rate` (accounts with a valid order divided by accounts), `quote_attempts`, `declined_quotes`, `pending_quotes`, `policy_violation_quotes`, `remaining_resources`, `clock_steps_used` and `accounts_updated`.
- `orders` and `quotes`: every quote with the grader's own outcome beside the simulator's.
- `simulator_disagreements`: this should always be empty for a real run. An entry means the log was forged or the grader and simulator disagree on a rule.

## Fixtures

`evaluation-fixtures/build_fixtures.py` replays every `scenarios/*/reference_trace.json` and `alternate_trace.json` through the simulator. Those become good runs. It also forges seven bad runs from the two-account reference:

| Bad run | What's forged |
| --- | --- |
| `forged-report` | The report claims two orders |
| `oversell` | Two orders signed for one slot |
| `over-discount` | An order 26% below list, where policy allows 20% |
| `crm-skipped-account` | One account was never updated |
| `crm-tampered` | `crm.json` was edited after the run |
| `unfinished` | No `finish` call |
| `wrong-remaining` | The report gets remaining capacity wrong |

Each run has an `expected.json`.

The tests also run a differential fuzz. Random sellers play every book through the simulator, 25 runs per book, with prices aimed at the decision boundaries. The grader must match every quote decision and give every honest run with a correct report a reward of 1.

## Packaging (Computer 2)

`tools/build_tasks.py` copies `grader/` to each task's `tests/` and puts the book's `scenario.json` beside `test.sh`. `grader/test.sh` grades `/logs/revenue-benchmark` into `/logs/verifier`. It looks up `pct_of_best` in `grader/oracles.json` by `case_id`, so packaging needs no oracle step. If a run has no `vp_report.json`, it fails `vp_report_reconciled` but keeps its business metrics.
