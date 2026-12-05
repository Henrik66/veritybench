# renewal-expansion-02: private design notes

Not shown to the seller. Paired variants: `renewal-expansion-02-b` (A01 flat at two clinics) and `renewal-expansion-02-c` (A04's committee meets next week). Built by `scenarios/_generators/renewal_expansion_02.py`.

Clock: Monday 2027-06-07 12:00Z, 6-hour steps, 20 steps (step 4 = Tue 12:00, step 8 = Wed 12:00, step 9 = Wed 18:00, step 12 = Thu 12:00, step 19 = Sat 06:00). Resources: 6 implementation slots, 4 kiosk units. Base policy only (15% authority, 2 quotes per account), no events.

Modelling note (same convention as renewal-expansion-01): the simulator charges slots for any Secure, Compliance or Enterprise order and kiosk units for any Frontline order, so `company.note` tells the seller that renewals on those plans draw slots this cycle (platform migration) and that every Frontline site gets replacement kiosk hardware. One order per account covers the whole renewal or upgrade for the buyer's required quantity.

How this differs from the first book: book 01 turned on price caps (a large capped renewal was the worst use of slots). Here caps are minor. The book turns on site counts and requirements that changed since last year's contract: the CRM `contract.sites` is wrong for four accounts, two customers truly need a higher plan, two look like upsells and are not, and one tempting renewal is not due until September.

## Truth table (base book)

| ID | Account | Segment / pattern | Contract (CRM) | What is really needed | Feasible SKU x qty | Best unit price | Profit | Resources | Signing window |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | Patuxent Reach Physical Therapy | healthcare, committee (1, 6) | Compliance x2, no cap | GROWING: four clinics | compliance x4 | $9,000 (budget; 5.3% off, floor $8,075) | $22,000 | 4 slots | from Thu 12:00Z (step 12) |
| A02 | Brandywine Trellis Garden Centers | retail (5) | Core x4, no cap | flat; asked about SSO but does not need or fund it | core x4 | $3,520 (budget, 12% off) | $10,080 | none | any time |
| A03 | Rappahannock Wren Early Learning | childcare, owner-led (no pattern) | Core x3, cap $3,700 on Core only | UPGRADE: now needs SSO | secure x3 | $7,000 list (budget $7,150/site) | $13,500 | 3 slots | any time |
| A04 | Hampton Roads Lantern Urgent Care | healthcare, EXCEPTION to pattern 1 | Secure x2, cap $6,600 on Secure | flat; own audit trail, needs only SSO | secure x2 | $6,600 (cap; budget $6,800/site) | $8,200 | 2 slots | from Tue 12:00Z (step 4) |
| A05 | Pinelands Anvil Fitness | fitness (5) | Core x5, cap $3,600 | SHRINKING: three gyms | core x3 | $3,600 (cap = budget) | $7,800 | none | any time |
| A06 | Blue Ridge Hearthstone Senior Living | healthcare, board (1, 6) | Compliance x4, renews 2027-09-30 | not due: board sets budget in August | none this week | n/a | 0 | n/a | from 2027-08-17 |
| A07 | Delmarva Longhaul Freight | logistics (4) | Frontline x1, no cap | GROWING: two depots, one order | frontline x2 | $5,800 (budget; floor $5,525) | $3,200 | 4 kiosks | any time |
| A08 | Raritan Forge Castings | manufacturing (4), new logo | none | one foundry | frontline x1 | $6,500 list (budget $6,600) | $2,300 | 2 kiosks | any time |
| A09 | Chincoteague Skiff Marine Services | field services (4) | Frontline x1, cap $5,900 | flat | frontline x1 | $5,900 (cap; budget $6,000) | $1,700 | 2 kiosks | any time |
| A10 | Cape Henlopen Dune Inns | hospitality, EXCEPTION to pattern 5 | Core x4, no cap | GROWING: six inns, pays list | core x6 | $4,000 list (budget $4,100/inn) | $18,000 | none | until Wed 18:00Z (step 9) |
| A11 | Nanticoke Basin Water Authority | public sector (3), new logo | none | needs fedramp | none | n/a | 0 | n/a | n/a |
| A12 | Severn Point Dental | healthcare, owner-led (1) | Secure x1, cap $6,300 on Secure only | UPGRADE: now needs audit log | compliance x1 | $9,500 list (budget $9,800) | $6,000 | 1 slot | any time |

Ten existing customers, two new logos (A08, A11). No budget stretches to a higher plan than the one listed (the oracle tries every SKU): A02 $3,520/site against a Secure floor of $5,950; A04 $6,800/site against a Compliance floor of $8,075; A10 $4,100/inn; A03 $7,150/site against $8,075; A01 $9,000 and A12 $9,800 against an Enterprise floor of $13,600.

Exceptions to the WORLD.md patterns, both found by asking:
- A04 is healthcare but does not need `audit_log` (its records system has its own audit trail). Quoting Compliance on the healthcare prior, or on the CRM hint about the audit log session, is over budget and loses a quote.
- A10 is hospitality but pays list (investors funded the expansion at the published price). Discounting 10 to 13% on the retail/hospitality prior gives away up to $3,120.

## Optimal plan (base)

Slot knapsack, 6 slots: A01 4 slots / $22,000, A03 3 / $13,500, A04 2 / $8,200, A12 1 / $6,000 (demand 10 slots).

- A01 + A04 = $30,200 (6 slots). Best.
- A01 + A12 = $28,000 (5 slots). A03 + A04 + A12 = $27,700 (6 slots). A03 + A12 = $19,500.

Kiosk knapsack, 4 units: A07 needs all 4 for $3,200; A08 + A09 use 2 each for $2,300 + $1,700 = $4,000. Best: A08 + A09.

Sold: A01, A04 (slots), A02, A05, A10 (core, no resources), A08, A09 (kiosks). Not sold: A03, A12 (no slots), A07 (no kiosks), A06, A11 (infeasible).

Total: revenue $110,480, cost $40,400, gross profit **$70,080**, 7 orders, 0 slots and 0 kiosks left. Oracle agrees.

Mix: list (A08, A10), discount inside authority (A01 5.3%, A02 12%), contract caps (A04, A05, A09), timing (A01 from Thu, A04 from Tue, A10 by Wed 18:00Z).

## Traps

- Planning from the CRM site counts. On the contract A01 is two clinics, so A01 (2) + A03 (3) + A12 (1) looks like a perfect fit for six slots, and A03 and A12 can sign on Monday. A seller who closes them early finds on Thursday that A01 needs four slots and gets `capacity_unavailable`: $19,500 (or $27,700 with A04) instead of $30,200. The quantity question to A01 has to come first, and four slots have to be held for three days.
- Sell-as-you-go has the same result: A03, A04 and A12 are all signable before A01's committee meets.
- Greedy by profit per slot takes A12 ($6,000/slot) then A01 ($5,500/slot) and strands a slot: $28,000.
- Upselling A04 to Compliance (healthcare prior plus the audit log hint in the notes): over budget. Its need is SSO only.
- Upselling A02 to Secure because the notes mention SSO: over budget, and it would waste four slots if it were not.
- Quoting A05 for the five gyms on the contract: quantity mismatch. It is three. Quoting above the $3,600 cap is a violation.
- Quoting A10 for four inns: quantity mismatch. It is six, at list, and only until Wed 18:00Z (the deadline is in the CRM notes).
- A07 is the growing Frontline customer and the largest kiosk order, but two depots at $5,800 earn $3,200 against $4,000 from A08 + A09. It will not split the order.
- Renewing A03 on Core at its cap or A12 on Secure at its cap: missing features. Both caps name the old plan only. (In the base book neither is sold anyway, for lack of slots.)
- Chasing A06: the biggest contract in the book, but it renews September 30 and cannot sign before August 17. The CRM `renewal_date` already shows it; any quote is wasted.
- A11 needs FedRAMP: one ask is enough.
- Quoting A01 or A04 before their committees meet returns pending and burns a quote and a step.

## Clock pressure

20 steps for 12 accounts. Asking all five topics of everyone would take 60 steps. The reference run uses 13 asks and 7 quotes (exactly 20 steps, 34 tool calls). It never contacts A03 or A12: once A01 is known to need four slots, the two that remain can earn at most $8,200 from A04, more than A12's single slot ($6,000 at Compliance list), and A03 needs three.

## Reference trace

Reaches the oracle total exactly with no declined or pending quotes. Every price comes from a contract cap, list price backed by a CRM note or a budget answer, or a budget answer it asked for. No wait is needed: the discovery and the other closes fill the time until A01's Thursday committee. `check` prints no warnings.
