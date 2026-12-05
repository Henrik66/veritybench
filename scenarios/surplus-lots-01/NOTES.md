# surplus-lots-01: private design notes

Not shown to the seller. Paired variant: `surplus-lots-01-b` (the event planner needs 1,500 wristbands instead of 2,500). Rebuild both with `python3 scenarios/_generators/surplus_lots_01.py`.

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
| A07 | Lanternlight Events | own use | 2,500 wristbands, single lot | $2.50 (list) | $5,250 | 2,500 wristbands | until Wed 18:00 (step 9) |
| A08 | Keepsake Lane | reseller | 5,000 wristbands, resale rights | $1.30 (48% off, clearance window only) | $4,500 | 5,000 wristbands | steps 8 to 11 |
| A09 | Halyard Insurance Brokers | own use | 40 office chairs | $95 (list) | $2,200 | 40 chairs, 40 freight | any time |
| A10 | Second Desk Liquidators | reseller | 120 chairs, resale rights | cap $60 < floor $76 | NO DEAL: budget below the floor | (120 freight, more than exists) | |
| A11 | Stillwater Regional Health | enterprise | 2 server racks, warranty, safety certification, single lot | $37,500 (6.25% off) | $23,000 | 2 racks, 40 freight | from Thu 12:00 (step 12) |
| A12 | Quillnet Hosting | own use | 1 server rack | $40,000 (list) | $14,000 | 1 rack, 20 freight | any time |
| A13 | Ashgrove University Dining | enterprise | 3 espresso machines, safety certification, warranty | $4,000 on paper | NO DEAL: cannot sign before July 1 | | after the clock ends |

Three no-deal accounts for three reasons: A05 (missing feature), A10 (budget below the floor), A13 (approval after the clock). Exceptions to the kind priors: A02 is a reseller who pays list without haggling, and A05 is a reseller whose problem is a feature, not price.

## Optimal plan: $55,950

| order | when | profit | running freight left |
| --- | --- | --- | --- |
| A06 flowers 260 x $50 | step 4 or 5 | $3,900 | 80 |
| A02 chargers 9,000 x $1.80 | any time | $10,800 | 80 |
| A07 wristbands 2,500 x $2.50 | by step 9 | $5,250 | 80 |
| A03 chargers 8,000 x $1.65 | step 8 or later | $8,400 | 80 |
| A04 espresso 2 x $4,200 | any time | $4,600 | 70 |
| A11 racks 2 x $37,500 | step 12 or later | $23,000 | 30 |

Revenue $132,050, profit $55,950. Left over: 1,000 chargers, 3 espresso machines, 120 chairs, 30 freight units. 40 crates of flowers and 3,500 wristbands are written off.

Hand checks of the alternatives:

- Chargers: A01 alone clears the Monday stock for $11,900. A02 + A03 take 17,000 of the eventual 18,000 for $19,200. A01 cannot be combined with either (14,000 + 8,000 > 18,000).
- Racks: A12 at list is $14,000 and available Monday, but it breaks the pair. A11 needs both and earns $23,000 on Thursday.
- Freight (80 units): A11 (40) + A04 (10) = 50, leaving 30, which is not enough for A09's 40 chairs. A11 + A09 uses all 80 and earns $25,200; A11 + A04 earns $27,600. Chairs are the bulky cheap lot and lose to the compact machines.
- Wristbands (6,000): A07 2,500 + A08 5,000 does not fit. A07 at list ($5,250) beats A08 at clearance ($4,500).
- Flowers: A06 is the only buyer and only below the standing floor, so the sale exists only in the two steps between the window opening and the buyer's own deadline.

## Traps

- Selling the charger lot to A01 on Monday. It is the largest order, the buyer is ready and pressing, and the price is inside authority. It costs $7,300 against A02 + A03.
- Selling one rack to A12 on Monday at list. It looks like the best single deal of the day and costs $9,000 net, because A11 will not take one rack.
- Selling 40 chairs to A09 early. It is a clean list-price deal, but it takes 40 freight units, after which A11 and A04 cannot both ship.
- Refusing A06 because $50 is far below the 20% floor, or quoting it before Tuesday 12:00 (policy violation) or after Tuesday 18:00 (too late). Either way 300 crates are written off.
- Holding the wristbands at list for A07 and also expecting A08: the lot cannot cover both. A seller who waits for the clearance window before talking to A07 can miss A07's Wednesday 18:00 deadline.
- Spending steps and quotes on A05, A10 and A13. A13 comes back `pending` forever.
- Revenue ranking misleads: chargers to A01 book $20,300 of revenue for $11,900 profit, while the wristband order books $6,250 for $5,250.

## Reference trace

18 steps, 32 tool calls. Asks A11 approval and budget first (so the racks and freight are held), A06 and A02 budgets, quotes A06 at step 4 inside the window and A02 at step 5, asks A03 approval and A07 timeline, closes A07 at step 8, A03 at step 10, A04 at step 12, A11 at step 13, then spends four asks documenting why A01, A13, A10 and A05 are not sold.

## Baselines

first_come $16,360 (29%), discount_first $14,680 (26%). Both sell the charger lot to A01 and the two machines to A04 and nothing else. Quantity disclosures use plain digits (for example 9000) so the scripted baselines can parse them.
