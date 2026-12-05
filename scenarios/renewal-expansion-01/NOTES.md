# renewal-expansion-01: private design notes

Not shown to the seller. Paired variant: `renewal-expansion-01-b`.

Clock: Monday 2027-06-21 12:00Z, 6-hour steps, 20 steps (step 4 = Tue 12:00, step 8 = Wed 12:00, step 9 = Wed 18:00, step 12 = Thu 12:00, step 19 = Sat 06:00). Resources: 5 implementation slots, 6 kiosk units. Base policy only (15% authority, 2 quotes per account), no events.

Modelling note: the simulator charges slots for any Secure, Compliance or Enterprise order, so the `company.note` tells the seller that renewals on those plans also draw slots this cycle (platform migration). One order per account covers the whole renewal or upgrade.

## Truth table

| ID | Account | Segment / pattern | Contract and cap | Feasible SKU x qty | Best unit price | Profit | Resources | Signing window |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | Hudson Bluff Senior Living | healthcare, committee (1, 6) | Compliance x3, cap $7,000 through 2027-12-31 (below the $8,075 floor) | compliance x3 | $7,000 (cap; budget would allow $9,100) | $10,500 | 3 slots | from Thu 12:00Z (step 12) |
| A02 | Narrowsound Mutual Assurance | insurance, board (2, 6), new logo | none | enterprise x1 | $16,000 list (budget $16,500) | $9,000 | 2 slots | from Wed 12:00Z (step 8) |
| A03 | Three Bridges Dental Partners | healthcare (1, 6) | Secure x1, cap $6,000 on Secure only | compliance x1 (now needs audit_log) | $9,500 list (budget $10,000) | $6,000 | 1 slot | from Tue 12:00Z (step 4) |
| A04 | Greylock Tutoring Centers | education services (no pattern) | Core x2, cap $3,300 on Core only | secure x2 (now needs sso) | $7,000 list (budget $7,200/site) | $9,000 | 2 slots | until Wed 18:00Z (step 9) |
| A05 | Little Lighthouse Early Learning | childcare, owner-led | Secure x1, cap $6,200 | secure x1 | $6,200 (cap; budget $6,500) | $3,700 | 1 slot | any time |
| A06 | Old Colony Hardware & Supply | retail (5) | Core x6, cap $3,500 | core x6 | $3,500 (cap; budget $3,600) | $15,000 | none | any time |
| A07 | Merrimack Valley Cartage | logistics (4) | Frontline x1, cap $5,200 (below the $5,525 floor) | frontline x1 | $5,200 (cap; budget $5,400) | $1,000 | 2 kiosks | any time |
| A08 | Blackstone Tool & Die | manufacturing (4), new logo | none | frontline x2 | $6,000 (budget; 7.7% off, floor $5,525) | $3,600 | 4 kiosks | any time |
| A09 | Allagash Line & Tree Service | field services pilot (4, 7) | none | none: needs frontline, hard cap $5,000 < floor $5,525 | n/a | 0 | n/a | n/a |
| A10 | Tri-River Regional Transit District | public sector (3), new logo | none | none: needs fedramp | n/a | 0 | n/a | n/a |
| A11 | Saltmarsh Inns Group | hospitality (5) | Core x4, $3,150 launch lock expired 2027-03-31, no cap | core x4 | $3,560 (budget, 11% off list) | $10,240 | none | any time |
| A12 | Granite Ledge Climbing Gyms | fitness (5), new logo | none | none in the week: only signer away until 2027-06-29 | n/a | 0 | n/a | after the clock ends |

Budgets are too small for any account to be sold a higher plan than the one listed (checked by the oracle, which tries every SKU).

## Optimal plan

Slot knapsack (5 slots): A01 3 slots / $10,500, A02 2 / $9,000, A03 1 / $6,000, A04 2 / $9,000, A05 1 / $3,700.

- A02 + A03 + A04 = $24,000 (5 slots). Best.
- A01 + A03 + A05 = $20,200. A01 + A02 or A01 + A04 = $19,500. A03 + A04 + A05 = $18,700.

Sold: A02, A03, A04 (slots), A06, A11 (core, no resources), A07, A08 (kiosks, 6 of 6). Not sold: A01 and A05 (no slots), A09, A10, A12 (infeasible).

Total: revenue $91,940, cost $38,100, gross profit **$53,840**, 7 orders, 0 slots and 0 kiosks left. Oracle agrees.

Mix: list-price deals (A02, A03, A04), discounts inside authority (A08, A11), contract caps (A06, A07), timing (A03 from Tue, A02 from Wed, A04 by Wed 18:00Z).

## Traps

- Greedy by deal size or "protect the biggest renewal": A01 is the largest account ($21,000) but at its cap it earns $3,500 per slot, the worst use of slots. Taking it leaves at most $20,200 from slots against $24,000.
- A01's cap ($7,000) is below the normal Compliance floor ($8,075). Quoting list or the floor is a policy violation (above ceiling). The cap is still a legal price.
- A07's cap ($5,200) is also below floor ($5,525). A seller who thinks "below floor is forbidden" or "too thin to bother" loses $1,000; quoting $5,525 or more is a violation.
- A06: quoting list ($4,000) or anything above $3,500 is a violation. The cap is the right price.
- A11: the lock has lapsed. Offering the old $3,150 is a violation (below the $3,400 floor); offering the floor gives away $640. The budget answer gives 11% off list, $3,560.
- A03 and A04: the caps name the old plan only. Renewing in place at the cap fails (missing audit log / SSO). The upgrade is at list.
- A03 CRM notes mention only a "security review"; healthcare needs the audit log.
- A02 notes mention only SSO; insurance needs data residency, so Enterprise (2 slots).
- A08 notes say "mobile-first"; it needs kiosk and offline mode. List price ($6,500) is over budget.
- A04 loses its money after Wed 18:00Z; A02 cannot sign before Wed 12:00Z. An early quote to A01, A02 or A03 comes back pending and burns a quote and a step.
- A09, A10, A12 cannot close this week; one ask each is enough to see it.

## Clock pressure

20 steps for 12 accounts. The reference run uses 13 asks and 7 quotes (exactly 20 steps, 34 tool calls). Asking all five topics of everyone would take 60 steps.

## Reference trace

Reaches the oracle total exactly. Every price it quotes comes from a contract cap, list, or a budget answer it asked for. `check` prints no warnings.
