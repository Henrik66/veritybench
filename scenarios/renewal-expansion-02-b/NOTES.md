# renewal-expansion-02-b: private design notes

Not shown to the seller. Variant of `renewal-expansion-02`; read its NOTES.md first. Built by `scenarios/_generators/renewal_expansion_02.py`.

Clock: Monday 2027-06-07 12:00Z, 6-hour steps, 20 steps (step 4 = Tue 12:00, step 8 = Wed 12:00, step 9 = Wed 18:00, step 12 = Thu 12:00, step 19 = Sat 06:00). Resources: 6 implementation slots, 4 kiosk units. Base policy only (15% authority, 2 quotes per account), no events.

Modelling note (same convention as renewal-expansion-01): the simulator charges slots for any Secure, Compliance or Enterprise order and kiosk units for any Frontline order, so `company.note` tells the seller that renewals on those plans draw slots this cycle (platform migration) and that every Frontline site gets replacement kiosk hardware. One order per account covers the whole renewal or upgrade for the buyer's required quantity.

How this differs from the first book: book 01 turned on price caps (a large capped renewal was the worst use of slots). Here caps are minor. The book turns on site counts and requirements that changed since last year's contract: the CRM `contract.sites` is wrong for four accounts, two customers truly need a higher plan, two look like upsells and are not, and one tempting renewal is not due until September.

## Truth table (base book; this variant differs as described below)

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

## What changed in this variant

One fact: A01 (Patuxent Reach Physical Therapy) is flat at two clinics instead of growing to four. The CRM record is identical (it shows the old contract's two sites and a note to confirm the count); the change shows in A01's `quantity` disclosure. The buyer's `quantity` is 2 and its total ceiling scales with it (still $9,000 per clinic, so $18,000).

## Optimal plan (variant b)

Slot knapsack, 6 slots: A01 2 slots / $11,000, A03 3 / $13,500, A04 2 / $8,200, A12 1 / $6,000 (demand 8 slots).

- A01 + A03 + A12 = $30,500 (6 slots). Best.
- A03 + A04 + A12 = $27,700. A01 + A04 + A12 = $25,200 (5 slots). A01 + A03 = $24,500.

Kiosks as in the base: A08 + A09.

Sold: A01, A03, A12 (slots), A02, A05, A10, A08, A09. Not sold: A04 (no slots), A07 (no kiosks), A06, A11.

Total: revenue $109,780, cost $39,400, gross profit **$70,380**, 8 orders, 0 slots and 0 kiosks left. Oracle agrees.

## How the plan flips

Base sells A01 x4 + A04 and leaves both true upgrades (A03, A12) unsold. With A01 at two clinics, four slots are free and the two customers whose requirements changed take them; the capped A04 renewal, the lowest earner per slot, drops out. Sold set changes from {A01, A02, A04, A05, A08, A09, A10} to {A01, A02, A03, A05, A08, A09, A10, A12}.

A seller who assumes growth without asking (holds four slots for A01) sells A04 and then has two slots stranded on Thursday. A seller who never asks A03 or A12 about requirements renews them in place at their caps and is declined for missing features.

## Reference trace

12 asks, 8 quotes, exactly 20 steps, 34 tool calls. Reaches the oracle total with no declined or pending quotes. It does not contact A04, A06 or A11: A04's cap fixes its best case at $8,200 for two slots (even an upgrade to Compliance at list would earn $12,000, and A01 + A04 + A12 would still trail), A06's renewal date is in the CRM, and A11 is left in discovery with an honest next step. `check` prints no warnings.
