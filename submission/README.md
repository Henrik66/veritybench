# Submission

## Results table

```sh
valk run download RUN_ID_OUTCOME_ONLY --output ./run-output/outcome_only
valk run download RUN_ID_REASON       --output ./run-output/reason
python3 submission/results.py run-output/outcome_only run-output/reason --out submission/results
```

`results.py` finds every `run.json` under the given paths. That covers both the Valkyrie download layout (`<case_id>/agent_output/logs/revenue-benchmark/`) and plain run folders. It regrades every run locally with `grader/grade.py` and groups runs by `seller_model` and `feedback_mode` from `run.json`. It writes three files:

- `results.md` contains these tables:
  - **Summary per condition:** valid runs, mean gross profit, mean % of the best achievable profit, close rate, invalid orders, policy-violating quotes, unfinished runs, and rationale support when `judge.json` sits beside a run.
  - **Feedback comparison:** `reason` minus `outcome_only` in % of best, on the books both conditions ran. It gives the mean, a 95% bootstrap CI, wins, ties and losses, and an exact sign test. It's split by world when the new-world books are included.
  - **Per book:** the best possible profit, Arsh's `first_come` and `discount_first` baselines, and each condition's result.
  - **Paired variants:** whether the seller's set of signed deals changed when the best plan changed.
  - **Integrity problems:** runs that couldn't be graded, local grades that differ from the hosted verifier, and quotes where the grader and simulator disagree.
- `results.json` has the same data.
- `runs.csv` has one row per graded run.

Gross profit counts only valid signed orders, so a lost or invalid deal is worth $0.

```sh
python3 -m unittest submission.test_results -v
```

The tests feed Arsh's scripted sellers through the whole pipeline as two stand-in conditions. Every run must grade 1 with the simulator's exact profit.
