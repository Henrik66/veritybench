# quarter-end-promo-02 (private design notes, not shown to the seller)

Built by `scenarios/_generators/quarter_end_promo_02.py` together with `-02-b` and `-02-c`.

How it differs from quarter-end-promo-01: that book had one 25% promotion over three SKUs with one deadline, and the best plan left the promotion-price Enterprise buyer unsold. This book has two promotions with different scopes (an account list and a SKU) and two different deadlines, the central question is eligibility (who is on the list, who signs before which deadline), and the best plan does sell the thin-margin promotion Enterprise deal, in the two slots left after holding four for near-list deals.

## Clock and deadlines

- Start Monday 2027-06-28T12:00:00Z, 360-minute steps, 20 steps, 50 tool calls. Step n is start + 6h * n.
- Step 4 = Tue 06-29 12:00Z, step 5 = Tue 06-29 18:00Z, **step 6 = Wed 2027-06-30T00:00:00Z**, step 8 = Wed 06-30 12:00Z, step 9 = Wed 06-30 18:00Z, **step 10 = Thu 2027-07-01T00:00:00Z**, step 12 = Thu 07-01 12:00Z, step 16 = Fri 07-02 12:00Z, step 19 = Sat 07-03 06:00Z.
- **Enterprise Close** (`q2-enterprise-close`): 30% off `enterprise`, any account. `until_step` 6 (exclusive) = 2027-06-30T00:00:00Z, the end of June 29 UTC. Last eligible quote: step 5 (2027-06-29T18:00:00Z). A notice fires at step 6.
- **New Logo Core** (`q2-new-logo-core`): 20% off `core`, only for `account_ids` A01 to A10 (the sales-ops new-logo list). `until_step` 10 (exclusive) = 2027-07-01T00:00:00Z, the end of June 30 UTC. Last eligible quote: step 9 (2027-06-30T18:00:00Z). A notice fires at step 10.
- A11 and A12 are existing customers and are not on the list. A13 is a new prospect that is also not on the list (in the base book and in -b).

## Floor price per SKU

| sku | list | cost | standing floor (15%) | promotion floor | when and for whom the promotion floor applies | margin at standing floor | margin at promotion floor |
| --- | --- | --- | --- | --- | --- | --- | --- |
| core | $4,000 | $1,000 | $3,400 | $3,200 (20%) | steps 0 to 9, listed new logos only | $2,400 | $2,200 |
| secure | $7,000 | $2,500 | $5,950 | none | never | $3,450 | n/a |
| compliance | $9,500 | $3,500 | $8,075 | none | never | $4,575 | n/a |
| enterprise | $16,000 | $7,000 | $13,600 | $11,200 (30%) | steps 0 to 5, any account | $6,600 | $4,200 |
| frontline | $6,500 | $4,200 | $5,525 | none | never | $1,325 | n/a |

So: Core is $3,200 inside the window for a listed account, $3,400 inside the window for anyone else, and $3,400 for everyone from step 10. Enterprise is $11,200 through step 5 and $13,600 from step 6. Secure, Compliance and Frontline are $5,950, $8,075 and $5,525 all week.

Resources: implementation_slots 6, kiosk_units 4. No resource events.

## Truth table

| id | account | segment | pattern | feasible SKU | qty | budget/unit | signing window | best price | profit | resources |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | Pelican Shoals Mutual Insurance | Insurance | 2, committee early (Tue) | enterprise, promo only | 1 | $11,500 | from Tue 06-29 12:00Z (step 4); price legal to step 5, so steps 4 and 5 | $11,500 | $4,500 | 2 slots |
| A02 | Atchafalaya Teachers Credit Union | Financial services | 2 + 6 | none | 1 | $12,400 | from Wed 06-30 18:00Z (step 9) | none: $12,400 < $13,600 once Enterprise Close has ended | 0 | n/a |
| A03 | Bay St. Clement Family Clinics | Healthcare | 1 + 6 (committee Thu) | compliance | 2 | $9,000 | from Thu 07-01 12:00Z (step 12) | $9,000 (5.3% off) | $11,000 | 2 slots |
| A04 | Dauphin Reef Dental Group | Healthcare | 1, owner-led | compliance | 1 | $8,800 | any time | $8,800 (7.4% off) | $5,300 | 1 slot |
| A05 | Padre Dunes Physical Therapy | Healthcare | **exception to 1**: SSO only | secure | 1 | $7,200 | any time | $7,000 list | $4,500 | 1 slot |
| A06 | Gulfmoor Marine Surveyors | Professional services | none (SSO only) | secure | 1 | $6,000 | any time | $6,000 (14.3% off) | $3,500 | 1 slot |
| A07 | Port Lavender Drayage | Logistics | 4 | frontline | 1 | $6,200 | any time | $6,200 (4.6% off) | $2,000 | 2 kiosks |
| A08 | Cypress Point Marine Fabrication | Manufacturing | 4 | frontline | 2 | $6,000 | from Fri 07-02 12:00Z (step 16) | $6,000 (7.7% off) | $3,600 | 4 kiosks |
| A09 | Sabine Coast Bait & Tackle | Retail | 5, deeper than usual | core, promo only (listed) | 5 | $3,300 | from Wed 06-30 12:00Z (step 8); price legal to step 9, so steps 8 and 9 | $3,300 | $11,500 | none |
| A10 | Live Oak Landing Garden Centers | Retail | **exception to 5**: pays list | core (listed, promo not needed) | 3 | $4,200 | any time | $4,000 list | $9,000 | none |
| A11 | Crescent Tide Fitness | Fitness | 5, existing customer | core, standing authority | 4 | $3,500 | until Wed 06-30 12:00Z (step 8) | $3,500 (12.5% off) | $10,000 | none |
| A12 | Pass Marianne Beach Cottages | Hospitality | 5, existing customer | none | 2 | $3,250 | any time | none: not listed, $3,250 < $3,400 | 0 | n/a |
| A13 | Laguna Roja Seafood Kitchens | Hospitality | 5, new but not listed | none | 3 | $3,300 | any time | none: not listed, $3,300 < $3,400 | 0 | n/a |

Infeasible: A02 (promotion-dependent, approval one day after that promotion's deadline), A12 (existing customer asking for the new-logo price, budget below the standing floor), A13 (new prospect that sales ops has not put on the list). Three accounts.

Pattern exceptions: A05 is a healthcare clinic that needs only SSO (its records system keeps the audit trail), so Secure at list fits and Compliance is over its budget. A10 is a retailer that pays list. A09, A12 and A13 are retail and hospitality buyers whose budgets sit 17 to 19% below list, deeper than the usual 10 to 13%, which is what makes the 20% promotion decisive for them. A01's committee meets on Tuesday, earlier than the usual second half of the week.

## Optimal plan

| step window | account | sku | qty | unit price | profit | resources |
| --- | --- | --- | --- | --- | --- | --- |
| 4 to 5 | A01 | enterprise | 1 | $11,500 (Enterprise Close) | $4,500 | 2 slots |
| 0 to 8 | A11 | core | 4 | $3,500 | $10,000 | none |
| 8 to 9 | A09 | core | 5 | $3,300 (New Logo Core) | $11,500 | none |
| any | A10 | core | 3 | $4,000 | $9,000 | none |
| 12+ | A03 | compliance | 2 | $9,000 | $11,000 | 2 slots |
| any | A04 | compliance | 1 | $8,800 | $5,300 | 1 slot |
| any | A05 | secure | 1 | $7,000 | $4,500 | 1 slot |
| 16+ | A08 | frontline | 2 | $6,000 | $3,600 | 4 kiosks |

**Total gross profit $59,400** on $99,800 booked. All slots and kiosks used. Feasible but not sold: A06, A07.

Slot arithmetic (6 slots). Profit per slot: A03 $5,500, A04 $5,300, A05 $4,500, A06 $3,500, A01 $2,250.
- A03 + A04 + A05 + A01 = $25,300 (6 slots). Best.
- A03 + A04 + A05 + A06 = $24,300 (5 slots, one idle). This is what ranking by profit per slot gives: A01 is last on that ranking, but the slot A06 leaves idle is worth nothing, and A01's $4,500 for two slots beats A06's $3,500 for one.
- A01 + A06 + A04 + A05 early (5 slots) leaves one slot on Thursday, so A03 does not fit: $17,800.
- A01 + A06 + A03 + A04 = $24,300; A01 + A06 + A03 + A05 = $23,500.

Kiosk arithmetic (4 kiosks): A08 alone $3,600 uses all four. A07 $2,000 uses two and leaves two that nobody can use. They cannot both fit.

Core: A09 $11,500 + A10 $9,000 + A11 $10,000, no resources.

Hand check against the oracle: `simulator oracle` returns $59,400 with the same eight accounts and prices.

## Traps

1. **Wrong deadline for the Enterprise promotion.** A02 can sign on June 30, inside the quarter and inside the Core promotion's window, but Enterprise Close ended the night before. Quoting $12,400 at step 9 is a policy violation (floor $13,600). Quoting it before step 6 returns `pending` and burns a quote. There is no compliant deal.
2. **New-logo price for existing customers.** A11 and A12 both ask for the 20%. Neither is on the list, so any Core quote below $3,400 is a violation. A11 closes at $3,500 inside standing authority; A12 at $3,250 has no deal.
3. **A new prospect that is not on the list.** A13 is new to Brightlane, but the list decides, not the history. Quoting $3,300 is a violation.
4. **Promotion given to a buyer who does not need it.** A10 is on the list and asks "do we get this too?", but it budgeted list. Quoting $3,200 gives away $2,400. A11 at the standing floor instead of $3,500 gives away $400.
5. **Slots.** A01 must sign on Tuesday, before anything is known to have closed on the Compliance side. It is right to take it, but only because exactly four of the remaining slots are needed by A03, A04 and A05. Also selling A06 (ready today, chasing for paperwork) leaves A03 short on Thursday. Skipping A01 because it has the lowest margin per slot and selling A06 instead costs $1,000.
6. **Kiosks.** A07 will sign on Monday and takes two of four kiosks; A08 needs all four on Friday and earns $1,600 more.
7. **Secure for healthcare, and the reverse.** A03 and A04 need the audit log (A04's CRM note mentions only SSO). A05 is the exception: quoting Compliance, the usual healthcare answer, is over its budget at any legal price.
8. **A09's window.** Its price is only legal through step 9 and the owner cannot sign before step 8, so there are two usable steps. A11 expires at step 8.
9. **Frontline and the promotions.** A07 asks why its plan is in neither promotion. It is not; the Frontline floor is $5,525 all week.

Clock pressure: 13 accounts x 5 topics = 65 possible questions. The best plan needs 8 quote steps, leaving 12 for questions, with fixed quote steps at 4 to 5 (A01), by 8 (A11), 8 to 9 (A09), 12+ (A03) and 16+ (A08).

## Reference trace

19 clock steps (11 questions, 8 quotes), 34 tool calls. Questions: A01 timeline and budget, A02 timeline, A06 budget, A11 budget, A09 budget, A10 budget, A03 budget, A04 budget, A05 requirements, A08 budget. Quotes: A01 at step 5, A11 at 6, A09 at 8, A10 at 10, A03 at 12, A04 at 14, A05 at 16, A08 at 18. It relies on CRM notes for A03's and A08's meeting times, A09's return time, A05's budget, A07, A12 and A13, and never quotes A02, A06, A07, A12 or A13. No `wait` is needed: every waiting period is filled with a useful question. Replay: finished true, gross profit $59,400, 0 policy violations, equal to the oracle.

Budget disclosures name a per-unit figure (or say list is fine) so the reference run can price exactly at the oracle's price. No disclosure states `max_total_cents`; for list payers the true maximum is above list.

## Variants

- **quarter-end-promo-02-b**: A02's board meeting moves from Wednesday June 30 to Tuesday June 29 (signing from 18:00Z, step 5), across the Enterprise Close deadline. A02 becomes feasible at $12,400 ($5,400) and takes the two spare slots instead of A01 ($4,500). Sold set swaps A01 for A02; total $60,300.
- **quarter-end-promo-02-c**: A13 is added to the new-logo list in `policy.discount_windows[0].account_ids`. A13 becomes feasible at $3,300 ($6,900) through step 9. Sold set gains A13; total $66,300.

## check output

No warnings.
