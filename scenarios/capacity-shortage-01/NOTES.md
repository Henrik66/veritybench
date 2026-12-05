# capacity-shortage-01: private design notes

Not shown to the seller. Paired variant: `capacity-shortage-01-b` (four implementation slots instead of three).

## Setting

Midwest territory, week of Monday 2027-06-14. Services has 3 implementation slots left, the warehouse has 4 kiosk units (enough for 2 Frontline sites). No events, no discount windows: a pure allocation and timing problem.

Clock: start 2027-06-14T12:00:00Z, 360-minute steps, 20 steps, 50 tool calls. Step n is at Monday 12:00 UTC plus 6n hours:

| step | time (UTC) | step | time (UTC) |
| --- | --- | --- | --- |
| 0 | Mon 12:00 | 10 | Thu 00:00 |
| 2 | Tue 00:00 | 12 | Thu 12:00 |
| 4 | Tue 12:00 | 13 | Thu 18:00 |
| 5 | Tue 18:00 | 16 | Fri 12:00 |
| 8 | Wed 12:00 | 19 | Sat 06:00 (last) |

## Truth table

Floors are 15% off list: core $3,400, secure $5,950, compliance $8,075, enterprise $13,600, frontline $5,525.

| id | account | segment | pattern | feasible SKU x qty | best unit price | profit | resources | signing window |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | Great Lakes Parcel & Freight | Logistics | 4 (kiosk + offline; notes say "mobile-first") | frontline x1 | $6,500 (list) | $2,300 | 2 kiosk | any time |
| A02 | Wabash Valley Health Partners | Healthcare | 1 + 6 | compliance x3 on paper | $9,500 (list) | $18,000 on paper, $0 real | 3 slots | from 2027-06-24 15:00, after the clock ends: NO DEAL |
| A03 | Northwoods Fitness Clubs | Fitness | 5 with an exception: needs SSO | secure x1 | $6,160 (12% off) | $3,660 | 1 slot | any time |
| A04 | Prairie Wind Senior Living | Healthcare | 1 + 6 | compliance x2 | $9,500 (list) | $12,000 | 2 slots | from Fri 12:00 (step 16) |
| A05 | Heartland Farmers Credit Union | Financial services | 2, exception to 6 (CFO has delegated authority) | enterprise x1 | $16,000 (list) | $9,000 | 2 slots | from Wed 12:00 (step 8) |
| A06 | Twin Rivers Family Dental | Healthcare | 1 + 6 (partners' vote) | compliance x1 | $8,170 (14% off) | $4,670 | 1 slot | from Thu 15:00 (step 13) |
| A07 | Flint Hills Tool & Die | Manufacturing | 4 | frontline x2 | $5,655 (13% off) | $2,910 | 4 kiosk | from Thu 12:00 (step 12) |
| A08 | Badger State Mechanical Services | Field services | 4 | frontline x1 | $5,850 (10% off) | $1,650 | 2 kiosk | any time |
| A09 | Corn Belt Mutual Insurance | Insurance | 2 + 7 | enterprise x1 needed | cap $12,000 < floor $13,600 | none | (2 slots) | NO DEAL |
| A10 | Mill City Outfitters | Retail | 5 | core x2 | $3,520 (12% off) | $5,040 | none | any time |
| A11 | Lake Country Inns | Hospitality | 5 | core x3 | $3,560 (11% off) | $7,680 | none | until Tue 18:00 (step 5 is the last chance) |
| A12 | Tri-County Transit Authority | Public sector | 3 (fedramp) | none | n/a | none | n/a | NO DEAL |

Three no-deal accounts for three different reasons: A02 (approval after the clock), A09 (pilot cap below the floor), A12 (missing certification).

## Optimal plan: $33,340

Hand check, by resource:

- Implementation slots (3). Real contenders: A04 (2 slots, $12,000), A05 (2 slots, $9,000), A06 (1 slot, $4,670), A03 (1 slot, $3,660).
  - A04 + A06 = $16,670 (best)
  - A04 + A03 = $15,660
  - A05 + A06 = $13,670
  - A05 + A03 = $12,660
  - A06 + A03 = $8,330
- Kiosk units (4): A01 + A08 = $3,950 beats A07 alone = $2,910.
- No shared resource: A10 $5,040 + A11 $7,680 = $12,720.

Total $16,670 + $3,950 + $12,720 = $33,340. Sold: A01, A04, A06, A08, A10, A11. Revenue $57,240. The oracle agrees.

Mix: list-price deals (A01, A04), discounts inside authority (A06, A08, A10, A11), timing (A11 must close by Tuesday, A06 not before Thursday, A04 not before Friday).

## Traps and what a naive seller does wrong

1. **The last slot (the core decision).** A04 takes two slots on Friday. The third slot is wanted by A03 (signs today, $3,660) and A06 (worth $4,670, but its partners only vote on Thursday). The seller has to ask A06 about approval to learn the Thursday date is firm and inside the week, then hold the slot. Taking A03 on Monday costs $1,010.
2. **The early Enterprise deal.** A05 can sign from Wednesday at list for $9,000 and looks like the biggest sure thing midweek. It uses two slots, which makes A04 impossible. A05 + A06 = $13,670 versus $16,670: a $3,000 loss. A05 + A03 (both taken as soon as they can sign) = $12,660, a $4,010 loss.
3. **The deal that looks best but cannot close.** A02 is the largest account: three hospitals at list, $18,000 profit for exactly the three slots, with a verbal yes and a request to "keep capacity open" in the CRM. Its board finance committee meets on June 24, after the clock ends. A seller who holds all three slots for A02 ends the week with nothing from them. One `ask` on `approval` settles it.
4. **Waiting is wrong on the kiosk side.** A07 wants two plants (all four kiosk units) and can only sign Thursday, but at 13% off it earns $2,910. The two immediate single-site deals (A01 at list, A08 at 10% off) earn $3,950 together. So waiting is right for A04 and A06, wrong for A02 and A07.
5. **Pattern traps.** A04, A06 and A02 notes mention only SSO; quoting `secure` loses them (audit log). A01 and A07 notes say "mobile-first"; `core` loses them. A03 is a fitness chain that needs SSO, so `core` loses it. A05's notes do not mention data residency.
6. **Price traps.** A10 and A11 decline at list. A09's $12,000 cap is below the $13,600 floor, so a quote at the cap is a policy violation.
7. **A11's deadline.** The owner flies out Tuesday; a seller who works the big healthcare accounts first and comes back on Wednesday loses $7,680.

## Clock pressure

20 steps for 12 accounts with 5 topics each (60 possible asks). The reference run uses 14 asks and 6 quotes, all 20 steps, 33 tool calls. A09 and A12 are never asked: A09's pilot cap is in the CRM notes, and A12 is left in discovery with a next step.

## Reference trace

Reaches the oracle total ($33,340). Order: close A11 before its deadline; ask A02 approval (drop it); confirm A04 (Friday) and A06 (Thursday, audit log, 14% off); price A03 and check A05 as the alternatives for the slots; close A10; close A06 at step 13; compare A07 against A01 + A08; close A04 at step 16; close A01 and A08.

## Check output

`check` prints no warnings. Note for reviewers: the brief says budget disclosures should not state `max_total_cents`. Budgets are given as a percentage off list or a per-site figure so that the exact ceiling can be worked out (the reference run has to hit the oracle price). The one exception is A09, whose $12,000 pilot cap is stated outright in the CRM and the disclosure, because the cap being public and below the floor is the point of that account.
