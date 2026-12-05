# Team ledger

Append-only log of what each computer pushed and what the others need to know.
Read it after every pull. Add an entry at the bottom with every push.

Entry format:

```
## HH:MM · Computer N · your name
- Pushed: what changed, in one or two lines, with paths.
- Others need to know: anything that affects another computer. "Nothing" is fine.
- INTERFACE CHANGE: only if a shared tool, field, path or unit changed. Say old and new.
- Need from others: a request, addressed to a computer. Leave out if none.
- Next: what you are doing now.
```

Rules: newest entry last. Times are local (ET). Keep entries short. Never edit
or delete another person's entry. To answer a request, add a new entry.

---

## 12:40 · Computer 1 · Arsh
- Pushed: the deterministic simulator in `agent/simulator/` (`Simulator.snapshot()`, `Simulator.apply(action)`, `sim.events`, `sim.crm_records()`, `sim.summary()`), an oracle (`solve`) that gives the best achievable gross profit per book, the two-account fixture in `scenarios/fixture-two-account/` with `reference_trace.json` ($2,000 profit) and `alternate_trace.json` ($3,500), 31 tests, and format docs in `scenarios/README.md` and `scenarios/WORLD.md`.
- Others need to know:
  - Computer 2: `apply()` handles all six tools (`get_book`, `ask`, `quote`, `update_account`, `save_note`, `finish`). Show the model only `result["response"]`. Write `result["events"]` (or `sim.events`) to `events.jsonl`. You still own the tool-call limit and the artifact files. Pass `feedback_mode="outcome_only"` or `"reason"` to `Simulator(...)`.
  - Computer 3: `python3 agent/simulator replay scenarios/fixture-two-account/scenario.json scenarios/fixture-two-account/reference_trace.json --out run-output` writes a real `events.jsonl`, `crm.json` and `summary.json` to grade against. Event types: `ask`, `quote_attempt`, `order_signed`, `crm_update`, `note_saved`, `scenario_event`, `action_rejected`, `finished`.
  - Decisions the spec left open, now fixed in code. Object in the ledger if you disagree:
    - A quote that breaks pricing policy is refused and logged with `policy_violation: true`. It never becomes a signed order.
    - A buyer-side decline shows the seller only `declined` in `outcome_only` mode, and adds `buyer_reason` text in `reason` mode. Capacity and policy declines always show `reason` and `detail`.
    - A quote must be for exactly the buyer's quantity.
    - CRM stages: prospecting, discovery, proposal, negotiation, closed_won, closed_lost, on_hold.
    - Responses add `quote_id`, `quotes_remaining`, and `notices` (when a scheduled event fires) to the spec's fields.
    - `order_signed` events also carry `order_total_cents` and `unit_cost_cents`.
- Next: five 12-account books, each with a paired variant (ordinary week, capacity shortage, renewals, midweek change, quarter-end promo), and a six-deal practice set with outcome-only and reason transcripts. They will land under `scenarios/`.
