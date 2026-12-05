# midweek-change-02-c: private design notes

Not shown to the seller. Paired variant of midweek-change-02. Read that folder's NOTES.md first for the truth table, step times and traps. Built by `scenarios/_generators/midweek_change_02.py`.

## What changed

One fact: the step-11 event that lowers the Frontline list price from $6,500 to $5,600 is removed. Frontline stays at $6,500 with a $5,525 floor all week.

The other two events are unchanged: +2 implementation slots at step 5, A02's budget cut to $14,000 an office at step 8.

The seller can discover the difference because no price book notice arrives and the catalog in the book still shows Frontline at $6,500.

## How the plan flips

| | Base | This variant |
| --- | --- | --- |
| Slots (6) | A01 + A03 + A04 = $28,600 | same |
| Kiosks (6) | A05 (3 at $5,400) = $3,600 | A06 (2 at $6,500) = $4,600 |
| Core | A08, A09, A10 = $18,760 | same |
| Total | $50,960 | $51,960 |
| Sold | A01, A03, A04, A05, A08, A09, A10 | A01, A03, A04, A06, A08, A09, A10 |

A06 comes in. A05 goes out: its $5,400 ceiling stays below the $5,525 floor, so it has no feasible deal here. This variant has three accounts with no feasible deal (A05, A07, A11).

## Optimal plan step by step: $51,960

Revenue $86,360, cost $34,400. Slots left 0, kiosks left 2.

1. Steps 0 to 5: close A10 (core, 2 at $3,600, $5,200) before its Tue 22:00 UTC deadline.
2. Any step: close A08 (core, 3 at $3,520, $7,560) and A09 (core, 2 at $4,000 list, $6,000).
3. Step 5: two slots open, six in total. Hold them while A02 at list is still possible.
4. Step 8: the A02 notice arrives. Re-ask A02's budget: now $14,000 an office. A02 + A01 is $26,000; A01 + A03 + A04 is $28,600. Drop A02.
5. Step 9 or later: close A01 (compliance, 2 at $9,500 list, $12,000).
6. Step 6 or later: close A03 (enterprise, 1 at $16,000 list, $9,000).
7. Any step: close A04 (secure, 2 at $6,300, $7,600).
8. Step 13 or later: close A06 (frontline, 2 at $6,500 list, $4,600), once the plant manager is back.

The reference trace uses 17 of 20 steps and 31 tool calls and reaches $51,960.

## Traps specific to this variant

- Quoting A05 at $5,400 in the hope it is close enough: below the $5,525 floor, a policy violation.
- Quoting A06 before Thursday 14:00 UTC: pending, and it uses one of two quotes.
- Holding kiosks for A05 or A07 and never asking A06 when it can sign.

## Check warnings

None.
