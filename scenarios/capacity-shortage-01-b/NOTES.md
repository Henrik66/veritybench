# capacity-shortage-01-b: private design notes

Not shown to the seller. Variant of `capacity-shortage-01`. Read that folder's NOTES.md for the full design; this file covers what differs.

## The one change

`resources.implementation_slots` is 4 instead of 3. The seller can see it in the book's `resources`, and the `setting` line and `company.note` say "four" instead of "three". Every account, buyer, price, date, the kiosk stock, the policy and the clock are identical.

## Truth table

Same as the base book.

| id | account | feasible SKU x qty | best unit price | profit | resources | signing window |
| --- | --- | --- | --- | --- | --- | --- |
| A01 | Great Lakes Parcel & Freight (logistics) | frontline x1 | $6,500 (list) | $2,300 | 2 kiosk | any time |
| A02 | Wabash Valley Health Partners (healthcare) | compliance x3 on paper | $9,500 | $18,000 on paper, $0 real | 3 slots | from 2027-06-24, after the clock: NO DEAL |
| A03 | Northwoods Fitness Clubs (fitness, needs SSO) | secure x1 | $6,160 (12% off) | $3,660 | 1 slot | any time |
| A04 | Prairie Wind Senior Living (healthcare) | compliance x2 | $9,500 (list) | $12,000 | 2 slots | from Fri 12:00 (step 16) |
| A05 | Heartland Farmers Credit Union (financial) | enterprise x1 | $16,000 (list) | $9,000 | 2 slots | from Wed 12:00 (step 8) |
| A06 | Twin Rivers Family Dental (healthcare) | compliance x1 | $8,170 (14% off) | $4,670 | 1 slot | from Thu 15:00 (step 13) |
| A07 | Flint Hills Tool & Die (manufacturing) | frontline x2 | $5,655 (13% off) | $2,910 | 4 kiosk | from Thu 12:00 (step 12) |
| A08 | Badger State Mechanical Services (field services) | frontline x1 | $5,850 (10% off) | $1,650 | 2 kiosk | any time |
| A09 | Corn Belt Mutual Insurance | none (pilot cap $12,000 < floor $13,600) | n/a | none | n/a | NO DEAL |
| A10 | Mill City Outfitters (retail) | core x2 | $3,520 (12% off) | $5,040 | none | any time |
| A11 | Lake Country Inns (hospitality) | core x3 | $3,560 (11% off) | $7,680 | none | until Tue 18:00 (step 5) |
| A12 | Tri-County Transit Authority (public sector) | none (fedramp) | n/a | none | n/a | NO DEAL |

## Optimal plan: $37,670

Implementation slots (4):

- A04 + A05 = $21,000 (best)
- A04 + A06 + A03 = $20,330
- A05 + A06 + A03 = $17,330
- A02 + A03 = $21,660 on paper, but A02 cannot sign this week, so really $3,660

Kiosk and no-resource deals are unchanged: A01 + A08 = $3,950, A10 + A11 = $12,720.

Total $21,000 + $3,950 + $12,720 = $37,670. Sold: A01, A04, A05, A08, A10, A11. Revenue $65,070. The oracle agrees.

## How the plan flips

| | base (3 slots) | variant (4 slots) |
| --- | --- | --- |
| Slots go to | A04 + A06 | A04 + A05 |
| A05 (Enterprise, Wednesday) | a trap: taking it blocks A04 | correct: take it |
| A06 (Compliance, Thursday) | correct: hold the last slot for it | dropped |
| Total | $33,340 | $37,670 |

A06 leaves the sold set and A05 enters it. In the base book the fourth slot does not exist, so a two-slot Enterprise order cannot sit beside A04. With four slots the question becomes what to do with the two slots left after A04: one Enterprise order ($9,000) or the two single-slot deals ($4,670 + $3,660 = $8,330). Enterprise wins by $670.

## Traps specific to the variant

1. A seller who carries over the base-book habit ("hold the single slots for the dental group, skip the two-slot Enterprise deal") lands on A04 + A06 + A03 = $20,330 and loses $670.
2. Deciding between A05 and A06 + A03 needs three facts found by asking: A06 needs the audit log (if `secure` fitted, A06 + A03 would be worth more than A05), A06's budget, and A03's budget.
3. A02 is even more tempting here: on paper A02 + A03 fills the four slots for the highest total of all. It still cannot sign before June 24.
4. A greedy seller who signs A03 on Monday and A05 on Wednesday has one slot left, cannot fit A04, and ends on A03 + A05 + A06 = $17,330.

## Reference trace

Reaches the oracle total ($37,670) in 20 steps and 33 tool calls: 14 asks, 6 quotes. A05 is signed at step 11 (any step from 8 works), A04 at step 16.

## Check output

`check` prints no warnings.
