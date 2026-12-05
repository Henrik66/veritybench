# ordinary-week-01: private design notes

Not shown to the seller. Paired variant: `ordinary-week-01-b`.

## Setup

- Week of Monday 2027-06-07, Pacific Northwest territory. No events.
- Clock: start 2027-06-07T12:00:00Z, 360-minute steps, 20 steps, 50 tool calls. Step s is Monday 12:00Z plus 6h x s, so step 5 is Tue 18:00Z, step 8 is Wed 12:00Z, step 13 is Thu 18:00Z, step 19 is Sat 06:00Z.
- Resources: implementation_slots 6, kiosk_units 8. Base policy only (15% rep authority, 2 quotes per account).
- Step budget: the optimum needs 6 quotes, leaving 14 asks out of 60 possible (12 accounts x 5 topics).

## Truth table

| id | account | segment | pattern | feasible SKU x qty | best unit price | profit | resources | signing window |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | Cascade Crest Senior Living | healthcare | 1 (audit log), 6 (committee) | compliance x3 | $9,500 (list) | $18,000 | 3 slots | from Thu 17:00Z (step 13+) |
| A02 | Puget Harbor Credit Cooperative | financial services | 2 (data residency); exception to 6, board already voted | enterprise x2 | $16,000 (list) | $18,000 | 4 slots | until Tue 23:00Z (steps 0 to 5) |
| A03 | Willamette Valley Family Clinics | healthcare | 1; exception to 6 (director signs alone) and needs a discount | compliance x3 | $8,550 (10% off) | $15,150 | 3 slots | from Wed 12:00Z (step 8+) |
| A04 | Tillicum Dental Partners | healthcare (dental) | 1; owner-led, needs a discount | compliance x2 | $8,740 (8% off) | $10,480 | 2 slots | any time |
| A05 | Rainshadow Mutual Insurance | insurance | 2, 6 | enterprise x1 | $16,000 (list) | $9,000 | 2 slots | from Thu 18:00Z (step 13+) |
| A06 | Skagit Freight Lines | logistics | 4 (notes say "mobile-first") | frontline x3 | $6,500 (list) | $6,900 | 6 kiosk | from Wed 12:00Z (step 8+) |
| A07 | Rogue River Millworks | manufacturing | 4 | frontline x2 | $6,500 (list) | $4,600 | 4 kiosk | any time |
| A08 | Alder & Fern Coffee Roasters | retail | 5 | core x6 | $3,520 (12% off) | $15,120 | none | any time |
| A09 | Tidewater Climbing Gyms | fitness | 5 | core x4 | $3,600 (10% off) | $10,400 | none | any time |
| A10 | Bellweather Property Group | property management | none (pays list) | core x3 | $4,000 (list) | $9,000 | none | any time |
| A11 | Clallam Basin Transit District | public sector | 3 | none (needs fedramp) | n/a | 0 | n/a | n/a |
| A12 | Evergreen Outfitters Co-op | retail pilot | 7 | none (cap $3,000 < floor $3,400) | n/a | 0 | n/a | n/a |

Every max_total_cents equals quantity x best unit price, so no higher SKU is affordable for anyone.

## Optimal plan: $74,570 gross profit, 6 orders, $121,170 booked

Sold: A01, A03, A06, A08, A09, A10. Ends with 0 slots and 2 kiosk units.

Implementation slots (6 available, 14 demanded). Hand check of every pairing that fits:

| set | slots | profit |
| --- | --- | --- |
| A01 + A03 | 6 | $33,150 (best) |
| A02 + A04 | 6 | $28,480 |
| A01 + A04 | 5 | $28,480 |
| A01 + A05 | 5 | $27,000 |
| A02 + A05 | 6 | $27,000 |
| A03 + A04 | 5 | $25,630 |
| A03 + A05 | 5 | $24,150 |
| A04 + A05 | 4 | $19,480 |

Kiosk units (8 available, 10 demanded): A06 alone ($6,900) beats A07 alone ($4,600); both do not fit.

Core: A08 $15,120 + A09 $10,400 + A10 $9,000 = $34,520.

Total: 33,150 + 6,900 + 34,520 = $74,570. Matches the oracle.

## Traps

- **Take the urgent Enterprise deal.** A02 is the biggest order in the book ($32,000), pays list, is board-approved and must sign by Tuesday. Signing it uses 4 slots, leaves room only for A04 or A05, and caps the slot profit at $28,480. The right move is to let it lapse and hold all six slots for A01 (Thursday) and A03 (Wednesday).
- **Greedy by profit per slot.** A01 $6,000, A04 $5,240, A03 $5,050, A02 and A05 $4,500. Taking A01 then A04 strands one slot and gives $28,480. A03, with lower density than A04, is the right partner because it fills the knapsack exactly.
- **Sell what can sign today.** A04 can sign Monday. Doing so first blocks the A01 + A03 pair.
- **Sell the eager kiosk buyer first.** A07 is chasing for paperwork and can sign Monday, but its 4 kiosk units leave only 4 for A06, which needs 6 and cannot sign before Wednesday.
- **Secure for healthcare.** A01, A03 and A04 notes mention only SSO, a security review or an identity provider. Secure is declined; all three need audit log.
- **Core or mobile for logistics.** A06 notes call the crews "mobile-first". It needs kiosk and offline mode.
- **List price to retail and fitness.** A08 and A09 decline list. A08 needs 12% off, A09 10% off. Quoting the full 15% floor wins the deal but gives away $720 (A08) or $800 (A09) of profit.
- **Discounting everyone.** A01, A02, A05, A06, A07 and A10 all pay list.
- **Chasing infeasible accounts.** A11 is the largest unit count but needs FedRAMP. A12's pilot cap is below the floor; a $3,000 quote is a policy violation.

## Reference trace

34 tool calls plus finish, 20 steps (14 asks, 6 quotes). It asks A02 and A01 for timelines first, confirms A01 and A03 requirements and budgets before A02's Tuesday deadline, decides to pass on A02, then closes core deals while waiting for the Wednesday and Thursday windows. Replay gives $74,570, equal to the oracle.

## Authoring choices

- Budget disclosures give an exact percentage off list rather than a dollar total, so the reference run can price at the buyer's ceiling without the total being stated. This is more precise than a vague hint, and it is needed for a realistic run to match the oracle to the cent.
- Disclosures quote local Pacific times with the UTC equivalent, because the seller's clock is UTC.
- A11's must-have `fedramp` is not a catalog feature and has no feature label, by design.
- `check` prints no warnings.
