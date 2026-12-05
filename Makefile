# Verity Bench entry points. Everything except `run` is offline and needs only Python 3.10+.
PYTHON ?= python3
TASKS ?= build/sales-books
RUNS ?= run-output
MAX_OUTPUT_TOKENS ?= 1536

.PHONY: help verify reproduce test baselines tasks run results slides

help:
	@echo "make verify     run every offline check and print PASS or FAIL (about 25 seconds)"
	@echo "make reproduce  recompute the leaderboard from charts/veritybench-v1-replay.json.gz"
	@echo "                (offline; reports a missing bundle and exits 2 until it is published)"
	@echo "make test       unit test suites only"
	@echo "make baselines  scripted sellers against the best plan, per book"
	@echo "make tasks      package the 36 benchmark tasks in $(TASKS)"
	@echo "make run MANIFEST=tools/example-jobs.json BOOK=midweek-change-01 ENV_FILE=.env BUDGET=5"
	@echo "                run API models on one book (needs network and provider keys)"
	@echo "make results    rebuild submission/results from runs under $(RUNS)"
	@echo "make slides     serve presentation/ on a free local port"

verify:
	@$(PYTHON) verify.py

# Replays the released grading evidence. Separate from verify, which never needs the bundle.
reproduce:
	@$(PYTHON) tools/reproduce.py

test:
	$(PYTHON) -m unittest discover -s tests
	$(PYTHON) -m unittest grader.test_grade grader.test_judge
	$(PYTHON) -m unittest submission.test_results
	PYTHONPATH=agent $(PYTHON) -m unittest discover -s tools

baselines:
	@$(PYTHON) scenarios/_baselines/run_baselines.py

# tools/build_tasks.py refuses to write into a folder that already has files.
tasks:
	@if [ -d "$(TASKS)" ] && [ -n "$$(ls -A "$(TASKS)")" ]; then \
		echo "$(TASKS) already holds packaged tasks. Move it aside to rebuild."; \
	else $(PYTHON) tools/build_tasks.py --output "$(TASKS)"; fi

# A real model run. Reads provider keys from ENV_FILE (OPENAI_API_KEY, ANTHROPIC_API_KEY,
# GOOGLE_API_KEY, AWS_BEARER_TOKEN_BEDROCK, optional AWS_REGION). See README.md for the manifest.
run: tasks
	@test -n "$(MANIFEST)" || { echo "Set MANIFEST to a JSON job list (see README.md)."; exit 2; }
	@test -n "$(BOOK)" || { echo "Set BOOK to a case id, for example midweek-change-01."; exit 2; }
	@test -n "$(ENV_FILE)" || { echo "Set ENV_FILE to a file holding the provider keys."; exit 2; }
	@test -n "$(BUDGET)" || { echo "Set BUDGET to the total spend limit in US dollars."; exit 2; }
	@test -d "$(TASKS)/$(BOOK)" || { echo "No packaged task $(TASKS)/$(BOOK)."; exit 2; }
	$(PYTHON) tools/run_local_models.py --env-file "$(ENV_FILE)" --manifest "$(MANIFEST)" \
		--task "$(TASKS)/$(BOOK)" --output "$(RUNS)/local/$(BOOK)" --budget "$(BUDGET)" \
		--max-output-tokens "$(MAX_OUTPUT_TOKENS)"

results:
	@if [ -d "$(RUNS)" ]; then $(PYTHON) submission/results.py "$(RUNS)" --out submission/results; \
	else echo "No runs under $(RUNS) yet. Download or produce runs first (see README.md)."; fi

slides:
	@PORT=$$($(PYTHON) -c "import socket; s = socket.socket(); s.bind(('127.0.0.1', 0)); print(s.getsockname()[1])"); \
	echo "Slides: http://127.0.0.1:$$PORT/index.html  (Ctrl-C to stop)"; \
	$(PYTHON) -m http.server $$PORT --bind 127.0.0.1 -d presentation
