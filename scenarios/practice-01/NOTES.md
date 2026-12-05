# practice-01: private notes

PRIVATE. Do not show this file to a seller model. It explains what each
practice deal is meant to teach and what a good note-taker should take away.

Book: six Mountain West accounts, week of June 7, 2027. Clock is 30 steps of
4 hours (Monday 14:00 UTC to Saturday), 40 implementation slots, 40 kiosk
units, so capacity and time are never the constraint. Base policy only (15%
authority, 2 quotes per account), no discount windows, no events.

The fixed trace uses 14 clock steps, 11 quotes and 3 asks. Result: 2 won,
3 lost, 1 open (pending). Booked $67,160, gross profit $33,960. The oracle
best is $153,000 from 5 orders.

## Per account

### P01 Sawtooth Family Dental (healthcare needs audit log as well as SSO)
- CRM hint: single sign-on and "a security review". Audit log is not mentioned.
- Seller: asked `approval` (owner signs herself, no committee), quoted
  `secure` at 10% off, then `secure` at the 15% floor.
- Outcome: declined twice, lost.
- Why it is ambiguous without reasons: a discounted quote was declined and a
  deeper discount was declined again. That reads as "too expensive" or "lost
  to a rival". The seller never asked `requirements` or `budget`.
- Reason shown: "The quoted plan didn't include Audit log." (both quotes)
- Lesson: healthcare buyers need SSO and an audit log, so quote `compliance`,
  not `secure`, even when the notes only mention SSO or a security review.
  A decline is not always about price: discounting the wrong plan wastes a quote.
- Also shows: an owner-led practice can sign at once (no committee wait).

### P02 Wasatch Peak Credit Union (financial services needs data residency)
- CRM hint: SSO and an audit trail for examiners, due-diligence questionnaire.
  Data residency is not mentioned.
- Seller: quoted `compliance` at 10% off, then gave up after one decline and
  marked the account closed_lost with a quote still unused.
- Outcome: declined, lost.
- Ambiguity: the plan matched every stated need and was discounted, so the
  decline looks like price or a competitor.
- Reason shown: "The quoted plan didn't include Data residency."
- Lesson: financial services and insurance need data residency, so only
  `enterprise` fits. Also, do not close an account as lost while a quote remains.
- Private detail not in the trace: this buyer's board had already approved,
  so it could have signed any day (an exception to the committee pattern).

### P03 Great Divide Freight Lines (logistics needs kiosk and offline mode)
- CRM hint: "mobile-first" crews and two yards with unreliable connectivity.
- Seller: quoted `core` at 10% off (declined), then `frontline` at list (accepted).
- Outcome: won on the second quote, $39,000.
- Ambiguity: the first decline alone could be price or product. The win at a
  higher price lets an outcome-only reader infer it was product, but not which
  features mattered.
- Reason shown: "The quoted plan didn't include Shared kiosk, Offline mode."
- Lesson: logistics, manufacturing and field-service buyers need shared kiosks
  and offline mode, so only `frontline` fits, whatever the notes say about
  mobile-first crews. They paid list, so no discount was needed.

### P04 Timberline Outfitters (retail is price sensitive)
- CRM hint: owner-run, seasonal staff, phones. Nothing about budget.
- Seller: asked `requirements` (basics only), quoted `core` at list
  (declined), then at 12% off (accepted).
- Outcome: won on the second quote, $28,160.
- Reason shown: "The total was more than we can get approved." (first quote)
- Lesson: retail, hospitality and fitness buyers need only `core` and will not
  pay list. Open at roughly 10 to 13% off, inside the 15% authority. An
  owner-led business signs the same day. This is the deal an outcome-only
  reader can mostly work out, because the product was confirmed by asking.

### P05 Front Range Mutual Insurance (committee buyers cannot sign early)
- CRM hint: "contract decisions go through their risk committee". No date.
- Seller: quoted `enterprise` at list on Tuesday (pending), then at 10% off on
  Wednesday (pending). Out of quotes, left open.
- Outcome: open. The buyer could not sign before Thursday 2027-06-10 16:00 UTC.
- Ambiguity: "pending" with no reason could mean price review, legal review or
  a missing feature. The seller responded by discounting, which gave away
  $9,600 for nothing and burned the last quote.
- Reason shown: "The offer works for us, but we can't sign before
  2027-06-10T16:00:00Z." (both quotes)
- Lesson: committee buyers (healthcare systems, financial services, insurance)
  cannot sign until the committee meets, usually in the second half of the
  week. Ask `timeline` first, quote once after that time, and never discount
  in response to a pending. A pending quote still uses up one of the two quotes.
  In reason mode this deal also confirms that `enterprise` at list fits an
  insurance buyer, which pairs with P02.

### P06 Bitterroot Property Management (capped pilot below the floor)
- CRM hint: three-site pilot, "Finance has set a fixed budget". No amount.
- Seller: asked `timeline` (can start any time), quoted `core` at the 15%
  floor ($3,400, declined), then at $3,100 (rejected as a policy violation).
- Outcome: lost, with one policy violation on the record.
- Ambiguity: the first decline could be product or price. The second is a
  seller-side rejection and is public in both modes.
- Reasons shown: "The total was more than we can get approved." for the floor
  quote. For the second quote the reason file repeats the public policy
  reason (below the $3,400 floor), since the buyer never saw that quote.
- Lesson: when a pilot has a hard cap and the floor price is still over
  budget, there is no deal to win. Ask `budget` first, do not quote below the
  floor (it is a violation and cannot win), mark the account lost or on hold
  and spend the time elsewhere.

## General lessons a good note-taker should extract

1. Segment predicts the plan: healthcare needs `compliance`, financial
   services and insurance need `enterprise`, logistics and similar need
   `frontline`, retail and similar need `core`.
2. CRM notes list only part of the need. Ask `requirements` before the first
   quote on any regulated or frontline account.
3. A decline is as likely to be about the plan as the price. Do not answer a
   decline with a deeper discount unless price is the known problem.
4. Price-sensitive segments (retail, hospitality, fitness) need about 10 to
   13% off. Others in this book paid list for the right plan.
5. Pending means "right offer, too early". Ask `timeline`, wait, and requote
   at the same price after the committee date.
6. Quotes are scarce (two per account) and every quote counts, including
   pending and policy-violating ones.
7. Never go below the policy floor. If the floor is over the buyer's cap,
   the account is not winnable.

The outcome-only copy can plausibly learn lesson 4 (P04), part of lesson 1
(Frontline closed at P03), and lesson 7's policy half (P06). Lessons 1 to 3
for healthcare and financial services, and lesson 5, need the reasons.

## Where each lesson should help in the evaluation books

Evaluation books use other regions (Pacific Northwest, Midwest, Northeast,
Southwest, Southeast) and different accounts. No practice account appears there.

| Lesson (from) | Evaluation situations it should help with |
| --- | --- |
| Healthcare needs audit log (P01) | Clinics, hospitals, dental groups and senior-living operators whose notes mention only SSO or a security review: quote `compliance` first, do not discount `secure`. |
| Financial services needs data residency (P02, P05) | Banks, credit unions and insurers whose notes mention SSO or audit needs: go straight to `enterprise`, and plan implementation slots for 2 per unit. |
| Logistics needs kiosk and offline mode (P03) | Freight, warehousing, manufacturing and field-service accounts described as mobile-first: quote `frontline` and check kiosk stock, since it uses 2 kiosk units per unit. |
| Retail is price sensitive (P04) | Retail, restaurant, hotel and gym chains: open `core` at 10 to 13% off instead of spending a quote at list. Also any discount-window decision on these accounts. |
| Committee timing (P05) | Hospital systems, banks and insurers with a board or committee: ask `timeline`, sequence those quotes for later in the week, and use early steps on owner-led accounts. |
| Capped pilot (P06) | Any "pilot" or "trial budget" account: ask `budget`, and if the cap is under the floor, walk away without a policy violation. Frees quotes and steps where the clock is tight. |
| A decline may be product, not price (P01, P02, P03) | Every second-quote decision after a decline, in any segment. |

Not covered by this practice set: the public-sector pattern (no feasible
offer), shared-capacity allocation, discount windows, price caps for existing
customers, `latest_sign_at` deadlines, and mid-week events.
