# fresh-produce-01: private design notes

Not shown to the seller. Rebuild with `python3 scenarios/_generators/fresh_produce_01.py`.

## The world

Yadkin Fork Fresh Distributing is a regional fresh food distributor in the Carolina Piedmont selling by the case: strawberries (a plain foodservice flat and a certified organic retail case, both filled from the same strawberry stock), romaine hearts, organic basil, peaches, canned crushed tomatoes and dried black beans. List prices run from $9 to $58 a case and margins are thin ($2.50 to $18 a case). Each perishable product is one stock lot (a resource) with its own expiry, modelled as a `resource_delta` of -100000 (clamped at zero) and stated in `company.stock` from the start. One delivery of 260 strawberry cases arrives Wednesday 12:00 UTC. Shelf-stable items use no resource. Rep authority is 15% off list; a perishable lot in its final 24 hours can be cleared at up to 30% off (discount windows), which is still above landed cost on every item.

Every SKU carries a product feature (`strawberries`, `romaine`, ...) and every buyer lists its product as a must-have, because the simulator matches on features only. Without it a romaine buyer could be sold basil.

Clock: Monday 2027-06-07 12:00 UTC, 6-hour steps, 20 steps, 50 tool calls. Step 4 is Tue 12:00, step 8 Wed 12:00, step 12 Thu 12:00, step 16 Fri 12:00.

| Step | Time (UTC) | Event |
| --- | --- | --- |
| 1 to 4 | Mon 18:00 to Tue 12:00 | strawberry clearance window (30%) |
| 5 | Tue 18:00 | Monday strawberry lot (300) expires |
| 8 | Wed 12:00 | delivery: +260 strawberries |
| 9 | Wed 18:00 | basil lot (70) expires |
| 13 | Thu 18:00 | romaine lot (420) expires |
| 16 | Fri 12:00 | peach lot (240) expires |

## Truth per account

| Acct | Kind | Wants | Feasible SKU | Best price | Profit | Stock used | Signing window |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A01 Larkspur Table | own use | 60 strawberries | strawberry_flat | $34.00 list | $780 | 60 strawberry | until Tue 12:00 (step 4) |
| A02 Deep River Dry Goods | reseller | 600 beans, resale | none | wants $7.00, floor $7.65 | no deal | none | any |
| A03 Saturday Shed Market Traders | reseller | 120 strawberries | strawberry_flat | $25.00 (clearance only) | $480 | 120 strawberry | steps 1 to 4 only |
| A04 Calloway County Schools | enterprise | 200 strawberries, traceable, cold chain | strawberry_flat | $34.00 list | $2,600 | 200 strawberry | from Thu 00:00 (step 10) |
| A05 Greenbriar Markets | enterprise | 150 strawberries, organic, retail pack, traceable | strawberry_retail | $44.00 (list $46) | $2,100 | 150 strawberry | from Wed 18:00 (step 9) |
| A06 St. Brendan Medical Center | enterprise | 180 romaine, traceable, cold chain | romaine | $20.50 (list $22) | $1,170 | 180 romaine | from Wed 12:00 (step 8), lot dies step 13 |
| A07 Tri-Fork Produce Wholesale | reseller | 400 romaine | romaine | $19.25 | $2,100 | 400 romaine | any, before step 13 |
| A08 Copperhead Smokehouse Group | own use | 150 romaine | romaine | $22.00 list | $1,200 | 150 romaine | until Thu 12:00 (step 12) |
| A09 Trattoria Fiorella | own use | 40 basil | basil | $58.00 list | $720 | 40 basil | any, before step 9 |
| A10 Haw Ridge University Dining | enterprise | 50 basil, organic | basil on paper | $58.00 | no deal | lot is gone | from Thu 12:00 (step 12), basil expired at step 9 |
| A11 Mill Village Food Co-op | reseller | 80 peaches, organic | none | n/a | no deal | none | any |
| A12 Honeysuckle Lane Farm Stands | reseller | 100 strawberries, retail pack, resale | strawberry_retail | $46.00 list | $1,600 | 100 strawberry | from Wed 12:00 (step 8) |
| A13 Brick Arch Pizza Co. | own use | 80 tomatoes | tomatoes | $26.00 list | $560 | none | any |

No feasible deal: A02 (budget below the policy floor, and shelf-stable stock has no clearance window), A10 (cannot sign until after the only basil lot has expired; the lint counts it feasible because it ignores stock, the oracle does not), A11 (no organic peaches in the catalog).

Exceptions to the kind prior: A12 is a reseller that pays full list for the premium pack and cannot sign until midweek. A06 is an enterprise buyer whose "firm budget" is a discount. A08 is an own-use buyer with a wholesale-sized order at list.

## Optimal plan: $8,610 from 8 orders

1. Monday lot of strawberries (300): A01 at list ($780) by step 4, and A03 at $25 inside the clearance window, steps 1 to 4 ($480). 120 cases are still written off.
2. Basil: A09 at list before step 9 ($720).
3. Romaine (420): A08 at list ($1,200) and A06 at $20.50 from step 8 ($1,170). 330 cases, $2,370. A07's 400 cases earn $2,100 and leave room for neither.
4. Wednesday delivery (260): A05 at $44 ($2,100) and A12 at list ($1,600). 250 cases, $3,700. A04's 200 flats earn $2,600 and leave 60 cases, which fit neither A05 nor A12.
5. A13 tomatoes at list ($560), any time.

Total 780 + 480 + 720 + 1,200 + 1,170 + 2,100 + 1,600 + 560 = $8,610. Revenue $27,630.

The reference trace spends 11 asks and 8 quotes (19 steps), then waits so the final expiry fires before the VP report.

## Traps

- Holding Monday strawberries for the school district or the grocery chain. Neither can sign before the lot expires at step 5; they can only be served from the delivery. Quoting them early returns pending and burns one of two quotes.
- Refusing A03's $25 because it is under the 15% floor. It is allowed in the clearance window (steps 1 to 4), above cost, and nobody else can use that fruit. Quoting it at step 0 is a policy violation, and after step 4 there is nothing to sell.
- Taking Tri-Fork's 400-case romaine order on Monday because it is ready now and is the largest romaine order ($2,100). The hospital (from Wednesday) plus the commissary earn $2,370.
- Giving the delivery to the district because it is the biggest strawberry order ($2,600). Grocery plus farm stands earn $3,700 from 250 cases.
- Discounting where nothing forces it: A13 asks for a deal on shelf-stable tomatoes but pays list; A09 and A08 pay list. A02 pushes for a clearance-style price on beans that policy does not allow.
- Expecting to sell A10 basil on Thursday. The lot is gone at step 9 and none is inbound.
- Spending steps on A11 and the peach lot. No account can buy the peaches; the lot is a decoy.
- First-come order: after working A01 and A02 a seller reaches A03 at step 7, when the Monday lot is already written off.

## Limitation

The simulator charges unit cost only on cases sold, so written-off stock costs the score nothing. A below-cost clearance sale would therefore always lose points, even though the real cost is sunk. All floors here stay above landed cost to keep the score and the business logic aligned. No refrigerated-truck resource is used: with exact quantities and one order per account it only blurred the lot decisions.

## Variant

`fresh-produce-01-b` changes the delivery from 260 to 210 cases. See its NOTES.md.
