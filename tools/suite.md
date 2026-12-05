# Run the full VerityBench suite

The main dataset is `revenue-hackathon/seller-benchmark-v1@5`. It contains 36 cold-start tasks in 18 pairs, including the ten expansion tasks. Every route starts with the CRM and catalog and uses the same profit rubric. The included model manifest pins the hosted agent release and dataset digest.

Prepare Docker and a local `.env` using the example at the repository root. For hosted trials, select the team organization in the `vals` Valkyrie profile and use the active Modal workspace. The team’s existing shared endpoints and Valkyrie model secret are listed by name in the manifest and runner settings.

```sh
python3 tools/build_tasks.py --output build/benchmark-suite-v1
python3 tools/run_suite.py --tasks build/benchmark-suite-v1 \
  --env-file .env --output run-output/veritybench-v1 --dry-run
python3 tools/run_suite.py --tasks build/benchmark-suite-v1 \
  --env-file .env --output run-output/veritybench-v1
```

The runner starts 12 model routes in Docker and 15 through Valkyrie on Modal. It saves raw grading evidence under `local/` and `modal/`, plus `suite.json` with the local checksums, hosted task digests and source revision. Each hosted model has a stable run label. Reusing the same output folder and label resumes collection and skips previously scored local episodes. For a distinct sweep, use a new output folder and `--label`. `--provider local` and `--provider modal` run independent halves of the same plan. `--retry-local-errors` reruns local infrastructure failures and retains their prior artifacts.

When the hosted run has finished, `--provider modal --retry-modal-errors` retries episodes that failed with a transient provider response. The runner saves their original artifacts and retries each eligible episode once.

Open the live progress page in another terminal.

```sh
python3 tools/suite_progress.py --tasks build/benchmark-suite-v1 \
  --output run-output/veritybench-v1 --port 8765
```

The dashboard at `http://127.0.0.1:8765/` refreshes every five seconds. The complete report consists of `results.json`, `results.md`, and `veritybench-v1.svg` in the output folder. To refresh these files from the saved runs, use `python3 tools/report_suite.py run-output/veritybench-v1`.

Model means use all 36 tasks with equal weights. Each task has one rollout. Incomplete model coverage is visible alongside the results. Complete models get uncertainty intervals by resampling the 18 scenario pairs.
