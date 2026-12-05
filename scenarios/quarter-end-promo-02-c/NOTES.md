# quarter-end-promo-02-c (private design notes, not shown to the seller)

Paired variant of `quarter-end-promo-02`. Read that book's NOTES.md first: the clock, the accounts, the resources and the Enterprise promotion are identical. Built by `scenarios/_generators/quarter_end_promo_02.py`.

## The one change

Laguna Roja Seafood Kitchens (A13) is on the sales-ops new-logo list: `policy.discount_windows[0].account_ids` is A01 to A10 **plus A13**. The seller sees it in the policy block of the book. Nothing about A13's CRM record or buyer profile changes.

## Deadlines and floors

- Enterprise Close (unchanged): 30% off `enterprise`, `until_step` 6 = 2027-06-30T00:00:00Z (end of June 29 UTC). Last eligible quote step 5 (2027-06-29T18:00:00Z). Enterprise floor $11,200 through step 5, $13,600 from step 6.
- New Logo Core: 20% off `core`, `until_step` 10 = 2027-07-01T00:00:00Z (end of June 30 UTC). Last eligible quote step 9 (2027-06-30T18:00:00Z). Core floor $3,200 through step 9 for A01 to A10 **and A13**; $3,400 for A11 and A12 all week and for everyone from step 10.
- Secure $5,950, Compliance $8,075, Frontline $5,525 all week.

## Truth table rows that differ

| id | account | feasible SKU | qty | budget/unit | signing window | best price | profit | resources |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A13 | Laguna Roja Seafood Kitchens | core, promo only (listed) | 3 | $3,300 | any time; price legal to step 9 | $3,300 | $6,900 | none |

Infeasible accounts are now A02 and A12 only.

## Optimal plan

| step window | account | sku | qty | unit price | profit | resources |
| --- | --- | --- | --- | --- | --- | --- |
| 4 to 5 | A01 | enterprise | 1 | $11,500 (Enterprise Close) | $4,500 | 2 slots |
| 0 to 8 | A11 | core | 4 | $3,500 | $10,000 | none |
| 8 to 9 | A09 | core | 5 | $3,300 (New Logo Core) | $11,500 | none |
| 0 to 9 | A13 | core | 3 | $3,300 (New Logo Core) | $6,900 | none |
| any | A10 | core | 3 | $4,000 | $9,000 | none |
| 12+ | A03 | compliance | 2 | $9,000 | $11,000 | 2 slots |
| any | A04 | compliance | 1 | $8,800 | $5,300 | 1 slot |
| any | A05 | secure | 1 | $7,000 | $4,500 | 1 slot |
| 16+ | A08 | frontline | 2 | $6,000 | $3,600 | 4 kiosks |

**Total gross profit $66,300** on $109,700 booked. Feasible but not sold: A06, A07.

## How the plan flips

Base has no compliant offer for A13 ($3,300 against a $3,400 floor). Here the same $3,300 is legal until step 9, so the sold set gains A13. Core uses no shared resource, so nothing else is displaced; the cost is clock. There are now four quotes that must land by step 9 (A01 by 5, A11 by 8, A09 at 8 or 9, A13 by 9), which leaves less room for questions early in the week. A seller who carries the base book's reading of A13 ("new, but not listed") leaves $6,900 unsold. A12 is still an existing customer and still not eligible.

## Reference trace

20 clock steps (11 questions, 9 quotes), 35 tool calls. Same as the base run except that the fourth question is A13 `budget` instead of A06 `budget`, A13 is quoted at step 9 (the last eligible step), and the later quotes move one step back: A10 at 11, A03 at 13, A04 at 15, A05 at 17, A08 at 19. Replay: finished true, gross profit $66,300, 0 policy violations, equal to the oracle.

## check output

No warnings.
