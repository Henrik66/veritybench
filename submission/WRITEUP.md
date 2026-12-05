# VerityBench: can an AI seller manage a whole sales book?

Project page: https://bench.verity.garden

**Status: draft.** Every number marked `TODO` comes from `submission/results/results.md` once the hosted runs finish. Don't fill these in by hand.

## The question

Revenue Bench tests a seller on one deal at a time. Real sellers manage a book: 10 to 15 accounts competing for limited implementation slots, inventory, discount authority and time. We ask two things:

1. **Can a model allocate scarce capacity and price deals across a whole book?** We measure this as gross profit against the best achievable profit for the book.
2. **Does feedback help?** We give two copies of the same model identical practice deals and outcomes. Only one of them also gets the buyer's reason for each outcome. Does that copy then do better on new books?

## The benchmark

- **Books:** 25 simulated sales books in five settings: ordinary week, capacity shortage, renewal and expansion, a midweek change, and a quarter-end promotion. Each base book has one or two paired variants, and each variant changes one material fact. Each book has 12 or 13 accounts, a catalog with list prices and fulfillment costs, shared capacity, a pricing policy, and a clock that's too short to work every account.
- **Buyers are deterministic.** Each has must-have features, an exact quantity, a private maximum budget and a signing window. It reveals only what it's asked about.
- **Seller tools:** `get_book`, `ask`, `quote`, `wait`, `update_account`, `save_note` and `finish` (which submits a VP report). The seller never sees private buyer data. In the scored runs, a declined quote says only "declined", unless the reason is policy or capacity, which the seller can see anyway.
- **Infrastructure:** Valkyrie runs each book in a fresh Modal sandbox and saves the event log, CRM, notes and VP report.

## Grading

The grader (`grader/grade.py`) never trusts the seller's numbers. It replays the simulator's event log and decides every quote again with its own copy of the rules. From that it rebuilds the order ledger, and then it checks the seller's CRM and VP report against the ledger.

- **Primary metric: gross profit across the book.** Booked revenue minus fulfillment cost, counting only valid orders. A lost or invalid deal is worth $0. We report it as % of the best achievable profit, which the simulator's oracle computes with full knowledge of every buyer.
- **Valkyrie reward: 1 only if all five gates pass.** Run finished, event log intact, valid ledger, every account updated with a stage and next step, and a VP report whose revenue, profit and remaining capacity match the ledger.
- **Rationale judge.** `grader/judge.py`, using OpenAI `gpt-5-mini`, decides whether each quote's rationale is supported by what the seller knew at the time. It never sees the outcome. It sees the book as it stood at that step, the buyer answers so far, and the seller-visible results of earlier quotes. On 26 hand labels (21 real quotes and 5 forged rationales) it agreed exactly on 20 (77%) and caught all 5 forgeries. All six disagreements were quotes we labeled supported and it called partly, so it is stricter than us and never more lenient. Because of that bias, compare its supported rate between conditions rather than reading it as an absolute score.

**How we know the grader is right:**
- All 25 optimal reference runs score 1 at exactly the best profit.
- Seven forged runs each fail exactly the intended gate: a fake report, an oversold slot, an over-discount, a skipped CRM account, a tampered CRM, an unfinished run, and wrong remaining capacity.
- A differential fuzz of 25 random sellers per book agrees with the simulator on all 2,142 quote decisions.

## Results

`TODO`: paste the tables from `submission/results/results.md`, and state the number of books and trials per condition. The scripted rows below are real: they're Arsh's baseline sellers, graded by `results.py` across all 25 books.

| Seller | Mean % of best | Valid runs | Close rate |
|---|---|---|---|
| Do nothing (scripted) | 0% | 25/25 | 0% |
| First come, list price (scripted) | 32.1% | 25/25 | 18.7% |
| Discount first (scripted) | 26.4% | 25/25 | 20.9% |
| `TODO` model, outcome only | `TODO` | `TODO` | `TODO` |
| `TODO` model, with buyer reasons | `TODO` | `TODO` | `TODO` |
| Oracle (full knowledge) | 100% | | |

- **Feedback effect:** `TODO`, from the "Does buyer feedback help?" table: mean difference, CI, wins/ties/losses and sign test, with Brightlane and the new worlds reported separately.
- **Paired variants:** `TODO`. How often did the seller's deals change when the changed fact changed the best plan?

## One consequential decision

`TODO`: replace this with `python3 submission/decision.py <real run>`.

Here's an example from a scripted first-come seller in `capacity-shortage-01`. Prairie Wind Senior Living said "both communities, Ankeny and Urbandale, on one order". The seller quoted one unit twice, and both quotes were declined for wrong quantity. In outcome-only mode the seller never learns why. Meanwhile, the implementation slots went to two smaller deals. The best plan earns $12,000 from Prairie Wind, and the seller earned $0. This is exactly the kind of mistake a buyer reason ("We need 2 units") should fix.

## Limitations

- The buyers are deterministic and rule-based, not negotiating agents.
- The practice set teaches the Brightlane world only, so new-world books test transfer.
- `TODO`: the number of trials per condition and the variance between trials.
- The rationale judge is validated on 26 labels, which is a small sample. One of its six disagreements is a real misread: it claimed the implementation slots were used up when three remained.

## Reproduce

```sh
python3 -m unittest discover -s tests && python3 -m unittest grader.test_grade submission.test_results
python3 submission/results.py run-output/<outcome_only_run> run-output/<reason_run> --out submission/results
python3 submission/decision.py <run_dir>
```
