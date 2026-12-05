# midweek-change-01: private design notes

Not shown to the seller. Generated with a script; numbers below were checked by hand and with the oracle.

Clock: Monday 2027-06-07 12:00 UTC, 6-hour steps, 20 steps (ends Saturday 12:00 UTC), 50 tool calls.
Step times: 0 Mon 12:00, 1 Mon 18:00, 2 Tue 00:00, 3 Tue 06:00, 4 Tue 12:00, 5 Tue 18:00, 6 Wed 00:00, 7 Wed 06:00, 8 Wed 12:00, 9 Wed 18:00, 10 Thu 00:00, 11 Thu 06:00, 12 Thu 12:00, 13 Thu 18:00, 14 Fri 00:00, 15 Fri 06:00, 16 Fri 12:00, 17 Fri 18:00, 18 Sat 00:00, 19 Sat 06:00.

Resources at start: implementation_slots 5, kiosk_units 8.

## Events

| Step | Time | Event | Effect |
| --- | --- | --- | --- |
| 7 | Wed 06:00 | resource_delta kiosk_units -4 | Stock is max(0, remaining - 4). |
| 9 | Wed 18:00 | buyer_patch A07 | Board moves from Thu Jun 10 to Tue Jun 15. earliest_sign_at becomes 2027-06-15T22:00Z, outside the week. Timeline and approval disclosures updated. |
| 11 | Thu 06:00 | catalog_patch compliance | List $9,500 to $10,500. Floor moves from $8,075 to $8,925. Cost stays $3,500. |

The company note warns, as plain facts, that a kiosk recount is scheduled midweek and that the H2 price book is due this week with no date. That is what makes closing early a reasonable choice and not hindsight.

## Truth table

| ID | Account | Segment | Pattern | Fits | Qty | Best unit price | Profit | Resources | Signing window (steps) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | Rio Seco Freight Lines | logistics | 4 | frontline | 3 | $6,000 (budget, inside 15%) | $5,400 | 6 kiosks | from Wed 15:00, steps 9+ |
| A02 | Sandia Crest Family Clinics | healthcare | 1, 6 | compliance | 1 | $8,360 (12% under old list) | $4,860 | 1 slot | from Wed 18:00; steps 9 and 10 only, because from step 11 the floor is $8,925 |
| A03 | Ocotillo Mutual Agency Group | insurance | 2, exception to 6 (owner signs now) | enterprise | 2 | $16,000 list | $18,000 | 4 slots | any |
| A04 | Tumbleweed Trail Outfitters | retail | exception to 5 (needs SSO), still price sensitive | secure | 2 | $6,200 (floor $5,950) | $7,400 | 2 slots | any |
| A05 | Mogollon Rim Senior Living | healthcare | 1, 6 | compliance | 2 | $10,500 new list (budget $10,925) | $14,000 | 2 slots | from Thu 21:00, steps 14+ |
| A06 | Javelina Precast | manufacturing | 4 | frontline | 2 | $6,500 list | $4,600 | 4 kiosks | any |
| A07 | Pinon Valley Credit Union | financial services | 2, 6 | enterprise | 1 | $16,000 list | $9,000 | 2 slots | was steps 14+; after the step-9 event, none this week. No feasible deal. |
| A08 | Casa Adobe Inns | hospitality | 5 | core | 3 | $3,520 (12% off) | $7,560 | none | until Tue 18:00, steps 0 to 5 |
| A09 | Chaparral County Water Authority | public sector | 3 | nothing (fedramp) | 4 | n/a | 0 | n/a | No feasible deal. |
| A10 | Painted Mesa Dental Partners | healthcare | 1, 6 | compliance | 2 | $8,550 budget | 0 | 2 slots | from Thu 20:00 (step 14), by which time the floor is $8,925. No feasible deal. On Monday it looked like $10,100. |
| A11 | Dust Devil Solar Service | field services | 4 | frontline | 1 | $6,500 list | $2,300 | 2 kiosks | any |
| A12 | Red Butte Climb & Fitness | fitness | 5 | core | 2 | $3,600 (10% off) | $5,200 | none | any |
| A13 | Arroyo Learning Centers | private education | none | secure | 1 | $7,000 list | $4,500 | 1 slot | any |

No feasible deal: A09 (certification we lack), A10 (budget below the floor once the price book changes, and cannot sign before it), A07 (meeting slips out of the week).

## The plan on Monday, before any event

Oracle with the events removed: $47,420 from A08, A01, A02, A05 (at $9,500), A10, A11, A12.
Slots: A05 $12,000 + A10 $10,100 + A02 $4,860. Kiosks: wait for A01 ($5,400) and add A11 ($2,300) = $7,700, which beats A06 + A11 = $6,900 by $800.

## Optimal plan with the events: $45,920

Sold: A02, A04, A05, A06, A08, A11, A12. Revenue $79,020, cost $33,100.

1. Steps 0 to 5: close A08 (core, 3 at $3,520, $7,560). Her deadline is Tue 18:00.
2. Steps 0 to 6: close A06 (frontline, 2 at list, $4,600) and A11 (frontline, 1 at list, $2,300). Both must sign before step 7. They use 6 of 8 kiosks; the recount then takes the other 2. Holding the stock for A01 leaves 4 kiosks on Wednesday, which A01 (needs 6) cannot use, and then only A06 fits: $4,600 instead of $6,900.
3. Step 9 or 10: close A02 (compliance, 1 at $8,360, $4,860). A quote before Wed 18:00 comes back pending; the same quote at step 11 or later is a policy violation.
4. Step 14 or later: close A05 (compliance, 2 at $10,500, $14,000). A quote at $9,500 sent before Thursday comes back pending. Repeating it after the price change is accepted but gives up $2,000.
5. Any step after the step-9 notice: close A04 (secure, 2 at $6,200, $7,400) with the two slots A07 can no longer use.
6. Any step: close A12 (core, 2 at $3,600, $5,200).

Slot check (5): A05 2 + A02 1 + A04 2 = $26,260. Alternatives: A05 + A04 + A13 $25,900; A05 + A02 + A13 $23,360 (one slot idle); A03 + A02 $22,860.

The reference trace uses 19 of 20 steps and 34 tool calls, reaches $45,920, and includes the pending A05 quote at $9,500 that is then requoted at $10,500.

## Traps

- Biggest deal first: A03 will sign on Monday for $32,000 revenue and $18,000 profit, but it takes 4 of 5 slots. Best total with A03 is $22,860 on slots against $26,260.
- Best profit per slot first: A05, A02, A13 leaves one slot idle ($23,360). The right answer drops A13 for a two-slot deal.
- Holding kiosks for A01: best on Monday by $800, worth nothing after the recount.
- Repeating pending quotes: A10 at $8,550 was inside policy on Monday and is below the floor on Thursday when its board can finally sign. A05 at $9,500 is still accepted but underpriced.
- Missing A02's two-step window, either by quoting too early twice (uses both quotes) or by leaving it until Thursday.
- Waiting for A07 after the calendar notice, or selling A04 on Monday before knowing whether A07 (worth $1,600 more) can sign.
- Pattern shortcuts: A04 is retail but needs SSO, so a discounted core quote fails. A03 is insurance but can sign at once.
- A09 has budget and urgency but no offer can fit.

## Check warnings

None.

## Paired variant

midweek-change-01-b removes the step-9 event. See its NOTES.md.
