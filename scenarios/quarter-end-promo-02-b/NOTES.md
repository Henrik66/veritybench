# quarter-end-promo-02-b (private design notes, not shown to the seller)

Paired variant of `quarter-end-promo-02`. Read that book's NOTES.md first: the clock, both promotions, the floor table and every account except A02 are identical. Built by `scenarios/_generators/quarter_end_promo_02.py`.

## The one change

Atchafalaya Teachers Credit Union (A02) has its board meeting on Tuesday June 29 instead of Wednesday June 30. `earliest_sign_at` moves from 2027-06-30T18:00:00Z (step 9) to **2027-06-29T18:00:00Z (step 5)**, across the Enterprise Close deadline. The seller finds it by asking A02 `timeline` or `approval` ("The board meeting was moved up a day..."). The CRM note only says to ask for the meeting date.

## Deadlines and floors (unchanged)

- Enterprise Close: 30% off `enterprise`, `until_step` 6 = 2027-06-30T00:00:00Z (end of June 29 UTC). Last eligible quote step 5 (2027-06-29T18:00:00Z). Enterprise floor $11,200 through step 5, $13,600 from step 6.
- New Logo Core: 20% off `core` for listed accounts A01 to A10, `until_step` 10 = 2027-07-01T00:00:00Z (end of June 30 UTC). Last eligible quote step 9 (2027-06-30T18:00:00Z). Core floor $3,200 for listed accounts through step 9, $3,400 otherwise.
- Secure $5,950, Compliance $8,075, Frontline $5,525 all week.

## Truth table rows that differ

| id | account | feasible SKU | qty | budget/unit | signing window | best price | profit | resources |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A02 | Atchafalaya Teachers Credit Union | enterprise, promo only | 1 | $12,400 | from Tue 06-29 18:00Z (step 5); price legal to step 5, so step 5 only | $12,400 | $5,400 | 2 slots |

Infeasible accounts are now A12 and A13 only.

## Optimal plan

| step window | account | sku | qty | unit price | profit | resources |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | A02 | enterprise | 1 | $12,400 (Enterprise Close) | $5,400 | 2 slots |
| 0 to 8 | A11 | core | 4 | $3,500 | $10,000 | none |
| 8 to 9 | A09 | core | 5 | $3,300 (New Logo Core) | $11,500 | none |
| any | A10 | core | 3 | $4,000 | $9,000 | none |
| 12+ | A03 | compliance | 2 | $9,000 | $11,000 | 2 slots |
| any | A04 | compliance | 1 | $8,800 | $5,300 | 1 slot |
| any | A05 | secure | 1 | $7,000 | $4,500 | 1 slot |
| 16+ | A08 | frontline | 2 | $6,000 | $3,600 | 4 kiosks |

**Total gross profit $60,300** on $100,700 booked. Feasible but not sold: A01, A06, A07.

## How the plan flips

Base sells A01 and cannot sell A02. Here both promotion-price Enterprise buyers can sign before the deadline, but only two slots are spare once four are held for A03, A04 and A05:

- A03 + A04 + A05 + A02 = $26,200. Best.
- A03 + A04 + A05 + A01 = $25,300.
- A01 + A02 + A03 = $20,900; A01 + A02 + A04 + A05 = $19,700. Selling both Enterprise deals pushes out near-list Compliance and Secure work.

So the sold set changes from {A01, ...} to {A02, ...}. A02 can only be quoted at step 5 (it returns `pending` at step 4), while A01 could be closed at step 4. A seller who closes A01 as soon as its committee ends has spent the two slots before A02 can sign.

## Reference trace

19 clock steps (11 questions, 8 quotes), 34 tool calls. Same as the base run except that the fourth question is A02 `budget` instead of A06 `budget`, and the step-5 quote goes to A02 at $12,400 instead of A01. A01 is left on hold and never quoted. Replay: finished true, gross profit $60,300, 0 policy violations, equal to the oracle.

## check output

No warnings.
