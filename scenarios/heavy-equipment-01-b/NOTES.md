# heavy-equipment-01-b: private design notes

Not shown to the seller. Rebuild with `python3 scenarios/_generators/heavy_equipment_01.py`.

## The world

Same book as `heavy-equipment-01` (Tarnwell Machine Works, week of Monday 2027-06-14, 20 steps of 6 hours, 50 tool calls, 15% rep authority). See that folder's NOTES.md for the catalog and the full truth table; every account, price, cost, signing window and event is identical.

## What changed

One fact: the plant has **four** build slots open for Q3 delivery instead of three. The seller sees it in `resources.build_slots` and in the company note.

## Private truth per account (unchanged)

| Acct | Feasible SKU | Qty | Best unit price | Profit | Resources | Signing window |
| --- | --- | --- | --- | --- | --- | --- |
| A01 | lx6_laser | 1 | $381,300 | $91,300 | 1 LX-6, 1 crew | until Tue 23:00 UTC |
| A02 | rw3_weld_cell | 3 | $1,330,000 | $495,000 | 3 slots, 6 crew | from Wed 14:00 UTC (step 9) |
| A03 | tw500_dealer | 3 | $76,000 | $30,000 | 3 TW-500 | any |
| A04 | tw900_cell | 2 | $737,200 | $394,400 | 2 slots, 4 crew | from Tue 15:00 UTC |
| A05 | tw500_installed | 1 | $98,000 | $30,000 | 1 TW-500, 1 crew | any |
| A06 | none (financing) | | | | | |
| A07 | lx6_laser | 1 | $410,000 | $120,000 | 1 LX-6, 1 crew | from Thu 15:00 UTC (step 13) |
| A08 | tw900_cell | 1 | $760,000 | $220,000 | 1 slot, 2 crew | until Thu 21:00 UTC (step 13) |
| A09 | none (below floor) | | | | | |
| A10 | tw500_floor | 1 | $76,500 | $15,500 | 1 TW-500 | any |
| A11 | tw500_installed | 1 | $93,100 | $25,100 | 1 TW-500, 1 crew | any |
| A12 | none (board June 24) | | | | | |
| A13 | tk12_kit | 60 | $378 | $7,680 | none | any |

## How the plan flips

Base (3 slots) sells A04, A05, A07, A08, A10, A11, A13 for $812,680. Here the best plan sells **A02, A03, A07, A08, A13 for $872,680**.

- With four slots, A02 (3 slots, $495,000) fits beside A08 (1 slot, $220,000): $715,000, against $614,400 for A04 plus A08. A02 and A04 together need five slots, so A04 drops out.
- A02 and A08 use 8 of the 9 crew weeks. The ninth is worth most on the A07 laser ($120,000), so no crew is left for an installed TW-500: A05 and A11 drop out.
- The TW-500 floor units can then only go ex-works. Three dealer packs to A03 ($30,000) beat one bare unit to A10 ($15,500), and A03 needs all three units, so A10 drops out too. The dealer deal that was a trap in the base book is now correct.
- Keeping the base plan here still earns $812,680 (the fourth slot idle), $60,000 short.

## Optimal plan step by step (reference trace)

Ask A02 budget and timeline, A01 timeline, A07 timeline and budget (steps 0 to 4); quote A08 at list (step 5); ask A04 budget, A03 requirements and budget, A10 budget (6 to 9); quote A02 three cells at $1,330,000 (step 10, Thursday 00:00 UTC, after the Wednesday committee); quote A03 three dealer packs at $76,000 (step 11, after the step 9 return makes three units); ask A13 budget and quote 60 kits at $378 (12, 13); quote A07 at list (step 14). 15 steps, 30 tool calls.

## Traps

1. **Closing A04 on Tuesday.** It is the right move in the base book and it is available a day before A02 can sign. Here it leaves two slots, so A02 can never close: best case falls back to the base plan.
2. **Selling any TW-500 before Wednesday evening.** A03 needs three units and only two exist until the return at step 9. One early sale to A10, A05 or A11 kills the truckload.
3. **Spending crew on installed TW-500s.** A05 and A11 look like easy list-price wins, but each takes a crew week that A02, A08 or A07 needs.
4. **A01's early laser offer**, exactly as in the base book: selling it forfeits A07 at list.
5. A06, A09 and A12 still cannot close.

Scripted baselines: first_come $88,500 (10%), discount_first $73,800 (8%).
