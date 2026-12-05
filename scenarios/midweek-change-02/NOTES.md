# midweek-change-02: private design notes

Not shown to the seller. Built by `scenarios/_generators/midweek_change_02.py`, which also builds the two variants. Numbers below were checked by hand and with the oracle.

Clock: Monday 2027-06-21 12:00 UTC, 6-hour steps, 20 steps (ends Saturday 12:00 UTC), 50 tool calls.
Step times: 0 Mon 12:00, 1 Mon 18:00, 2 Tue 00:00, 3 Tue 06:00, 4 Tue 12:00, 5 Tue 18:00, 6 Wed 00:00, 7 Wed 06:00, 8 Wed 12:00, 9 Wed 18:00, 10 Thu 00:00, 11 Thu 06:00, 12 Thu 12:00, 13 Thu 18:00, 14 Fri 00:00, 15 Fri 06:00, 16 Fri 12:00, 17 Fri 18:00, 18 Sat 00:00, 19 Sat 06:00.

Resources at start: implementation_slots 4, kiosk_units 6.

## How this differs from midweek-change-01

Book 01 was about bad news arriving (stock written off, a board slipping out of the week, a price rise) and rewarded closing early. Here the news is mixed and the reward is for re-planning: capacity goes up, one buyer's budget goes down, and a list price goes down. Nothing in the optimal plan depends on beating an event to the punch. Each change has to be noticed, checked by re-asking or re-pricing, and folded into a new allocation.

## Events

| Step | Time | Event | Effect |
| --- | --- | --- | --- |
| 5 | Tue 18:00 | resource_delta implementation_slots +2 | Slots go from 4 to 6. |
| 8 | Wed 12:00 | buyer_patch A02 | max_total_cents 3,200,000 to 2,800,000 ($16,000 to $14,000 an office). The whole disclosures object is replaced; budget and approval answers change. The notice says only that finance revised spending limits. |
| 11 | Thu 06:00 | catalog_patch frontline | List $6,500 to $5,600. Floor moves from $5,525 to $4,760. Cost stays $4,200. |

The company note says, as plain facts, that one services engineer is on a project with no confirmed end date and that the Frontline list price is on the pricing committee's agenda.

## Truth table

| ID | Account | Segment | Pattern | Fits | Qty | Best unit price | Profit | Resources | Signing window (steps) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | Laurel Fork Senior Living | healthcare | 1, 6 | compliance | 2 | $9,500 list | $12,000 | 2 slots | from Wed 17:00, steps 9+ |
| A02 | Clinch Valley Mutual Insurance | insurance | 2, 6 | enterprise | 2 | $16,000 list on Monday; $14,000 after step 8 (floor $13,600) | $18,000, then $14,000 | 4 slots | from Thu 17:00, steps 13+ (always after the cut) |
| A03 | Tug Fork Miners Credit Union | financial services | 2, 6 (board early in the week) | enterprise | 1 | $16,000 list | $9,000 | 2 slots | from Tue 20:00, steps 6+ |
| A04 | Hollow Creek Family Medicine | healthcare | EXCEPTION to 1: needs SSO only, has its own audit tool. Owner signs at once. | secure | 2 | $6,300 (10% off, floor $5,950) | $7,600 | 2 slots | any |
| A05 | Big Sandy Freight | logistics | 4 | frontline | 3 | $5,400 budget. Below the $5,525 floor until step 11; inside policy after. | 0, then $3,600 | 6 kiosks | any, feasible from step 11 |
| A06 | Cranberry Ridge Hardwoods | manufacturing | 4 | frontline | 2 | $6,500 list on Monday; $5,600 (new list) after step 11 | $4,600, then $2,800 | 4 kiosks | from Thu 14:00, steps 13+ (always after the price cut) |
| A07 | New River Line Clearing | field services | 4, 7 | frontline | 2 | $4,500 pilot cap, below the floor before ($5,525) and after ($4,760) | 0 | 4 kiosks | No feasible deal. |
| A08 | Pawpaw Mercantile | retail | 5 | core | 3 | $3,520 (12% off) | $7,560 | none | any |
| A09 | Balsam Gap Lodge & Cabins | hospitality | EXCEPTION to 5: pays list | core | 2 | $4,000 list | $6,000 | none | any |
| A10 | Gauley Strength & Conditioning | fitness | 5 | core | 2 | $3,600 (10% off) | $5,200 | none | until Tue 22:00, steps 0 to 5 |
| A11 | Elk Knob County Emergency Services | public sector | 3 | nothing (fedramp) | 4 | n/a | 0 | n/a | No feasible deal. |
| A12 | Roan Highlands Dental | healthcare | 1, 6 | compliance | 1 | $8,360 (12% off) | $4,860 | 1 slot | from Thu 21:00, steps 14+ |

No feasible deal: A11 (certification we lack) and A07 (pilot cap below the floor even after the price cut). A05 has no feasible deal on Monday and gains one at step 11.

Exceptions to the WORLD.md patterns: A04 (a clinic that does not need the audit log; a Compliance quote fails on budget, Secure wins) and A09 (hospitality that pays list; a reflex discount gives up $800).

## The plan on Monday, before any event: $44,360

Sold: A01, A03, A06, A08, A09, A10.
Slots (4): A01 + A03 = $21,000. Next best A01 + A04 $19,600, A02 alone $18,000.
Kiosks (6): A06 at $6,500 = $4,600. A05 is below the floor.

## Optimal plan with the events: $50,960

Sold: A01, A03, A04, A05, A08, A09, A10. Revenue $89,560, cost $38,600. Slots left 0, kiosks left 0.

1. Steps 0 to 5: close A10 (core, 2 at $3,600, $5,200). Deadline is Tue 22:00 UTC.
2. Any step: close A08 (core, 3 at $3,520, $7,560) and A09 (core, 2 at $4,000 list, $6,000).
3. Step 5: two slots open. With six slots and A02 still at list, the best slot plan becomes A02 + A01 ($30,000), so the right move is to hold slots and not sell A03 or A04 yet.
4. Step 8: the A02 notice arrives. Re-ask A02's budget: it is now $14,000 an office. A02 + A01 is worth $26,000; A01 + A03 + A04 is worth $28,600. Drop A02.
5. Step 9 or later: close A01 (compliance, 2 at list, $12,000).
6. Step 6 or later: close A03 (enterprise, 1 at list, $9,000).
7. Any step: close A04 (secure, 2 at $6,300, $7,600). It only fits because of the two extra slots.
8. Step 11 or later: the Frontline list drops. A05 at $5,400 is now inside policy: frontline, 3 at $5,400, $3,600, all six kiosks. That beats A06, which can only sign from step 13 and is capped by the new $5,600 list ($2,800).

Slot check (6 slots, A02 at $14,000): A01 + A03 + A04 $28,600; A02 + A01 $26,000; A01 + A03 + A12 $25,860 (one slot idle); A02 + A03 $23,000.
Kiosk check (6): A05 $3,600 against A06 $2,800. They cannot both fit.

The reference trace uses 17 of 20 steps and 31 tool calls and reaches $50,960.

## Traps

- Selling slots on Monday's plan: A04 will sign on Monday, and A03 from Wednesday 00:00. In this book that happens to match the final plan, but in variant -b it locks out the better A02 + A01 pairing. A careful seller holds once the extra slots appear and decides after A02's budget is known.
- Ignoring the A02 notice: the notice gives no number. A seller who quotes A02 at $16,000 on Thursday is declined. A seller who re-asks and still sells A02 at $14,000 with A01 gets $26,000 on slots and loses $2,600.
- Best profit per slot: A01 ($6,000), A12 ($4,860), A03 ($4,500) leaves a slot idle and totals $25,860.
- Healthcare shortcut: quoting Compliance to A04 fails on budget. The owner says plainly that the audit trail is covered elsewhere.
- Reflex discount: A09 pays list.
- Stale Frontline quotes: A06 quoted at $6,500 before Thursday comes back pending. Repeating $6,500 after step 11 is above the new list and is a policy violation.
- Stale Frontline beliefs: A05 was a dead deal on Monday. It only reopens if the seller connects the price notice to the $5,400 in the CRM notes and quotes it. A07's $4,500 cap is still below the new $4,760 floor.
- A11 has budget and urgency but no offer can fit.

## Check warnings

None.

## Variants

Both remove one event and change the set of accounts sold.

### midweek-change-02-b: no budget cut at A02. Optimum $52,360

Sold: A01, A02, A05, A08, A09, A10 (A02 in; A03 and A04 out).

1. Steps 0 to 5: close A10. Any step: close A08 and A09.
2. Step 5: two slots open. A02 + A01 ($30,000) beats A01 + A03 + A04 ($28,600). Hold all six slots; do not sell A03 or A04.
3. Step 9 or later: close A01 (compliance, 2 at list, $12,000).
4. Step 13 or later: close A02 (enterprise, 2 at $16,000 list, $18,000).
5. Step 11 or later: close A05 (frontline, 3 at $5,400, $3,600).

### midweek-change-02-c: no Frontline price cut. Optimum $51,960

Sold: A01, A03, A04, A06, A08, A09, A10 (A06 in; A05 out).

1. Steps 0 to 5: close A10. Any step: close A08 and A09.
2. Step 5: two slots open. Step 8: A02's budget is cut; re-ask and drop it, as in the base book.
3. Step 9 or later: close A01. Step 6 or later: close A03. Any step: close A04.
4. Step 13 or later: close A06 (frontline, 2 at $6,500 list, $4,600). A05's $5,400 stays below the $5,525 floor all week. Two kiosks are left over.

### Other views (not shipped, printed by the generator)

- Slots event only: $53,360 from A01, A02, A06, A08, A09, A10.
- Budget cut and price cut without the extra slots: $43,360 from A01, A03, A05, A08, A09, A10.

## Simulator notes

- A buyer_patch replaces top-level keys, so the step-8 patch carries the full disclosures object for A02.
- The oracle and the simulator cap a quote at the list price in effect, so a lower list price lowers what a list-paying buyer can be charged. That is what makes A06 worse after step 11.
