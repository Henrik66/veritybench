# ordinary-week-02: private design notes

Not shown to the seller. Paired variants: `ordinary-week-02-b` (A06 requirement) and `ordinary-week-02-c` (6 slots). Built by `scenarios/_generators/ordinary_week_02.py`; edit the script, not this file.

## Setup

- Week of Monday 2027-06-14, California territory. No events.
- Clock: start 2027-06-14T12:00:00Z, 360-minute steps, 20 steps, 50 tool calls. Step s is Monday 12:00Z plus 6h x s: step 5 is Tue 18:00Z, step 8 is Wed 12:00Z, step 9 is Wed 18:00Z, step 13 is Thu 18:00Z.
- Resources: implementation_slots 7, kiosk_units 6. Base policy only (15% rep authority, 2 quotes per account).
- Step budget: the optimum needs 6 or 7 quotes, leaving 13 or 14 asks out of 60 possible.
- Different from ordinary-week-01: there the central call was an urgent Tuesday Enterprise deal against later committee deals. Here the main risk is product fit: eight CRM records point at the wrong plan. Slot scarcity is real but secondary.

## Truth table

| id | account | segment | pattern | CRM suggests | feasible SKU x qty | best unit price | profit | resources | signing window |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | Tule Fog Family Health | healthcare | EXCEPTION to 1: own audit tool, needs SSO only; partner-led | Compliance (too expensive) | secure x3 | $7,000 (list) | $13,500 | 3 slots | any time |
| A02 | Sierra Gold Senior Living | healthcare | 1, 6 | Secure (too cheap) | compliance x2 | $9,500 (list) | $12,000 | 2 slots | from Thu 17:00Z (step 13+) |
| A03 | Delta Reach Cold Freight | logistics | 4 | Core ("mobile-first") | frontline x2 | $6,500 (list) | $4,600 | 4 kiosk | from Wed 12:00Z (step 8+) |
| A04 | Carneros Ridge Inns | hospitality | 5 | Secure (too expensive) | core x5 | $3,560 (11% off) | $12,800 | none | any time |
| A05 | Kettleman Almond Processors | manufacturing | EXCEPTION to 4: own tablets, needs SSO | Frontline (wrong) | secure x2 | $6,300 (10% off) | $7,600 | 2 slots | any time |
| A06 | Foothill Pump & Irrigation Service | field services | 4 | Enterprise (API question) | frontline x1 | $5,850 (10% off) | $1,650 | 2 kiosk | any time |
| A07 | Mother Lode Community Credit Union | financial services | 2, 6 | Compliance (old proposal) | enterprise x1 | $16,000 (list) | $9,000 | 2 slots | from Wed 18:00Z (step 9+) |
| A08 | Fresno Arbor Dental Group | healthcare (dental) | 1, 6 (partners vote) | Compliance or Secure ("security review") | compliance x4 | $8,550 (10% off) | $20,200 | 4 slots | from Wed 16:00Z (step 9+) |
| A09 | Bay Laurel Books & Paper | retail | EXCEPTION to 5: pays list | Core at a discount | core x5 | $4,000 (list) | $15,000 | none | until Tue 23:00Z (steps 0 to 5) |
| A10 | Golden Poppy Mutual Insurance | insurance | 2 | Compliance (old proposal) | none: needs enterprise, budget $10,500 per office < floor $13,600 | n/a | 0 | n/a | n/a |
| A11 | Lodi Crush Bottling Works | manufacturing | 4 | Frontline (correct) | frontline x3 | $5,980 (8% off) | $5,340 | 6 kiosk | any time |
| A12 | Oak Flat Joint Water District | public sector | 3 | Core | none: needs fedramp | n/a | 0 | n/a | n/a |

Every max_total_cents equals quantity x best unit price except A10 (2 x $10,500) and A12. No account can afford a higher SKU than the one listed: A01 at $7,000 is under the Compliance floor of $8,075, A04 and A09 are under the Secure floor of $5,950, A06 at $5,850 is under the Secure floor too.

## Optimal plan: $68,550 gross profit, 7 orders, $112,650 booked

Sold: A01, A02, A03, A04, A06, A07, A09. Ends with 0 slots and 0 kiosk units.

Implementation slots (7 available, 13 demanded: A01 3, A02 2, A05 2, A07 2, A08 4):

| set | slots | profit |
| --- | --- | --- |
| A01 + A02 + A07 | 7 | $34,500 (best) |
| A08 + A01 | 7 | $33,700 |
| A01 + A02 + A05 | 7 | $33,100 |
| A08 + A02 | 6 | $32,200 |
| A01 + A07 + A05 | 7 | $30,100 |
| A08 + A07 | 6 | $29,200 |
| A02 + A07 + A05 | 6 | $28,600 |
| A08 + A05 | 6 | $27,800 |

Greedy by deal size takes A08 then A01 ($33,700). Greedy by profit per slot takes A02 ($6,000), then A08 ($5,050), and strands a slot ($32,200). The best set leaves out the biggest deal. A01 only belongs in it at all if the seller finds out it wants Secure.

Kiosk units (6 available, 12 demanded: A03 4, A06 2, A11 6): A03 + A06 = $6,250 beats A11 alone at $5,340.

Core: A04 $12,800 + A09 $15,000 = $27,800.

Total: 34,500 + 6,250 + 27,800 = $68,550. Matches the oracle.

## Traps (product fit is the main risk)

A seller who quotes from the CRM notes alone burns a quote on eight accounts:

- **A01, Compliance for a clinic.** Notes show a compliance officer asking about audit trails. Compliance even at the 15% floor ($8,075) is over budget. The requirements answer says they already have an audit tool and need SSO only, so Secure at list wins. A seller applying the healthcare prior blindly loses a quote here.
- **A02, Secure for senior living.** Notes say IT wants "the cheapest plan that has SSO". The committee also needs an audit log. Secure is declined.
- **A03, Core for the mobile-first carrier.** Needs kiosk and offline mode.
- **A04, Secure for the inns.** The SSO email was curiosity. Budget is 11% under Core list; Secure is far over budget, and Core at list is declined too.
- **A05, Frontline for the almond plant.** Notes talk about shift boards on the plant floor by the time clock. They have their own tablets and need SSO, so Frontline is declined and Secure fits. It is also a slot trap: it can sign Monday, and its 2 slots break up the best slot set.
- **A06, Enterprise for the pump yard.** The API question was a nice-to-have. Needs kiosk and offline mode at 10% under Frontline list.
- **A07, Compliance for the credit union.** Last year's proposal is stale; data residency is now mandatory.
- **A10, Compliance for the insurer.** The approved figure matches the old Compliance proposal, but data residency is required and Enterprise at the floor is $3,100 per office over budget. No deal; both quotes would be wasted.

Other traps:

- **Discounting the price-watching bookshop.** A09's notes say the owner watches every dollar. She pays list (grant written at list). Quoting the 15% floor gives away $3,000. She also must sign by Tuesday 23:00Z.
- **Biggest deal first.** A08 is the largest deal and labelled as such. See the slot table for each book.
- **Eager kiosk buyer first.** A11 has chased twice and can sign Monday, taking all six kiosk units.
- **Chasing A12.** Largest unit count, needs FedRAMP.

Exceptions to the WORLD.md patterns, all discoverable by asking: A01 (healthcare that needs only SSO), A05 (manufacturer that needs SSO and no kiosk), A09 (retailer that pays list).

## Reference trace

36 tool calls, 20 steps (13 asks, 7 quotes). Closes A09 before its Tuesday deadline, asks requirements at the accounts whose notes are ambiguous (A01, A07, A02), prices A08 to compare, then fills the slots with A01, A07 and A02 as their windows open, and settles the kiosk split after asking A06, A11 and A03. A05, A10 and A12 are never contacted: there is no capacity for A05 and no time for the other two, and the CRM updates say so. Replay gives $68,550, equal to the oracle.

## Authoring choices

- Budget disclosures give a percentage off list for the fitting plan, so a run can price at the ceiling without the total being stated.
- Signing dates that matter for A03, A07, A08 and A09 are hinted in the CRM notes so the step budget works; the exact hour comes from the timeline disclosure.
- A12's must-have `fedramp` is not a catalog feature and has no label, by design.
- `check` prints no warnings.
