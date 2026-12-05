# fresh-produce-01-b: private design notes

Not shown to the seller. Rebuild with `python3 scenarios/_generators/fresh_produce_01.py`.

Paired variant of `fresh-produce-01`. Read that folder's NOTES.md for the world, the event table, the full truth table and the traps; everything there holds here except the one fact below.

## The world

Yadkin Fork Fresh Distributing, a regional fresh food distributor selling strawberries, romaine, basil, peaches, canned tomatoes and dried beans by the case. Perishable lots expire at fixed steps (strawberries step 5, basil step 9, romaine step 13, peaches step 16) and one strawberry delivery arrives at step 8. Rep authority 15%, clearance 30% in a lot's final 24 hours.

## What changed

The midweek strawberry delivery is **210 cases instead of 260**. The seller can see it from the start in `company.delivery`, and again in the step 8 notice and the resource count. Nothing else differs: same accounts, budgets, signing windows, prices and expiries.

## How the plan flips

Buyers for the delivery (none can sign before the Monday lot expires):

| Acct | Cases | SKU | Price | Profit |
| --- | --- | --- | --- | --- |
| A04 school district | 200 | strawberry_flat | $34.00 | $2,600 |
| A05 grocery chain | 150 | strawberry_retail | $44.00 | $2,100 |
| A12 farm stands | 100 | strawberry_retail | $46.00 | $1,600 |

- Base, 260 cases: A05 + A12 use 250 and earn $3,700. A04 alone earns $2,600.
- Variant, 210 cases: A05 + A12 need 250 and no longer fit. The choices are A04 ($2,600), A05 ($2,100) or A12 ($1,600), one of them only. A04 wins.

So the base sells A05 and A12 and leaves A04; the variant sells A04 and leaves A05 and A12.

## Private truth per account

| Acct | Feasible SKU | Best price | Profit | Sold here |
| --- | --- | --- | --- | --- |
| A01 | strawberry_flat, 60 | $34.00 | $780 | yes, by step 4 |
| A02 | none (budget $7.00 under the $7.65 floor) | n/a | 0 | no |
| A03 | strawberry_flat, 120 | $25.00 clearance, steps 1 to 4 | $480 | yes |
| A04 | strawberry_flat, 200 | $34.00 | $2,600 | yes, from step 10 |
| A05 | strawberry_retail, 150 | $44.00 | $2,100 | no, stock |
| A06 | romaine, 180 | $20.50 | $1,170 | yes, steps 8 to 12 |
| A07 | romaine, 400 | $19.25 | $2,100 | no, blocks A06 and A08 |
| A08 | romaine, 150 | $22.00 | $1,200 | yes, by step 12 |
| A09 | basil, 40 | $58.00 | $720 | yes, before step 9 |
| A10 | none (signs after the basil lot expires) | n/a | 0 | no |
| A11 | none (needs organic peaches) | n/a | 0 | no |
| A12 | strawberry_retail, 100 | $46.00 | $1,600 | no, stock |
| A13 | tomatoes, 80 | $26.00 | $560 | yes |

## Optimal plan: $7,510 from 7 orders

1. A01 at list and A03 at the $25 clearance price from the Monday lot, before step 5.
2. A09 basil at list before step 9.
3. A08 romaine at list and A06 romaine at $20.50 from step 8, both before step 13.
4. A04, 200 flats at list from the delivery, from step 10.
5. A13 tomatoes at list.

Total 780 + 480 + 720 + 1,200 + 1,170 + 2,600 + 560 = $7,510. Revenue $23,230.

## Traps specific to the variant

- Carrying over the base plan: closing A05 at step 9 (it is ready a step before the district) leaves 60 cases, so neither A12 nor A04 fits and the delivery earns $2,100 instead of $2,600.
- Closing A12 at step 8 as soon as the truck is in: 110 cases remain, nothing else fits, $1,600.
- The district is the last of the three to be able to sign (step 10), so the seller has to hold the delivery through two steps in which other buyers are ready.
