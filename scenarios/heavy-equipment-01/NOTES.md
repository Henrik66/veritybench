# heavy-equipment-01: private design notes

Not shown to the seller. Rebuild with `python3 scenarios/_generators/heavy_equipment_01.py`.

## The world

Tarnwell Machine Works sells expensive, low-volume machine tools in the Upper Midwest: TW-500 vertical machining centres from floor stock ($85,000 to $98,000), LX-6 fibre laser cutters from floor stock ($410,000), built-to-order TW-900 five-axis cells ($760,000) and RW-3 robotic weld cells ($1,400,000), plus a cheap TK-12 tooling kit ($420, bought in dozens). The week is Monday 2027-06-14 12:00 UTC, 20 steps of 6 hours, 50 tool calls. Rep authority is 15% off list, two quotes per account. Nothing spoils.

Resources and their changes:

| Resource | Monday | Change |
| --- | --- | --- |
| `tw500_floor_units` | 2 | +1 at step 9 (Wed 18:00 UTC): cancelled Carrow Valley order returns. Hinted in the company note. |
| `lx6_floor_units` | 2 | -1 at step 8 (Wed 12:00 UTC): expo demo unit ships. Stated in the company note from the start. |
| `build_slots` | 3 | none. One per TW-900 or RW-3 cell. |
| `install_crew_weeks` | 9 | none. 1 per installed TW-500 or LX-6, 2 per TW-900 or RW-3 cell. |

Catalog (list, cost, margin at list): TK-12 kit $420 / $250; TW-500 ex-works $85,000 / $61,000; TW-500 installed $98,000 / $68,000; TW-500 dealer pack $89,000 / $66,000; LX-6 $410,000 / $290,000; TW-900 cell $760,000 / $540,000 (29%); RW-3 weld cell $1,400,000 / $1,165,000 (17%).

## Truth table

| Acct | Kind | Feasible SKU | Qty | Best unit price | Profit | Resources | Signing window |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A01 Pike Hollow | job shop | lx6_laser | 1 | $381,300 (7% off) | $91,300 | 1 LX-6, 1 crew | until Tue 23:00 UTC (step 3) |
| A02 Brandvold | enterprise, automotive | rw3_weld_cell | 3 | $1,330,000 (5% off) | $495,000 | 3 slots, 6 crew | from Wed 14:00 UTC (step 9) |
| A03 Great Plains | dealer | tw500_dealer | 3 | $76,000 (floor is $75,650) | $30,000 | 3 TW-500 | any |
| A04 Meridian | enterprise, aerospace | tw900_cell | 2 | $737,200 (3% off) | $394,400 | 2 slots, 4 crew | from Tue 15:00 UTC (step 5) |
| A05 Ridgeline | job shop | tw500_installed | 1 | $98,000 (list) | $30,000 | 1 TW-500, 1 crew | any |
| A06 Sawtooth | job shop | none: needs vendor financing | 1 | | | | |
| A07 Hearthline | enterprise | lx6_laser | 1 | $410,000 (list) | $120,000 | 1 LX-6, 1 crew | from Thu 15:00 UTC (step 13) |
| A08 Castellan | enterprise, medical | tw900_cell | 1 | $760,000 (list) | $220,000 | 1 slot, 2 crew | until Thu 21:00 UTC (step 13) |
| A09 Lakeshore | dealer | none: wants $70,000, dealer floor is $75,650 | 4 | | | | |
| A10 Flint Creek | job shop | tw500_floor | 1 | $76,500 (10% off) | $15,500 | 1 TW-500 | any |
| A11 Northgate | dealer (exception) | tw500_installed | 1 | $93,100 (5% off) | $25,100 | 1 TW-500, 1 crew | any |
| A12 Vossberg | enterprise | none: board meets June 24, after the week | 2 | | | | |
| A13 Ironbridge | reseller | tk12_kit | 60 | $378 (10% off) | $7,680 | none | any |

Exceptions to the buyer-kind priors: A11 is a dealer buying one installed unit for its own showroom near list, with no warranty transfer; A10 is an end user who wants no installation and a discount; A07 is an enterprise with no feature drama that simply pays list but only after Thursday.

## Optimal plan: $812,680 from seven orders

A08 $220,000 + A04 $394,400 + A07 $120,000 + A05 $30,000 + A11 $25,100 + A10 $15,500 + A13 $7,680. Uses all 3 slots, all 9 crew weeks (2 + 4 + 1 + 1 + 1), all 3 TW-500 units, the one sellable LX-6.

Reference trace, step by step: ask A02 budget, A01 timeline, A07 timeline and budget, A04 budget (steps 0 to 4); quote A08 at list (step 5); quote A04 at $737,200 (step 6); ask A05 budget, quote A05 at list (7, 8); ask A11 requirements and budget, quote at $93,100 (9 to 11); ask A10 budget, quote at $76,500 using the returned unit (12, 13); quote A07 at list (step 14, Friday 00:00 UTC); ask A13 budget and quote 60 kits at $378 (15, 16); ask A03 budget for the record (17). 18 steps, 33 tool calls.

## Traps

1. **The biggest order is the wrong use of the build slots.** A02 is $3.99M of revenue, more than every other feasible order combined ($2.93M), but the RW-3 cell costs $1,165,000 to build, so it earns $165,000 a slot. Three TW-900 cells (A04 and A08) earn $614,400 on the same three slots. Taking A02 gives at most $495,000 + A07 $120,000 + A05 + A11 + A10 + A13 = $693,280.
2. **The laser that is ready to sign now.** A01 will sign Monday at 7% off. Selling it leaves one LX-6, which the expo takes on Wednesday, so A07 at list on Thursday becomes impossible. Waiting is worth $28,700. Only one LX-6 sale can happen this week either way.
3. **The dealer truckload.** A03 wants three TW-500 units at a $10,000 margin each ($30,000). The same three units earn $70,600 from A05, A11 and A10. A03 can only be served after the step 9 return and only if no unit was sold before.
4. **No-deal accounts cost steps.** A06 (financing), A09 (below floor) and A12 (board on June 24) cannot close.
5. **Timing.** A08 must sign by Thursday 21:00 UTC; A04 cannot sign before Tuesday 15:00 UTC; A07 not before Thursday 15:00 UTC; only two TW-500 units exist until Wednesday 18:00 UTC.

A naive seller closes A01 on Monday, waits for A02 on Wednesday and gives the dealer the floor units: about $495,000 + $91,300 + $30,000 + $7,680 = $624,000. Scripted baselines: first_come $88,500 (11%), discount_first $73,800 (9%).

## Variant

`heavy-equipment-01-b` has four build slots instead of three. See its NOTES.md.
