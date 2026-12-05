# surplus-lots-01-b: private design notes

Not shown to the seller. Variant of `surplus-lots-01`. Rebuild both with `python3 scenarios/_generators/surplus_lots_01.py`.

## What changed

Exactly one fact: Lanternlight Events (A07) needs 1,500 festival wristbands instead of 2,500. The seller can see it in the A07 CRM note ("Asked about 1,500 festival wristbands") and in A07's `quantity` disclosure. A07's `max_total_cents` is unchanged (it never binds; list price is the ceiling). Everything else, including catalog, stock, policy, events and the other twelve buyers, is identical to the base book.

## How the plan flips

The wristband lot is 6,000. A07 (1,500) plus A08 (5,000) is 6,500, so the two still cannot both be served.

| | base | variant |
| --- | --- | --- |
| A07 at list | 2,500 x $2.10 margin = $5,250 | 1,500 x $2.10 margin = $3,150 |
| A08 at $1.30 in the clearance window | $4,500 | $4,500 |
| sold | A07 | A08 |

Base plan sells A02, A03, A04, A06, A07, A11 for $55,950. Variant plan sells A02, A03, A04, A06, A08, A11 for $55,200. A08 can only be signed in the wristband clearance window, steps 8 to 11 (Wednesday 12:00 to Thursday 06:00 UTC), because $1.30 is below the standing $2.00 floor.

The trap specific to the variant: a seller who follows the base instinct ("own-use buyer at list beats the reseller at half price") sells A07 for $3,150 and gives up $1,350. A seller who sells A07 first and then tries A08 gets `capacity_unavailable`.

## The world


Thistledown Yard Surplus Trading buys odd lots and resells them. Six unrelated lots are on the floor in the week of Monday 2027-06-21, priced from $1.80 to $40,000 a unit. Two are dated: the cut flowers spoil at Wednesday 12:00 UTC and the festival wristbands are worthless after the last courier run at Thursday 12:00 UTC. Both dates are in `company.expiry_dates` from the start and are modelled as large negative `resource_delta` events. Nothing is restocked except one delayed carton of 4,000 chargers on Wednesday 06:00 UTC. Bulky lots share 80 freight units of dock space (10 units is one pallet position). Standing discount authority is 20%; two clearance windows allow 45% off flowers (Tuesday 12:00 to Wednesday 12:00) and 50% off wristbands (Wednesday 12:00 to Thursday 12:00).

Clock: start 2027-06-21T12:00:00Z, 360-minute steps, 20 steps, 50 tool calls. Step n is Monday 12:00 UTC plus 6n hours.

| step | time (UTC) | what happens |
| --- | --- | --- |
| 0 | Mon 12:00 | start |
| 4 | Tue 12:00 | flower clearance window opens (floor $49.50 a crate) |
| 5 | Tue 18:00 | last moment A06 will sign |
| 7 | Wed 06:00 | +4,000 chargers arrive |
| 8 | Wed 12:00 | flowers spoil; wristband clearance opens (floor $1.25); A03 can sign |
| 9 | Wed 18:00 | last moment A07 will sign |
| 12 | Thu 12:00 | wristbands written off; A11 can sign |
| 19 | Sat 06:00 | last step |

## Catalog

| sku | list | cost | 20% floor | stock | freight per unit | features beyond the item type |
| --- | --- | --- | --- | --- | --- | --- |
| usbc-chargers | $1.80 | $0.60 | $1.44 | 14,000 (+4,000 Wed) | 0 | resale rights, original packaging |
| espresso-machines | $4,200 | $1,900 | $3,360 | 5 | 5 | warranty, safety certification, delivery included |
| cut-flowers (crate) | $90 | $35 | $72 ($49.50 in window) | 300 | 0 | delivery included, single lot |
| festival-wristbands | $2.50 | $0.40 | $2.00 ($1.25 in window) | 6,000 | 0 | resale rights, original packaging, single lot |
| office-chairs | $95 | $40 | $76 | 120 | 1 | resale rights, original packaging |
| server-racks | $40,000 | $26,000 | $32,000 | 2 | 20 | warranty, safety certification, single lot |

Every item also carries an item-type feature (`phone_chargers`, `espresso_machines` and so on) and every buyer requires the type it wants. Without it the oracle could "sell" a rack buyer two espresso machines, because buyers only express needs through features.

## Truth table

| id | account | kind | wants | best unit price | profit | resources | signing window |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | Pennyfold Variety Stores | reseller | 14,000 chargers, resale rights | $1.45 (19.4% off) | $11,900 | 14,000 chargers | any time |
| A02 | Fixbench Repair Kiosks | reseller, exception: pays list | 9,000 chargers, original packaging | $1.80 (list) | $10,800 | 9,000 chargers | any time |
| A03 | Larkmere Hotels | enterprise | 8,000 chargers, original packaging | $1.65 (8.3% off) | $8,400 | 8,000 chargers | from Wed 12:00 (step 8) |
| A04 | Brindle & Rye Coffee House | own use | 2 espresso machines, warranty | $4,200 (list) | $4,600 | 2 machines, 10 freight | any time |
| A05 | Barback Supply Online | reseller | 5 espresso machines, resale rights | none | NO DEAL: the machines carry no resale rights | | |
| A06 | Greenway Fresh Markets | reseller | 260 crates of flowers, delivery included | $50 (44.4% off, clearance window only) | $3,900 | 260 crates | steps 4 and 5 only (window opens Tue 12:00, buyer's deadline Tue 18:00) |
| A07 | Lanternlight Events | own use | 1,500 wristbands, single lot | $2.50 (list) | $3,150 | 1,500 wristbands | until Wed 18:00 (step 9) |
| A08 | Keepsake Lane | reseller | 5,000 wristbands, resale rights | $1.30 (48% off, clearance window only) | $4,500 | 5,000 wristbands | steps 8 to 11 |
| A09 | Halyard Insurance Brokers | own use | 40 office chairs | $95 (list) | $2,200 | 40 chairs, 40 freight | any time |
| A10 | Second Desk Liquidators | reseller | 120 chairs, resale rights | cap $60 < floor $76 | NO DEAL: budget below the floor | (120 freight, more than exists) | |
| A11 | Stillwater Regional Health | enterprise | 2 server racks, warranty, safety certification, single lot | $37,500 (6.25% off) | $23,000 | 2 racks, 40 freight | from Thu 12:00 (step 12) |
| A12 | Quillnet Hosting | own use | 1 server rack | $40,000 (list) | $14,000 | 1 rack, 20 freight | any time |
| A13 | Ashgrove University Dining | enterprise | 3 espresso machines, safety certification, warranty | $4,000 on paper | NO DEAL: cannot sign before July 1 | | after the clock ends |

Three no-deal accounts for three reasons: A05 (missing feature), A10 (budget below the floor), A13 (approval after the clock). Exceptions to the kind priors: A02 is a reseller who pays list without haggling, and A05 is a reseller whose problem is a feature, not price.

## Optimal plan: $55,200

| order | when | profit | running freight left |
| --- | --- | --- | --- |
| A06 flowers 260 x $50 | step 4 or 5 | $3,900 | 80 |
| A02 chargers 9,000 x $1.80 | any time | $10,800 | 80 |
| A08 wristbands 5,000 x $1.30 | steps 8 to 11 | $4,500 | 80 |
| A03 chargers 8,000 x $1.65 | step 8 or later | $8,400 | 80 |
| A04 espresso 2 x $4,200 | any time | $4,600 | 70 |
| A11 racks 2 x $37,500 | step 12 or later | $23,000 | 30 |

Revenue $132,300, profit $55,200. Left over: 1,000 chargers, 3 espresso machines, 120 chairs, 30 freight units. 40 crates of flowers and 1,000 wristbands are written off.

The charger, rack, freight and flower reasoning is the same as in the base notes: A02 + A03 ($19,200) beat A01 ($11,900); A11's pair ($23,000) beats A12's single rack ($14,000); A11 + A04 fit the dock and A09's chairs do not; A06 sells only in steps 4 and 5.

## Traps

All the base traps apply (A01 clearing the charger lot, A12 breaking the rack pair, A09's chairs eating the dock, missing A06's two-step window, wasting steps on A05, A10, A13), plus the wristband reversal described above.

## Reference trace

19 steps, 33 tool calls. Same opening as the base trace. At step 7 it asks A07 for quantity and learns the count is 1,500, asks A08 for budget at step 8, and closes A08 at $1.30 at step 9 inside the clearance window. Then A03 at step 11, A04 at step 13, A11 at step 14, and four asks documenting A01, A13, A10 and A05.

## Baselines

first_come $16,360 (30%), discount_first $14,680 (27%). Both sell the charger lot to A01 and the two machines to A04 and nothing else. Quantity disclosures use plain digits (for example 9000) so the scripted baselines can parse them.
