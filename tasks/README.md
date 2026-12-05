# VerityBench tasks

The 36 fictional sales books are organized into 18 pairs. Each variant changes one business fact. These folders carry the scenario and grader bytes used for `revenue-hackathon/seller-benchmark-v1@5`.

| Path | Purpose |
| --- | --- |
| `instruction.md` | Instructions presented to the seller |
| `task.toml` | Container, evaluator, and time settings |
| `environment/` | Scenario and container recipe. The seller harness exposes the CRM, catalog, and simulated buyer tools. |
| `solution/reference_trace.json` | Executable full-information profit reference |
| `tests/` | Independent verifier and expected gross-profit and revenue optima |

## Verify the reference solutions

From the repository root, run this with Python 3.10 or newer. It recomputes both optima and runs each reference through the normal seller and grader offline. Each reference reaches the best gross profit and files a complete VP report. The composite score also reflects deal timing.

```sh
make reproduce
```

## Run a model across the benchmark

Set up Docker and fill in the key you need using [`.env.example`](../.env.example). Run all 36 tasks with one model and your own provider account.

```sh
python3 tools/run_suite.py --tasks tasks --provider local --model gpt-6.2-sol --env-file .env --output run-output/gpt-6.2-sol
```

The runner writes the per-task evidence, summary JSON, and chart to the output directory. Fresh model calls can produce different actions. The [suite guide](../tools/suite.md) covers the full multi-provider lineup and live progress page.
