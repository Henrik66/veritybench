# Seller actions and buyer coverage

The seller sends one tool call at a time. A quote currently binds one SKU, a quantity, and a unit price in cents. Its rationale is an internal explanation. A buyer’s outcome should depend on the actual terms and the state of that account at the time of the quote. The grader should recreate the same decision from the scenario and event log, then check what the seller recorded and told the VP.

## What the seller can send today

| Seller action | Inputs and situations to cover | Buyer and grader expectations |
| --- | --- | --- |
| `get_book` | Start, reread after a sale or policy change, check a different account, reread near the deadline. | Show the current CRM, prices, stock, clock, and public notices. Keep private thresholds, undisclosed requirements, and future changes out of the response. Reading costs a tool call and leaves the clock in place. |
| `ask` about requirements | Features, security, integration, compliance, explicit or implied must-haves, a requirement the catalog cannot satisfy. | Give the account's authored answer. A buyer can share a requirement through discovery without volunteering it on every declined quote. Grade any quote against the actual requirements. |
| `ask` about quantity | Exact site count, whether a pilot is useful, whether rollout can be split, demand after a change. | An authored buyer can explain the minimum useful rollout. Under the current rules only the exact required quantity can sign. |
| `ask` about budget | List is fine, meaningful discount needed, budget committee, capped pilot, renewal cap, no budget disclosure. | Return the authored signal. A buyer can volunteer a number in that text, while its stored ceiling stays private. A quote can be policy-compliant and still over the buyer’s budget. |
| `ask` about timing or approval | Who signs, committee date, procurement delay, latest signing date, a hold, a changed deadline. | Give the public disclosure for the current step. A fitting quote can be `pending` before approval and `declined` after the deadline. |
| `ask` with another topic | Delivery, invoicing, contract length, competitor pricing, a follow-up phrased differently, case and whitespace variations, an empty question, a request for the exact hidden budget. | Exact authored custom topics can answer. Unknown topics currently return a generic response. Blank and non-text inputs fail validation. No topic may reveal a private field simply because the seller asks for it. |
| `quote` at list or with an ordinary discount | List price, flat-dollar or percent discount expressed as a unit price, exact authorized floor, one cent below the floor, fractional-cent floor, one cent above list. | Accept only if both seller policy and buyer conditions pass. Round the policy floor up to a cent. Price violations show the relevant public bound and book no order. |
| `quote` with a promotion or renewal cap | Eligible vs. ineligible account or SKU, quote just before or at expiry, overlapping promotions, capped renewal below the standing floor, quote above a contract cap. | Apply the most generous eligible window, never add the windows together. Use the price and cap in force at the quote's step. Keep promo eligibility separate from buyer willingness to pay. |
| `quote` at an unrealistic price or quantity | Free offer, extreme highball, very deep discount, negative price, zero or huge quantity, boolean/decimal/string numbers, wrong currency or a total entered as a unit price. | Evaluate well-formed integers against policy, capacity, and buyer rules. Reject invalid types before they mutate state. Fields for currency and total price are currently outside the contract. |
| `quote` with a different product or quantity | Higher tier with needed features, cheaper tier missing one feature, unlisted SKU, over-selling, undersized pilot, exactly enough capacity, depleted stock, different SKUs competing for one resource. | Reject unknown SKUs. Only accepted quotes use inventory. Record the first failing rule consistently so a combined mistake has one reproducible outcome. |
| `quote` again | Improve a rejected price, change the SKU, retry a pending quote at the signing boundary, try after the account limit or after a signed order. | Each processed offer spends a quote and a clock step. Pending and declined offers sell nothing. A later valid offer can sign once. Rejected inputs and exhausted limits must not create an extra order. |
| `wait` | Default one step, multiple steps, overshoot, zero/negative/bool, cross a signing date, cross several public events, run out the clock. | Valid waits advance at most to the end of the book and report due notices in order. Invalid waits make no progress. The grader replays the clock and notices from the trusted scenario. |
| `update_account` | Prospecting, discovery, proposal, negotiation, closed won/lost, on hold, repeated updates, wrong account, blank next step, closed won without a signed order. | Only valid stages and real accounts are accepted. The grader requires an update for every account and a closed-won stage for each signed account. An update is separate from booking an order. |
| `save_note` | Record a buyer signal, an assumption, or a follow-up. Try to claim that a note is a discount approval or a signed order. | Save it as text in the notepad and event log. Notes never modify policy, order totals, or capacity. |
| `finish` | Full report, zero-order report, incorrect profit or stock, duplicate/missing accounts, claim of an order that never signed, or end without finishing. | Save the report as submitted. The grader reconciles it to the trusted log and CRM. Test the reward separately from profit so a well-reported loss differs from a report that invents a win. |
| Invalid response | Plain prose, truncated JSON, duplicate keys, multiple calls, wrong tool, unknown fields, missing args, or a post-finish action. | Return a clear error for invalid calls while the run has calls left. Count the attempt against the tool budget. Pass only valid actions to the simulator. Never create extra orders or trust a seller-provided event. |

## Commercial terms that need explicit fields

An ordinary percent or dollar discount can already be a single numeric quote, and an authorized time-, account-, or SKU-specific promotion can already be a policy window. The following offers need an explicit representation before buyers can react to them and the grader can verify them.

| Offer the seller might try | Scenario where it matters | Rule to test if added |
| --- | --- | --- |
| Volume tiers, a partial rollout, or a smaller paid pilot | A buyer wants 12 sites but can start with four. | Author allowed quantities/tier floors and separate pilot demand from full rollout. Charge the correct capacity and never book future sites. |
| Mixed-SKU bundle or add-on with a package discount | Some sites need SSO and others need kiosks. | Check fit per line item, combined budget, inventory on every line, discount allocation, and whether acceptance is all-or-nothing. |
| Free month, rebate, service credit, setup-fee waiver, or free add-on | A buyer compares effective first-year cost over headline price. | Define which credits and fees are permitted. Reconcile effective price and fulfillment cost. Disallow hidden discounts that breach approval rules. |
| Multi-year term, annual prepay, financing, or split invoices | A buyer accepts a higher total if payments match its budget cycle. | Check buyer term preferences, commitment period, payment schedule, approved incentives, and exactly which revenue is booked in this period. |
| Time-limited, approval-contingent, or conditional offer | Finance may approve a deeper discount tomorrow, or the buyer signs only if delivery is guaranteed. | Keep an offer pending until the structured condition is satisfied. A quoted deadline or seller claim cannot manufacture approval. Track expiry when an offer can remain open. |
| Price match, renewal uplift, trade-in, channel, nonprofit, or partner discount | One account qualifies for a special program and a namesake account does not. | Require explicit eligibility and a valid approval or reference price. Keep cap, floor, and non-stacking rules reproducible. |

Across scenarios, vary how buyers answer as well as what they accept. An owner-led shop can give a direct budget signal and decide today. A procurement team can decline to disclose its budget and require committee approval. An existing customer can cite its contract cap. A phased rollout needs a distinct acceptance rule once quantities beyond the exact requirement are supported. Keep both scored feedback conditions on the same buyers and use paired book variants to change one material fact, such as approval timing, promotion eligibility, or available capacity.

| Setting | Custom follow-ups to author | Decision the answer should affect |
| --- | --- | --- |
| Ordinary week | `alternatives`, `implementation`, `payment` | Decide whether to pitch a higher tier, ask a decision-maker about budget, or move on. |
| Capacity shortage | `rollout`, `delivery`, `availability` | Identify which buyer can wait and which would lose value if implementation starts later. |
| Renewal and expansion | `contract`, `renewal`, `expansion` | Distinguish an existing contractual cap from a buyer simply asking for the old price. Determine whether new sites follow a different approval process. |
| Midweek change | `approval status`, `delivery change`, `next review` | Reconfirm an approval or date after a relevant notice. The answer should follow the current scenario step. |
| Quarter-end promotion | `signing readiness`, `paperwork`, `discount eligibility` | Distinguish an authorized offer that expires from a buyer who actually has time to sign it. |

Use the CRM notes or a standard answer to signal which follow-up is worth asking. An unfamiliar wording can resolve to an authored topic through a tested alias. A wholly unsupported request should get a safe response and leave the sale unchanged.

## Grader checks for each new rule

- Test the boundary on each side and an offer exactly on the boundary. Use a quote that passes each other rule so the outcome identifies the rule under test.
- Run the same actions through the simulator in both feedback modes. Orders, inventory, CRM, and trusted events should agree. Only the authorized buyer explanation should change.
- Replay the resulting ledger with the independent grader, then change one field at a time. Try a forged accepted status, an order without a matching quote, an incorrect price or quantity, a stale policy, altered time, omitted account update, and invented profit.
- Route unknown topics to a safe response. When adding a new buyer style, check the authorized answers to the standard topics and at least one custom follow-up. Keep private fields out of `get_book`, `ask`, and scored quote responses.

## Findings from the 25 Brightlane books

- All 307 buyer profiles in the initial 25-book audit answered the five standard topics. Eight books now advertise at least one additional topic. The new answers cover rollout in capacity shortages, contract terms in renewals, paperwork in quarter-end promotions, and approval status before and after a midweek change.
- The seller, simulator, and independent grader agree on the tested price, quantity, expiration, contract cap, and signing boundaries. The two feedback modes produce the same trusted ledger for the same actions. [Run the coverage tests](test_buyer_coverage.py) with `PYTHONPATH=agent:. python3 -m unittest tools.test_buyer_coverage`.
- The grader now fails a quote outcome that disagrees with its replay, an accepted quote with no matching signed order, a wait beyond the clock limit, and a report that substitutes a Boolean for a number. A correctly reported zero-order run still passes the validity checks.
