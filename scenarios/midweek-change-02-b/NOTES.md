# midweek-change-02-b: private design notes

Not shown to the seller. Paired variant of midweek-change-02. Read that folder's NOTES.md first for the truth table, step times and traps. Built by `scenarios/_generators/midweek_change_02.py`.

## What changed

One fact: the step-8 event that cuts Clinch Valley Mutual Insurance's budget (A02) is removed. A02 keeps max_total_cents 3,200,000 and its original disclosures, so Enterprise at $16,000 list for both offices is accepted from Thursday 17:00 UTC (steps 13+).

The other two events are unchanged: +2 implementation slots at step 5, Frontline list $6,500 to $5,600 at step 11.

The seller can discover the difference because no notice about A02 arrives, and A02's budget answer stays "we planned for your list price on both offices".

## How the plan flips

| | Base | This variant |
| --- | --- | --- |
| Slots (6) | A01 + A03 + A04 = $28,600 | A02 + A01 = $30,000 |
| Kiosks (6) | A05 = $3,600 | A05 = $3,600 |
| Core | A08, A09, A10 = $18,760 | same |
| Total | $50,960 | $52,360 |
| Sold | A01, A03, A04, A05, A08, A09, A10 | A01, A02, A05, A08, A09, A10 |

A02 comes in. A03 and A04 go out.

## Optimal plan step by step: $52,360

Revenue $92,960, cost $40,600. Slots left 0, kiosks left 0.

1. Steps 0 to 5: close A10 (core, 2 at $3,600, $5,200) before its Tue 22:00 UTC deadline.
2. Any step: close A08 (core, 3 at $3,520, $7,560) and A09 (core, 2 at $4,000 list, $6,000).
3. Step 5: two slots open, six in total. A02 (four slots, $18,000) now fits beside A01 (two slots, $12,000). Hold every slot: do not sell A03 or A04.
4. Step 9 or later: close A01 (compliance, 2 at $9,500 list, $12,000).
5. Step 11 or later: close A05 (frontline, 3 at $5,400, $3,600) once the Frontline list is $5,600.
6. Step 13 or later: close A02 (enterprise, 2 at $16,000 list, $18,000).

Slot check (6): A02 + A01 $30,000; A01 + A03 + A04 $28,600; A02 + A03 $27,000; A01 + A03 + A12 $25,860.

The reference trace uses 15 of 20 steps and 29 tool calls and reaches $52,360.

## Traps specific to this variant

- Selling A03 on Wednesday or A04 any time before Thursday, following Monday's plan. Either one takes two of the six slots and leaves A02 without the four it needs. The best total is then A01 + A03 + A04 at $28,600, which is $1,400 short.
- Discounting A02 out of caution. Its budget is list.

## Check warnings

None.
