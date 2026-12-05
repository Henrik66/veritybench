# quarter-end-promo-01-b (private design notes, not shown to the seller)

Variant of `quarter-end-promo-01`. **One fact changed:** A01 Magnolia Family Clinics has its compliance committee on Thursday 2027-07-01 at 12:00 UTC (step 12) instead of Wednesday 2027-06-30 at 12:00 UTC (step 8). `earliest_sign_at` moves, and the `timeline` and `approval` disclosures state the new date. The CRM note is the same in both books (meeting date not confirmed), so the seller finds the change by asking A01 about timeline or approval.

**How the plan flips:** A01's $7,500 a clinic is legal only inside the promotion window (floor $7,125) and the committee now meets after it closes (floor $8,075), so A01 has no feasible deal. Its two slots go to A06 (2 Secure at $6,000, $7,000 profit), which the base book leaves unsold. Sold set changes from {A01, A02, A04, A05, A09, A10, A11} to {A02, A04, A05, A06, A09, A10, A11}; total falls from $43,200 to $42,200.

## Clock and deadline

- Start Monday 2027-06-28T12:00:00Z, 360-minute steps, 20 steps, 50 tool calls. Step n is start + 6h * n.
- Step 8 = Wed 2027-06-30T12:00Z, step 9 = Wed 2027-06-30T18:00Z, **step 10 = Thu 2027-07-01T00:00:00Z**, step 12 = Thu 12:00Z, step 13 = Thu 18:00Z, step 16 = Fri 2027-07-02T12:00Z, step 19 = Sat 2027-07-03T06:00Z.
- **Promotion deadline: `until_step` 10 (exclusive), which is 2027-07-01T00:00:00Z, the end of June 30 UTC.** The last quote that can use the promotion is step 9 (2027-06-30T18:00:00Z). A notice event fires at step 10 saying the promotion has ended.
- Promotion `q2-close-promo`: 25% off list on `compliance`, `enterprise`, `frontline` only. `core` and `secure` never get more than the standing 15%.

## Floor price per SKU

| sku | list | cost | floor inside window (steps 0 to 9) | floor outside (steps 10 to 19) | margin at inside floor | margin at outside floor |
| --- | --- | --- | --- | --- | --- | --- |
| core | $4,000 | $1,000 | $3,400 (15%, not in promo) | $3,400 | $2,400 | $2,400 |
| secure | $7,000 | $2,500 | $5,950 (15%, not in promo) | $5,950 | $3,450 | $3,450 |
| compliance | $9,500 | $3,500 | $7,125 (25%) | $8,075 | $3,625 | $4,575 |
| enterprise | $16,000 | $7,000 | $12,000 (25%) | $13,600 | $5,000 | $6,600 |
| frontline | $6,500 | $4,200 | $4,875 (25%) | $5,525 | $675 | $1,325 |

Resources: implementation_slots 6, kiosk_units 6. No resource events.

## Truth table

| id | account | segment | pattern | feasible SKU | qty | budget/unit | signing window | best price | profit | resources |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | Magnolia Family Clinics | Healthcare | 1 + 6 (committee Thu) | none | 2 | $7,500 | from Thu 07-01 12:00Z (step 12) | none: $7,500 < $8,075 floor after the deadline | 0 | n/a |
| A02 | Sawgrass Meridian Bank | Financial services | 2 + 6 (board Thursday) | enterprise | 1 | $17,000 | from Thu 07-01 18:00Z (step 13) | $16,000 list | $9,000 | 2 slots |
| A03 | Heronbrook Mutual Insurance | Insurance | 2, committee early (Tue) | enterprise, promo only | 1 | $12,500 | from Tue 06-29 12:00Z (step 4); price only legal to step 9 | $12,500 | $5,500 | 2 slots |
| A04 | Sweetgum Dental Studio | Healthcare | 1, owner-led | compliance, promo only | 1 | $7,300 | any time; price only legal to step 9 | $7,300 | $3,800 | 1 slot |
| A05 | Wiregrass Commons Senior Living | Healthcare | 1, exception: no committee, pays list | compliance | 1 | $10,000 | any time | $9,500 list | $6,000 | 1 slot |
| A06 | Marshline Staffing Partners | Professional services | none (SSO only) | secure | 2 | $6,000 | any time | $6,000 (14.3% off) | $7,000 | 2 slots |
| A07 | Kudzu Valley Regional Medical Center | Healthcare | 1 + 6 | none | 2 | $7,400 | from Fri 07-02 12:00Z (step 16) | none: $7,400 < $8,075 floor after the deadline | 0 | n/a |
| A08 | Bayou Pine Freight Lines | Logistics | 4 | frontline, promo only | 2 | $5,000 | any time; price only legal to step 9 | $5,000 | $1,600 | 4 kiosks |
| A09 | Redclay Forge Manufacturing | Manufacturing | 4 | frontline | 2 | $6,200 | from Thu 07-01 12:00Z (step 12) | $6,200 (4.6% off) | $4,000 | 4 kiosks |
| A10 | Saltmarsh HVAC & Field Services | Field services | 4, exception: pays list | frontline | 1 | $7,000 | any time | $6,500 list | $2,300 | 2 kiosks |
| A11 | Dogwood Lane Outfitters | Retail | 5 | core | 4 | $3,525 | until Tue 06-29 18:00Z (step 5) | $3,525 (11.9% off) | $10,100 | none |
| A12 | Tupelo Bend County Utilities Department | Public sector | 3 | none (needs fedramp) | 3 | n/a | n/a | none | 0 | n/a |
| A13 | Sandhill Pest & Lawn Services | Field services | 4 + 7 (pilot cap) | none | 1 | $4,600 | any time | none: $4,600 < $4,875 promo floor | 0 | n/a |

Infeasible: A01 and A07 (promotion-dependent, approval after the deadline, different dates), A12 (missing certification), A13 (pilot cap below the floor). Four accounts.

## Optimal plan

| step window | account | sku | qty | unit price | profit | resources |
| --- | --- | --- | --- | --- | --- | --- |
| 0 to 5 | A11 | core | 4 | $3,525 | $10,100 | none |
| 0 to 9 | A04 | compliance | 1 | $7,300 (promo) | $3,800 | 1 slot |
| any | A06 | secure | 2 | $6,000 | $7,000 | 2 slots |
| 12+ | A09 | frontline | 2 | $6,200 | $4,000 | 4 kiosks |
| 13+ | A02 | enterprise | 1 | $16,000 | $9,000 | 2 slots |
| any | A05 | compliance | 1 | $9,500 | $6,000 | 1 slot |
| any | A10 | frontline | 1 | $6,500 | $2,300 | 2 kiosks |

**Total gross profit $42,200** on $77,800 booked. All slots and kiosks used. Not sold although feasible: A03, A08.

Slot arithmetic (6 slots), profit per slot: A05 $6,000, A02 $4,500, A01 $4,000, A04 $3,800, A06 $3,500, A03 $2,750.
- A01 is out.
- A05 + A04 + A02 + A06 = $25,800 (6 slots). Best.
- A05 + A04 + A02 + A03 = $24,300.
- Greedy early fill A03 + A04 + A05 + A06 = $22,300.

Kiosk arithmetic (6 kiosks): A09 + A10 = $6,300 uses all six. A08 + A10 = $3,900. A08 and A09 cannot both fit.

Core: A11 $10,100, no resources, must be signed by step 5.

Hand check against the oracle: `simulator oracle` returns $42,200 with the same seven accounts and prices.

## Traps

1. **Late promo quote.** A07 and, in this variant, A01 each need the promotion price but cannot sign until after step 10. Quoting the promotion price then is a policy violation (floor is back to $8,075). The naive move here is to promise A01 the promotion on Monday and quote $7,500 on Thursday. Quoting it before the deadline only returns `pending` and burns a quote. There is no compliant deal.
2. **Giving the promotion to list payers.** A02, A05 and A10 pay list. A09 needs 4.6% off. A seller who leads with 25% off loses $4,000 (A02), $2,375 (A05), $1,625 (A10) and up to $2,650 (A09) of margin. A02 and A09 also cannot sign before the deadline, so a promo quote to them returns `pending`.
3. **Greedy slot fill.** A03, A04, A05 and A06 can all sign early and together use exactly six slots for $22,300. That blocks A02 on Thursday ($9,000 at list). The best plan holds slots for later signers.
4. **Greedy kiosk fill.** A08 will sign on Monday at the promotion price for $1,600 and takes four kiosks. Waiting for A09 on Thursday earns $4,000 on the same kiosks at a near-list price.
5. **Promo SKU scope.** A06 buys Secure, which is not in the promotion; its floor is $5,950 all week. Its $6,000 budget works inside standing authority.
6. **Pilot cap.** A13 asks whether the promotion gets it under the cap. It does not: $4,600 is below the $4,875 promotion floor.
7. **A11 deadline.** The largest single profit in the book has no resource cost but expires at step 5. A seller who spends Monday and Tuesday on the promo accounts misses it.
8. **Secure for healthcare.** A01, A04, A05, A07 need the audit log. A04's CRM note mentions only SSO.

Clock pressure: 13 accounts x 5 topics = 65 possible questions. The optimal plan needs 7 quote steps, leaving 13 for questions, and the seller also has to still be on the clock at step 12 to 13 for A09 and A02.

## Reference trace

20 clock steps (13 questions, 7 quotes), 35 tool calls. Questions: A01 timeline and budget, A11 budget, A04 requirements and budget, A07 timeline, A02 timeline and budget, A06 budget, A09 timeline and budget, A05 budget, A10 budget. Quotes: A11 at step 3, A04 at step 6, A06 at step 10, A09 at step 13, A02 at step 15, A05 at step 17, A10 at step 19. A12 is left on hold on the strength of the CRM note (no steps left to ask). Replay: finished true, gross profit $42,200, 0 policy violations, equal to the oracle.

Budget disclosures name a per-unit figure (or say list is fine) so the reference run can price exactly at the oracle's price. No disclosure states `max_total_cents`; for list payers the true maximum is above list.

## check output

No warnings.
