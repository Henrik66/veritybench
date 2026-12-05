# Rerun VerityBench

The [public task folders](../tasks/README.md) contain the benchmark instructions, environments, reference solutions, and deterministic graders. Validate both oracles and replay all 36 reference solutions with Python 3.10 or newer and no provider credentials.

```sh
python3 tools/release_tasks.py
```

Run one published model across all 36 tasks using your own provider credentials and Docker. This command uses the public `tasks/` folders directly.

```sh
python3 tools/run_suite.py --tasks tasks --provider local --model gpt-6.2-sol \
  --env-file .env --output run-output/gpt-6.2-sol
```

## Run the full VerityBench suite live

The main dataset is `revenue-hackathon/seller-benchmark-v1@5`. It contains 36 cold-start tasks in 18 pairs, including the ten expansion tasks. Every route starts with the CRM and catalog and uses the same profit rubric. The included model manifest pins the hosted agent release and dataset digest.

Prepare Docker and a local `.env` using the example at the repository root. For hosted trials, select the team organization in the `vals` Valkyrie profile and use the active Modal workspace. The team’s existing shared endpoints and Valkyrie model secret are listed by name in the manifest and runner settings.

```sh
python3 tools/run_suite.py --build --env-file .env --output run-output/veritybench-v1
```

Add `--dry-run` to check the local task bundle and hosted revision without starting any episodes. Live model calls can make different decisions across attempts.

The runner starts 12 model routes in Docker and 15 through Valkyrie on Modal. It saves raw grading evidence under `local/` and `modal/`, plus `suite.json` with the local checksums, hosted task digests and source revision. Each hosted model has a stable run label. Reusing the same output folder and label resumes collection and skips previously scored local episodes. For a distinct sweep, use a new output folder and `--label`. `--provider local` and `--provider modal` run independent halves of the same plan. `--retry-local-errors` reruns local infrastructure failures and retains their prior artifacts.

When the hosted run has finished, `--provider modal --retry-modal-errors` retries episodes that failed with a transient provider response. The runner saves their original artifacts and retries each eligible episode once.

Docker runs the simulator while the model providers handle inference. The local scheduler reserves episode workers for each provider and limits the number of simultaneous API calls per provider. `--local-workers` sets the total episode workers and `--provider-concurrency` sets the API call limit. Increase these together if your provider quotas allow. `--modal-concurrency` sets the number of active tasks in each hosted run.

Open the live progress page in another terminal.

```sh
python3 tools/suite_progress.py --tasks build/benchmark-suite-v1 \
  --output run-output/veritybench-v1 --port 8765
```

The dashboard at `http://127.0.0.1:8765/` refreshes every five seconds. The complete report consists of `results.json`, `results.md`, and `veritybench-v1.svg` in the output folder. To refresh these files from the saved runs, use `python3 tools/report_suite.py run-output/veritybench-v1`.

Model means use all 36 tasks with equal weights. Each task has one rollout. Incomplete model coverage is visible alongside the results. Complete models get uncertainty intervals by resampling the 18 scenario pairs.

## Proprietary model reruns in Valkyrie

The `veritybench-native-seller` agent uses the same OpenAI Responses, Anthropic Messages, Gemini, and Bedrock adapters as the Docker seller. The hosted run references one Valkyrie secret for its selected API. The published dataset, task hashes, simulator, and grading still come from the original 36-task suite.

The output folder records the four one-task connection checks, the full suite configuration, and all twelve run IDs. Resume collecting the existing runs with the original organization selected in the `vals` profile.

```sh
python3.12 tools/run_proprietary_hosted.py --env-file ../.env \
  --output run-output/veritybench-proprietary-valkyrie
```

The local environment file supplies the Bedrock region during initialization. Each run reads its credential from its Valkyrie organization secret. Open the run browser with `valk -p vals tui`, or pass any recorded ID to `valk -p vals run show RUN_ID`.
