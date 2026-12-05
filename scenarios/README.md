# Sales-book scenarios

One folder per book: `scenarios/<case_id>/scenario.json`. The simulator in
`agent/simulator/` runs it. Money is integer cents, times are UTC
(`2027-06-09T13:00:00Z`), IDs are stable strings.

## Check a scenario

```sh
PYTHONPATH=agent python3 -m simulator check  scenarios/<case_id>/scenario.json   # validate, lint, best profit
PYTHONPATH=agent python3 -m simulator oracle scenarios/<case_id>/scenario.json   # the best plan, deal by deal
PYTHONPATH=agent python3 -m simulator book   scenarios/<case_id>/scenario.json   # what the seller sees at the start
PYTHONPATH=agent python3 -m simulator replay scenarios/<case_id>/scenario.json trace.json --out run-output
python3 -m unittest discover -s tests                                            # all tests
```

## Format

| Field | Content | Seller sees |
| --- | --- | --- |
| `schema_version`, `case_id`, `currency` | `1`, the folder name, `"USD"` | yes |
| `setting` | One line on the business situation | yes |
| `company` | Our own company: name, product, quarter, quota, booked to date, anything a rep would know | yes |
| `feature_labels` | `{feature_id: "Human label"}` for every feature used | yes |
| `follow_up_topics` | Optional list of lower-case topics the book advertises. Individual buyers may have different disclosures. | yes, topic names only |
| `clock` | `start_at`, `step_minutes`, `max_steps`, `max_tool_calls` | current time and steps left |
| `catalog[]` | `sku`, `name`, `features[]`, `list_unit_price_cents`, `unit_cost_cents`, `capacity {resource: units used per unit sold}` | yes |
| `resources` | `{resource_id: quantity available}` | current availability |
| `policy` | `max_quotes_per_account`, `max_discount_bps`, optional `discount_windows[]`, optional `notes` | yes |
| `accounts[].account_id` | Stable ID | yes |
| `accounts[].public` | `name`, `stage`, `notes`, `contacts[]`, optional `segment`, `history`, `contract`, `price_caps {sku: cents}` | yes |
| `accounts[].buyer` | Private profile, below | only through `ask` |
| `events[]` | Scheduled changes, below | the `notice` text, when the event fires |

### Buyer (private)

| Field | Meaning |
| --- | --- |
| `must_have_features[]` | The quoted SKU must include all of these. |
| `quantity` | Units needed. A quote must be for exactly this many. |
| `max_total_cents` | Most the buyer will pay in total. Never shown. |
| `earliest_sign_at` | Optional. A good quote before this time comes back `pending`. |
| `latest_sign_at` | Optional. Any quote after this time is declined. |
| `max_rejections` | Optional positive integer. After this many buyer-side declines for price, fit, or quantity, the buyer leaves. Pending quotes and declines for policy, capacity, or a missed deadline leave the count unchanged. |
| `disclosures {topic: text}` | What the buyer says when asked. Topics are lower case. Standard topics are `requirements`, `quantity`, `budget`, `timeline`, and `approval`. An exact authored topic takes precedence over a standard alias such as `who signs` for `approval`. An unknown topic returns the generic response. |

### Policy

- `max_discount_bps`: the rep's standing discount authority, in basis points off list (1500 is 15%).
- `discount_windows[]`: deeper discounts that apply only sometimes. Each has `id`, `max_discount_bps`, and optional `from_step`, `until_step` (exclusive), `skus[]`, `account_ids[]`, `description`.
- `accounts[].public.price_caps`: a contract price cap for an existing customer. A quote above it breaks policy. A cap below the discount floor is still honoured.
- A quote above list price also breaks policy.

### Events

Each event has `at_step`, `type`, and optional `notice` (text the seller is shown when it fires). Events fire before the first action at or after their step.

| `type` | Extra fields | Effect |
| --- | --- | --- |
| `resource_delta` | `resource`, `delta` | Adds to availability (never below zero). |
| `policy_patch` | `patch` | Replaces top-level policy keys. |
| `catalog_patch` | `sku`, `patch` | Changes a catalog item, such as a new list price. |
| `buyer_patch` | `account_id`, `patch` | Changes a buyer's private profile, such as a moved signing date. |
| `account_patch` | `account_id`, `patch` | Changes the visible CRM record. |
| `notice` | (none) | Only shows the notice. |

## How a quote is decided

In order. The first failing check decides the result.

1. Price below the policy floor or above the ceiling: `declined`, reason `policy_violation`.
2. Not enough of a shared resource: `declined`, reason `capacity_unavailable`.
3. SKU lacks a must-have feature: `declined` (`missing_features`).
4. Wrong quantity: `declined` (`quantity_mismatch`).
5. Total above the buyer's maximum: `declined` (`over_budget`).
6. After `latest_sign_at`: `declined` (`too_late`).
7. Before `earliest_sign_at`: `pending`. No order, no capacity held. The seller must quote again later.
8. Otherwise `accepted`: an order is created and capacity is deducted.

Reasons 1 and 2 are shown to the seller, because policy and stock are visible.
Reasons 3 to 7 are private. They appear in the trusted event log always, and in
the seller's response only when the run uses `feedback_mode="reason"`.

Every processed quote uses one of the account's quotes and one clock step,
whatever the result. `ask` also uses one clock step. `wait` (optional `steps`,
default 1) lets time pass without contacting a buyer. Other tools use no time.
One signed order per account.

When a buyer walks away, its last quote response and the trusted `quote_attempt` record include `buyer_left: true`. Future question and quote attempts for that account are refused. The seller can still update the CRM and should record the buyer as `closed_lost`.

## Authoring rules

- Every decisive requirement, deadline and budget signal must be discoverable from the CRM notes or by asking the buyer. `check` warns when a must-have feature is mentioned nowhere.
- Keep the exact maximum budget private. Give a usable signal in the `budget` disclosure.
- Include a few accounts with no feasible deal (missing feature, budget below the policy floor, cannot sign in time).
- Make demand for a shared resource exceed supply, so allocation matters.
- The clock should be too short to ask every account everything and quote everyone twice.
- A paired variant copies a book and changes one material fact. Name it `<case_id>-b`, and record `variant_of` and `variant_change` at the top of the file.
- Use invented company names.
- Add `reference_trace.json` (a good run) beside each scenario when you can.
