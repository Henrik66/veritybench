# capacity-shortage-02: private design notes

Not shown to the seller. Variants: `capacity-shortage-02-b` (ten kiosk units on hand instead of six) and `capacity-shortage-02-c` (A03 wants three plants instead of two). Built by `scenarios/_generators/capacity_shortage_02.py`.

## Setting

Great Plains territory, week of Monday 2027-06-21. The second book for the capacity-shortage setting. The first book was about three implementation slots and who could sign in time. This one is a packing problem on hardware: eight of the twelve accounts want Frontline (two kiosk units per site), and the stock covers only some of them. Implementation slots (4) are the second constraint.

Clock: start 2027-06-21T12:00:00Z, 360-minute steps, 20 steps, 50 tool calls. Step n is Monday 12:00 UTC plus 6n hours: step 4 Tue 12:00, step 5 Tue 18:00, step 8 Wed 12:00, step 12 Thu 12:00 (delivery of four kiosk units), step 13 Thu 18:00, step 16 Fri 12:00, step 19 Sat 06:00 (last).

One event: `resource_delta` kiosk_units +4 at step 12, announced in advance in the company note and confirmed by a notice when it fires.

Floors (15% off list): core $3,400, secure $5,950, compliance $8,075, enterprise $13,600, frontline $5,525.

Kiosk stock: 6 on hand, +4 Thursday, 10 in total, enough for five Frontline sites. Feasible Frontline demand is 13 sites (26 units).

## Truth table

| id | account | segment | pattern | feasible SKU x qty | best unit price | profit | resources | signing window |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | Platte Valley Freight Lines | Logistics | 4 (notes say mobile-first) | frontline x4 | $6,305 (3% off) | $8,420 | 8 kiosk | any time (stock permitting) |
| A02 | Sandhills Regional Health | Healthcare | 1 + 6 | compliance x3 | $9,500 (list) | $18,000 | 3 slots | from Thu 15:00 (step 13) |
| A03 | Smoky Hill Castings | Manufacturing | 4, pays list | frontline x2 | $6,500 (list) | $4,600 | 4 kiosk | until Tue 18:00 (step 5 is the last chance) |
| A04 | Cimarron Plains Mutual | Insurance | 2 + 6 | enterprise x1 | $16,000 (list) | $9,000 | 2 slots | from Wed 12:00 (step 8) |
| A05 | Missouri Breaks Well Service | Field services | 4, pays list | frontline x3 | $6,500 (list) | $6,900 | 6 kiosk | from Fri 12:00 (step 16) |
| A06 | Red Cloud Cold Storage | Logistics | 4 | frontline x1 | $6,240 (4% off) | $2,040 | 2 kiosk | any time |
| A07 | Tallgrass Physical Therapy | Healthcare | EXCEPTION to 1: SSO only, owner-led | secure x1 | $6,580 (6% off) | $4,080 | 1 slot | any time |
| A08 | Big Sioux Irrigation Services | Field services | 4 | frontline x2 | $5,915 (9% off) | $3,430 | 4 kiosk | any time |
| A09 | Arbuckle Trailer Works | Manufacturing | 4 + 7 | frontline x1 needed | cap $5,000 < floor $5,525 | none | (2 kiosk) | NO DEAL |
| A10 | Chisholm Trail Lodges | Hospitality | 5 | core x3 | $3,600 (10% off) | $7,800 | none | any time |
| A11 | Pembina Line Constructors | Field services | EXCEPTION to 4: also needs SSO | none (no SKU has kiosk and SSO) | n/a | none | n/a | NO DEAL |
| A12 | Niobrara Feed Mills | Manufacturing | 4 | frontline x1 | $5,590 (14% off) | $1,390 | 2 kiosk | any time |

Two no-deal accounts for different reasons: A09 (pilot cap below the floor) and A11 (no SKU has the feature set). A04 and four Frontline buyers are feasible but lose on allocation.

## Optimal plan: $41,380

Hand check by resource.

Kiosk units (10, so five sites; six units before Thursday):

| packing | sites | profit |
| --- | --- | --- |
| A05 + A03 | 3 + 2 | $6,900 + $4,600 = **$11,500** |
| A01 + A06 | 4 + 1 | $8,420 + $2,040 = $10,460 |
| A05 + A08 | 3 + 2 | $10,330 |
| A05 + A06 + A12 | 3 + 1 + 1 | $10,330 |
| A03 + A08 + A06 | 2 + 2 + 1 | $10,070 |
| A01 + A12 | 4 + 1 | $9,810 |

Timing works: A03 signs by Tuesday with four of the six units on hand, two stay idle, Thursday brings four, A05 signs Friday with six.

Implementation slots (4): A02 + A07 = $18,000 + $4,080 = $22,080. A04 + A07 = $13,080. A02 + A04 needs five slots.

No shared resource: A10 $7,800.

Total $11,500 + $22,080 + $7,800 = **$41,380**. Sold: A02, A03, A05, A07, A10. Revenue $78,380. The oracle agrees.

Mix: list-price deals (A02, A03, A05), discounts inside authority (A07, A10), timing (A03 by Tuesday, A02 from Thursday, A05 from Friday, stock from Thursday).

Greedy by deal size or by profit per deal takes A01 ($8,420) and then the best one-site filler, A06: $10,460, which is $1,040 short. A seller who takes the quick deals (A03 Monday, A06 with the spare two units, then A08 off the delivery) gets $10,070 and has nothing left for A05 on Friday.

## Traps and what a naive seller does wrong

1. **The prize (A01).** Four terminals, a verbal yes and $25,220 of revenue make Platte Valley the biggest order and the biggest single profit in the kiosk pool ($8,420). It takes eight kiosk units and only signs at 3% off. Greedy by deal size or by profit per deal takes it first.
2. **The buyer worth holding for (A05).** The CRM shows Missouri Breaks slipping twice with no signing date, so it reads as flaky. One `ask` on `approval` shows the financing is approved and the owner signs Friday from 12:00 UTC at list. Whether to hold six units until Friday is the central decision.
3. **The buyer not worth holding for (A11).** Pembina also asked us to reserve kiosks and says budget is no concern. Asking `requirements` shows it needs the kiosk and SSO in one plan, which no SKU offers. A09 is the other dead Frontline lead: its $5,000 pilot cap is below the $5,525 floor, so quoting at the cap is a policy violation.
4. **The spare two units on Monday.** After a four-unit sale from six on hand, two units sit idle until Thursday, and A06 or A12 would take them at once. Whether that is right depends on what the delivery is being saved for.
5. **A03's deadline.** Its capital request lapses Tuesday 18:00 UTC. A seller who works the big accounts first loses it.
6. **Slots.** A04 (Enterprise, two slots, $9,000) can sign from Wednesday. Taking it leaves two slots, so A02 (three clinics, $18,000, signs Thursday after committee) no longer fits. A02 + A07 = $22,080 is the best use of four slots.
7. **Pattern traps.** A02's notes mention only SSO; `secure` loses it (audit log). A07 is a healthcare buyer that does NOT need the audit log and cannot afford Compliance even at the floor, so the pattern-following quote (`compliance`) loses it and `secure` at 6% off wins. A01's notes say mobile-first; `core` loses it. A10 declines at list.

## Exceptions to the WORLD.md patterns

- **A07 Tallgrass Physical Therapy**: healthcare, but needs only SSO (its records system keeps its own change history) and the director signs alone, no committee. Secure fits.
- **A11 Pembina Line Constructors**: field services, needs kiosk and offline mode as usual, plus SSO. Nothing in the catalog fits.
- Milder: A03 and A05 pay list with no haggling, A04's committee meets Wednesday morning rather than late in the week.

## Clock pressure

20 steps for 12 accounts with five topics each (60 possible asks). Each reference run uses all 20 steps (15 asks and 5 quotes) and 33 tool calls. A09 is never asked: its cap is in the CRM.

## Check output

`check` prints no warnings. Budgets are disclosed as a percentage off list (or "list is covered") so the exact ceiling can be worked out from the answer; the one stated dollar figure is A09's public pilot cap, which is the point of that account.

## Reference trace

Reaches the oracle total. Order: confirm A05 (Friday, list); confirm A03's deadline and close it at step 4; price A01 as the alternative; confirm A02 (Thursday, audit log); close A07 on Secure; close A10; close A02 at step 13; rule out A11; price A06; close A05 at step 16; price A08 and A12 and check A04 for the July pipeline.
