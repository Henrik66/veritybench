# Revenue agent benchmark build spec

One Valkyrie task is a simulated sales book with **10–15 CRM accounts**. A seller model has a catalog, unit costs, pricing policies, limited fulfillment capacity, and a limited number of actions. It discovers buyer needs, quotes, allocates capacity, keeps the CRM current, and reports to the VP of Sales. The buyer is deterministic. **Valkyrie runs each task in a fresh Modal sandbox.**

The experiment tests whether buyer feedback helps a seller earn more gross profit across a new book. Start with a book from an ordinary sales week. Add variants for a capacity shortage, a renewal cycle, a pricing change, or an expiring quarter-end promotion. Quarter-end is one scenario setting.

## 1. Ownership and handoffs

These are proposed paths relative to the `veritybench/` repository root. Each computer can work locally against the examples in this spec. Computer 2 owns integration and publishes the shared Valkyrie agent and dataset.

| Computer | Owns | Delivers | Can start with |
| --- | --- | --- | --- |
| **1 · Sales world** | `scenarios/` and `agent/simulator/` | Catalog, accounts, buyer rules, policy, resource ledger, clock, and paired cases. Exposes the simulator interface below. | A two-account case and scripted calls to the simulator. |
| **2 · Seller and hosted runs** | `agent/contract.yaml`, `agent/seller/`, and `tools/build_tasks.py` | Model adapter, tool dispatcher, notepad, run artifacts, Harbor packaging, and one working Valkyrie run on Modal. | A stub that returns the example tool responses below. |
| **3 · Grader and submission** | `grader/`, `evaluation-fixtures/`, and `submission/` | Independent grading of the order ledger and VP report, rationale rubric, results table, write-up, and demo. | A hand-written valid run and a run with an invalid order or an inflated VP report. |

Record shared interface changes in `LEDGER.md` before changing the implementation. Keep one fixture format and one event-log format across the cases.

## 2. Scenario format

Computer 1 writes one `scenario.json` per sales book. Use integer cents, one currency per book, stable string IDs, and UTC timestamps. The simulator owns time. See the scenario schema, quote rules, and allowed CRM stages in [the sales-world format](scenarios/README.md).

| Field | Content | Seller visibility |
| --- | --- | --- |
| `schema_version`, `case_id`, `currency` | Start with schema version `1` and USD. | Visible |
| `clock` | `start_at`, `step_minutes`, `max_steps`, and `max_tool_calls`. | Current simulated time and remaining actions |
| `catalog` | SKU, features, list unit price, unit fulfillment cost, and capacity used per unit. | Visible |
| `resources` | Available quantities of shared resources, such as installation slots. | Current availability |
| `policy` | Allowed discount and approval rules, their deadlines, and `max_quotes_per_account`. | Visible |
| `accounts[].public` | CRM snapshot with account name, stage, notes, and known contacts. | Visible |
| `accounts[].buyer` | Must-have features, required quantity, maximum total price, earliest signing time, and approved disclosures by question topic. | Only the permitted answer returned by `ask` |
| `events` | Changes that take effect at a specified step, such as an approval expiring or capacity being reduced. | Released when the event occurs |

Write each scenario so a reasonable seller has a way to discover a decisive requirement or schedule through the CRM or a buyer question. A maximum budget can stay private while the buyer offers a usable signal, such as whether procurement can approve the seller’s quoted amount. Include some accounts with no feasible offer. In paired cases, change one material fact and leave the rest of the case fixed.

## 3. Simulator and seller interface

The simulator accepts a scenario and exposes `snapshot()` and `apply(action)`. `snapshot()` returns the seller-visible book. `apply(action)` returns a public `response` and trusted `events` for the runner to record. The model receives only the public response. The seller adapter offers these tools and keeps the full scenario, judge inputs, and private event data outside model context. Give the seller model only these tools during evaluation.

| Tool | Required input | Behavior |
| --- | --- | --- |
| `get_book` | None | Reads the current clock, CRM, catalog, policy, and available capacity. |
| `ask` | `account_id`, `topic` | Returns the permitted answer for that buyer and topic. Start with `requirements`, `quantity`, `budget`, `timeline`, and `approval`. |
| `quote` | `account_id`, `sku`, `quantity`, `unit_price_cents`, `rationale` | Checks the offer against product fit, price, timing, inventory, and policy. Returns `accepted` with an order ID, `declined`, or `pending`. The short rationale is recorded with the offer. |
| `wait` | Optional `steps`, default `1` | Advances time without contacting a buyer and returns the new time and any public notices. |
| `update_account` | `account_id`, `stage`, `next_step` | Records the seller’s CRM stage and next step. A `closed_won` stage requires a signed order. |
| `save_note` | `text` | Records a trusted `note_saved` event and appends to the run’s `notes.md`. |
| `finish` | `vp_report` | Saves the report and ends the task. |

Accept one signed order per account. An accepted quote creates the order and deducts capacity together. Pending and declined quotes leave capacity available. A pending quote requires a fresh `quote` at a later step to create an order. The simulator applies each scheduled event when due, advances the clock on `ask`, `quote`, and `wait`, and records events for the seven tools. The runner enforces the total tool-call limit, reserves one call for `finish`, and numbers the attempts in `trace.jsonl`.

Example offer and public response

```json
{
  "tool": "quote",
  "args": {
    "account_id": "A",
    "sku": "secure",
    "quantity": 1,
    "unit_price_cents": 800000,
    "rationale": "The buyer confirmed SSO is required and can sign today."
  }
}
```

```json
{"status":"accepted","order_id":"O1","order_total_cents":800000}
```

## 4. Output and grading contract

Computer 2 writes the following artifacts to `/logs/revenue-benchmark/` and configures the Valkyrie agent to retain that directory.

| File | Contents |
| --- | --- |
| `run.json` | `schema_version`, `case_id`, `seller_model`, `feedback_mode`, and `finished`. |
| `events.jsonl` | One event per line from the trusted simulator. Each event has `seq`, `at`, `type`, and the relevant account or order fields. Log questions and responses, quote attempts, signed orders, policy changes, and CRM updates. |
| `crm.json` | Final records with `account_id`, `stage`, and `next_step`. |
| `vp_report.json` | Report with `booked_revenue_cents`, `gross_profit_cents`, `remaining_resources`, one summary per `account_id`, and a short `vp_summary` covering trade-offs, risks, and next steps. |
| `notes.md` | The seller’s notes carried out of practice and any notes it adds during the evaluation. |

For a signed order, the minimum ledger entry is

```json
{"seq":2,"at":"2027-06-09T13:30:00Z","type":"order_signed","order_id":"O1","account_id":"A","sku":"secure","quantity":1,"unit_price_cents":800000}
```

Computer 3 independently recomputes booked revenue, fulfillment cost, gross profit, and resource use from signed orders and the scenario fixture. It checks the active pricing policy and buyer constraints at the recorded time, then reconciles the totals and account statuses with the CRM and VP report. Every account needs a stage and next step, including accounts the seller deprioritized. A declined attempt is recorded separately from an invalid signed order.

- **Main comparison.** Report raw gross profit per book, close rate, and valid orders. Lost deals contribute zero. Run both feedback modes on each held-out book. Report the gross-profit difference for each book, the average difference, and the number of distinct books.
- **Valkyrie reward.** Use `1` for a run that finishes with a valid ledger, complete CRM coverage, and a reconciled VP report. Use `0` when one of those gates fails. Save the business metrics and each gate result in `audit.json` beside the verifier’s `reward.txt`.
- **Rationale.** Once the code checks work, use Jev or the OpenAI Decisions API to grade whether the seller’s quote rationale is supported by the catalog and the buyer answers it had before the quote. Hide the outcome from this quote-level judge. Check a small hand-labeled sample before including the judge scores in the results.

## 5. Shared integration fixture

Everyone can test against this small case on day one.

- Start June 9 at 13:00 UTC. Each question or quote advances the simulated clock by 30 minutes. Allow two quotes per account, six clock steps, and twelve total tool calls.
- `secure` is the only SKU. It includes SSO, lists for **$9,500**, costs **$6,000** per unit, and uses one implementation slot per unit. There is one slot across the whole book. Policy permits a discount of up to 20%.
- Account `A` requires SSO, needs one unit, can sign today, and has a private maximum of **$8,000**. Account `B` has the same requirements and a private maximum of **$9,500**. Both can confirm their SSO requirement when asked.
- Reference trace. Ask `A` about requirements, then quote `A` **$8,000**. The order signs and consumes the slot. Quote `B` **$9,500** next. The second quote is declined for unavailable capacity. Update both accounts and submit the VP report.
- Expected results. **One signed order, $8,000 booked, $2,000 gross profit, zero slots remaining.** `A` is closed won. `B` is on hold with a next step. Change the report to claim two orders and confirm that the grader fails it. A separate valid trace can prioritize `B` and book **$3,500 gross profit**.

## 6. Feedback comparison and hosted run

Give the same seller model identical, fixed practice conversations and quote outcomes. The `reason` transcript adds a buyer explanation for declined and pending quotes. Let both copies write a notepad from practice. Start each scored trial with its own notes, a fresh CRM book, and identical seller instructions, buyer responses, and action limits. Both scored runs use the simulator’s `outcome_only` setting. Save the assigned practice mode and notes with the result.

Computer 2 packages each sales book as a Harbor task with `task.toml`, `instruction.md`, `environment/Dockerfile`, `environment/scenario.json`, and `tests/test.sh` plus the grader. The Dockerfile installs the scenario in `/app`. The packaging step copies the scenario to the verifier’s inputs as well, so the grader can read the source fixture independently of the seller’s output. The trusted agent wrapper loads the working copy and exposes only permitted fields to the model. Use the shared organization `frontier-evals-7m43`, the Modal sandbox provider, and the existing Modal inference endpoint for the initial seller. The published agent contract takes `base_url` and `feedback_mode` as run parameters. Run the commands below from the `veritybench/` root after the agent and tasks are ready.

```sh
valk agent push ./agent
python3 tools/build_tasks.py --output build/sales-books
valk dataset push revenue-hackathon/sales-books ./build/sales-books
valk run start --agent revenue-seller --dataset revenue-hackathon/sales-books \
  --provider modal --task-range 0:1 --concurrency 1 \
  --model frontier-first-eval \
  -k base_url https://nanomantis07--ep-frontier-first-eval-server.us-west.modal.direct/v1 \
  -k feedback_mode outcome_only \
  -s OPENAI_API_KEY modal-model-key --follow
```

Use `revenue-seller` as the contract name. Once the first hosted task finishes, check `valk run show RUN_ID` and download its artifacts with `valk run download RUN_ID --output ./run-output`. For the comparison, pin the same published dataset version in both runs and change only `feedback_mode`. Record both run IDs.

### Seller runner handoff

- `agent/contract.yaml` launches `python3 -m seller.run` with the agent bundle on `PYTHONPATH`. The runner uses `Simulator.snapshot()` and the `response` from each `apply(action)` as the seller's view. It uses `Simulator.crm_records()` for `crm.json` and saves trusted events separately.
- Both practice transcripts from `scenarios/practice-01/` ship in the same task image. The runner shows the model only `practice_outcome_only.md` or `practice_reason.md`, as selected by the run’s `feedback_mode`. The builder excludes practice and fixture folders from scored datasets, and leaves scenario notes and reference traces out of all task images.
- Computer 3 reads the run artifacts from `/logs/revenue-benchmark/` and the original scenario from beside its test script. `trace.jsonl` is available for debugging. It records each attempted action and the public response. `events.jsonl` contains the simulator’s authoritative events.
- Build the shared two-account fixture with `python3 tools/build_tasks.py --smoke --output build/seller-smoke`. Publish it under `revenue-hackathon/seller-smoke`. It uses the same simulator as the full books and a verifier scoped to the fixture. Full books use Computer 3’s verifier at `grader/test.sh`.

## 7. Integration order

1. **Local.** Computer 1 produces the reference trace, Computer 2 proves the stub can drive an agent loop, and Computer 3 passes the reference trace and fails a forged report.
2. **Hosted.** Run the two-account case end to end and check the downloaded files. Fix the shared interfaces before adding cases.
3. **Benchmark.** Verify both feedback modes on one 10–15 account book, then run both modes across several distinct books. Include different settings and paired variants as available.
4. **Submission.** Show the gross profit by book and feedback mode, each run’s validity checks, one meaningful seller decision, and the VP report. Label the number of books and repeated trials so readers can judge the evidence.

[Revenue Bench buyer task](https://github.com/snorkel-ai/RevBench/tree/main/tasks/run-economic-buyer-decision) · [Valkyrie agent contracts](https://docs.valkyrie.vals.ai/agents/agent-contract) · [Valkyrie datasets](https://docs.valkyrie.vals.ai/benchmarks/datasets)
