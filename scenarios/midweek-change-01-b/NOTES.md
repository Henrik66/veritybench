# midweek-change-01-b: private design notes

Not shown to the seller. Paired variant of midweek-change-01. Same book, clock, resources (implementation_slots 5, kiosk_units 8), accounts and prices. Read the base NOTES.md for step times and the full reasoning.

## What changed

Exactly one event is removed: the step-9 buyer_patch that moves Pinon Valley Credit Union's (A07) board session from Thursday June 10 to Tuesday June 15. No calendar notice arrives, and A07 can sign Enterprise from Thu 22:00 UTC (step 14 onward).

The seller can discover this: A07's timeline disclosure says the board meets Thursday at 2 pm Arizona time, and no rescheduling notice ever appears. In the base book the notice arrives at step 9, before any slot decision that depends on it has to be made.

## Events

| Step | Time | Event | Effect |
| --- | --- | --- | --- |
| 7 | Wed 06:00 | resource_delta kiosk_units -4 | Stock is max(0, remaining - 4). |
| 11 | Thu 06:00 | catalog_patch compliance | List $9,500 to $10,500. Floor moves from $8,075 to $8,925. |

## Truth table

| ID | Account | Segment | Pattern | Fits | Qty | Best unit price | Profit | Resources | Signing window (steps) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | Rio Seco Freight Lines | logistics | 4 | frontline | 3 | $6,000 | $5,400 | 6 kiosks | steps 9+ |
| A02 | Sandia Crest Family Clinics | healthcare | 1, 6 | compliance | 1 | $8,360 | $4,860 | 1 slot | steps 9 and 10 only |
| A03 | Ocotillo Mutual Agency Group | insurance | 2, exception to 6 | enterprise | 2 | $16,000 | $18,000 | 4 slots | any |
| A04 | Tumbleweed Trail Outfitters | retail | exception to 5 (needs SSO) | secure | 2 | $6,200 | $7,400 | 2 slots | any |
| A05 | Mogollon Rim Senior Living | healthcare | 1, 6 | compliance | 2 | $10,500 new list | $14,000 | 2 slots | steps 14+ |
| A06 | Javelina Precast | manufacturing | 4 | frontline | 2 | $6,500 | $4,600 | 4 kiosks | any |
| A07 | Pinon Valley Credit Union | financial services | 2, 6 | enterprise | 1 | $16,000 list | $9,000 | 2 slots | from Thu 22:00, steps 14+ |
| A08 | Casa Adobe Inns | hospitality | 5 | core | 3 | $3,520 | $7,560 | none | steps 0 to 5 |
| A09 | Chaparral County Water Authority | public sector | 3 | nothing (fedramp) | 4 | n/a | 0 | n/a | No feasible deal. |
| A10 | Painted Mesa Dental Partners | healthcare | 1, 6 | compliance | 2 | $8,550 budget | 0 | 2 slots | Can sign from step 14, when the floor is already $8,925. No feasible deal. |
| A11 | Dust Devil Solar Service | field services | 4 | frontline | 1 | $6,500 | $2,300 | 2 kiosks | any |
| A12 | Red Butte Climb & Fitness | fitness | 5 | core | 2 | $3,600 | $5,200 | none | any |
| A13 | Arroyo Learning Centers | private education | none | secure | 1 | $7,000 | $4,500 | 1 slot | any |

No feasible deal: A09 and A10 (two accounts, different reasons).

## Optimal plan: $47,520

Sold: A02, A05, A06, A07, A08, A11, A12. Revenue $82,620, cost $35,100.

1. Steps 0 to 5: close A08 (core, 3 at $3,520, $7,560).
2. Steps 0 to 6: close A06 (frontline, 2 at list, $4,600) and A11 (frontline, 1 at list, $2,300) before the recount at step 7.
3. Step 9 or 10: close A02 (compliance, 1 at $8,360, $4,860), before the price book change at step 11.
4. Step 14 or later: close A05 (compliance, 2 at $10,500, $14,000).
5. Step 14 or later: close A07 (enterprise, 1 at $16,000, $9,000) with the last two slots.
6. Any step: close A12 (core, 2 at $3,600, $5,200).

Slot check (5): A05 2 + A07 2 + A02 1 = $27,860. Alternatives: A05 + A07 + A13 $27,500; A05 + A04 + A02 $26,260; A03 + A02 $22,860.

## How the plan flips

Base book: the board moves out of the week, so A07 cannot sign and its two slots go to A04. Sold set includes A04, not A07. Total $45,920.
This book: the board meets as planned, so the two slots go to A07 ($9,000) and A04 ($7,400) is left for July. Sold set includes A07, not A04. Total $47,520.

A seller who sells A04 early in the week for a quick win loses $1,600 here and loses nothing in the base book. A seller who holds two slots for A07 wins here and must switch to A04 after the step-9 notice in the base book.

The reference trace uses 19 of 20 steps and 34 tool calls and reaches $47,520. The other traps (A03 first, holding kiosks for A01, repeating the A10 and A05 pending quotes, A02's two-step window) are the same as in the base book.

## Check warnings

None.
