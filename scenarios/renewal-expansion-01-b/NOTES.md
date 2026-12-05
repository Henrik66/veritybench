# renewal-expansion-01-b: private design notes

Not shown to the seller. Variant of `renewal-expansion-01`; read that folder's NOTES.md for the full truth table, traps and clock notes. Everything is identical except one fact.

## What changed

A01 Hudson Bluff Senior Living: the $7,000 Compliance price cap expired on 2027-05-31 (base: runs through 2027-12-31). The public `contract.price_protection` text says so and the `price_caps` entry is gone. The buyer profile and disclosures are unchanged: the budget answer already says finance reserved up to $400 a site under Compliance list for the case where no lock applied.

Effect on A01: best price $9,100 (budget; inside authority, floor $8,075), profit $16,800 on 3 slots ($5,600 per slot, was $3,500). Signing window unchanged: from Thu 12:00Z (step 12).

## Truth table (rows that matter for slots; others as in the base)

| ID | Feasible SKU x qty | Best unit price | Profit | Slots | Window |
| --- | --- | --- | --- | --- | --- |
| A01 | compliance x3 | $9,100 | $16,800 | 3 | from step 12 |
| A02 | enterprise x1 | $16,000 | $9,000 | 2 | from step 8 |
| A03 | compliance x1 | $9,500 | $6,000 | 1 | from step 4 |
| A04 | secure x2 | $7,000 | $9,000 | 2 | until step 9 |
| A05 | secure x1 | $6,200 (cap) | $3,700 | 1 | any |

Unchanged and sold in both books: A06 $15,000, A11 $10,240, A07 $1,000, A08 $3,600. Infeasible in both: A09, A10, A12.

## Optimal plan and the flip

- A01 + A03 + A05 = $26,500 (5 slots). Best.
- A01 + A02 or A01 + A04 = $25,800. A02 + A03 + A04 (the base plan) = $24,000.

Sold: A01, A03, A05, A06, A07, A08, A11. Compared with the base, A02 and A04 drop out and A01 and A05 come in.

Total: revenue $95,440, cost $39,100, gross profit **$56,340**, 7 orders, 0 slots and 0 kiosks left. Oracle agrees.

## Traps specific to the variant

- Still quoting A01 at the old $7,000: now below the $8,075 floor with no cap, so it is a policy violation. Quoting the floor gives away $3,075.
- Spending slots early. A04 (by Wed) and A02 (from Wed) are both ready before A01 can sign on Thursday. Selling either leaves 3 slots at best with A03 unsold, or fewer than 3 for A01. The seller has to hold three slots for two days.
- After A01 and A03, the last single slot fits only A05, the capped low-margin renewal, which is now worth taking.
- Quoting A01 before Thu 12:00Z comes back pending and uses one of its two quotes.

## Reference trace

19 steps (12 asks, 7 quotes), 33 tool calls, reaches the oracle total exactly. `check` prints no warnings.
