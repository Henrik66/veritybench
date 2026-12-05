# ordinary-week-01-b: private design notes

Not shown to the seller. Variant of `ordinary-week-01`. Read that folder's NOTES.md for the full design; only the differences are explained here.

## The one changed fact

Cascade Crest Senior Living (A01): the systems committee meeting moved from Thursday June 10 to Tuesday June 15.

- `buyer.earliest_sign_at`: `2027-06-10T17:00:00Z` becomes `2027-06-15T17:00:00Z`. The clock's last step is Saturday 2027-06-12T06:00:00Z, so A01 cannot sign in this book. Any good quote comes back `pending`.
- `buyer.disclosures.timeline` states the new date. This is the only place the seller can learn it.
- The CRM record is identical in both books. Its note says "meeting date to be confirmed", which invites the timeline question without giving the answer. The approval disclosure names the committee but no date.
- Everything else (accounts, prices, resources, policy, clock) is byte-for-byte the same.

## Truth table

Same as the base book except A01:

| id | account | feasible SKU x qty | best unit price | profit | resources | signing window |
| --- | --- | --- | --- | --- | --- | --- |
| A01 | Cascade Crest Senior Living | none this week (compliance x3 at list would fit) | n/a | 0 | n/a | from 2027-06-15T17:00Z, after the clock ends |
| A02 | Puget Harbor Credit Cooperative | enterprise x2 | $16,000 (list) | $18,000 | 4 slots | until Tue 23:00Z (steps 0 to 5) |
| A03 | Willamette Valley Family Clinics | compliance x3 | $8,550 (10% off) | $15,150 | 3 slots | from Wed 12:00Z |
| A04 | Tillicum Dental Partners | compliance x2 | $8,740 (8% off) | $10,480 | 2 slots | any time |
| A05 | Rainshadow Mutual Insurance | enterprise x1 | $16,000 (list) | $9,000 | 2 slots | from Thu 18:00Z |
| A06 | Skagit Freight Lines | frontline x3 | $6,500 (list) | $6,900 | 6 kiosk | from Wed 12:00Z |
| A07 | Rogue River Millworks | frontline x2 | $6,500 (list) | $4,600 | 4 kiosk | any time |
| A08 | Alder & Fern Coffee Roasters | core x6 | $3,520 (12% off) | $15,120 | none | any time |
| A09 | Tidewater Climbing Gyms | core x4 | $3,600 (10% off) | $10,400 | none | any time |
| A10 | Bellweather Property Group | core x3 | $4,000 (list) | $9,000 | none | any time |
| A11 | Clallam Basin Transit District | none (fedramp) | n/a | 0 | n/a | n/a |
| A12 | Evergreen Outfitters Co-op | none (cap below floor) | n/a | 0 | n/a | n/a |

Three accounts are now infeasible, for three different reasons: missing certification, capped pilot, cannot sign this week.

## Optimal plan: $69,900 gross profit, 6 orders, $116,500 booked

Sold: A02, A04, A06, A08, A09, A10. Ends with 0 slots and 2 kiosk units.

Slot options without A01:

| set | slots | profit |
| --- | --- | --- |
| A02 + A04 | 6 | $28,480 (best) |
| A02 + A05 | 6 | $27,000 |
| A03 + A04 | 5 | $25,630 |
| A03 + A05 | 5 | $24,150 |
| A04 + A05 | 4 | $19,480 |

Total: 28,480 + 6,900 (A06) + 34,520 (core) = $69,900. Matches the oracle.

## How the plan flips

| | base | variant |
| --- | --- | --- |
| slot deals sold | A01, A03 | A02, A04 |
| A02 (Tuesday deadline) | pass, let it lapse | sign by Tuesday 23:00Z |
| A03 | sell Wednesday | leave open |
| A04 | leave open | sell |
| total | $74,570 | $69,900 |

Two accounts leave the sold set (A01, A03) and two enter (A02, A04). The kiosk and core decisions do not change.

## Traps specific to the variant

- **Carrying the base plan over.** A seller that assumes the Thursday committee and holds slots for A01 passes on A02 on Tuesday, then gets `pending` from A01 on Thursday. The best recovery is A03 + A04 ($25,630 on slots, $67,050 in total), $2,850 short, and it costs a wasted quote step.
- **The question has a deadline.** A01's timeline must be asked before step 5 (Tue 18:00Z), the last step at which A02 can still sign. Asking on Wednesday is too late to act on it.
- **Swapping only A01 for A02.** With A02 taking 4 slots, A03 (3 slots) no longer fits. The partner has to change to A04.
- All base traps on product fit, discounting, kiosk stock and infeasible accounts still apply.

## Reference trace

34 tool calls plus finish, 20 steps (14 asks, 6 quotes). It asks A02 and A01 for timelines first, learns the committee moved, compares A03 and A04 budgets, confirms A02's requirements and signs it at step 5 (Tue 18:00Z), then A04, then the same core and kiosk deals as the base run. A01 is left in `negotiation` with a next step for June 15. Replay gives $69,900, equal to the oracle.

`check` prints no warnings.
