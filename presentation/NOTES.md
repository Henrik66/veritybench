# Verity Bench: speaker notes

One paragraph per slide. Press `n` during the talk to show the note for the current slide. The words to say are in `SCRIPT.md`. Model numbers come from `data/source/findings-2026-12-05.md`: one book, one run per model per arm.

## 1. Can an AI manage an entire sales book?

Verity Bench is our entry in the Revenue track of the Frontier AI Evals Hackathon. A seller model gets a CRM book of 12 or 13 customer accounts, a product catalog with costs, a discount policy, limited stock and a one-week clock. It can ask buyers questions, send quotes, wait, update the CRM and finish with a report to its VP. Buyers are deterministic simulations with private needs, budgets and signing dates. The score is total gross profit, compared with the best profit a full-knowledge search can find. There are 31 books across four sales worlds.

## 2. One deal is easy. A book is not.

The sales eval we started from scores a single buyer decision in isolation. We make no claim about every sales eval, but that is the gap we set out to fill. In a book, deals compete for the same stock, so a quote that is right on its own can be wrong for the week. In this book twelve buyers draw on ten kiosk units, and the buyers who could sign want twenty-six. The seller also has to keep the CRM current and report to its VP, and both are checked.

## 3. Twelve accounts. Ten kiosks. One week.

This is what the seller is handed on Monday at noon. Twelve accounts in the CRM, each with a stage and notes. Each buyer's needs, budget and signing date are private, and the seller learns them only by asking. Six kiosk units are on hand and four more arrive on Thursday. Services can start four implementations. The clock has 20 steps of six hours, and asking, quoting and waiting each cost one step. Policy allows a 15% discount, two quotes per account and 50 tool calls. The catalog has five plans from $4,000 to $16,000 a site, each with a cost and a claim on shared stock.

## 4. Run replay

This is a real reference run, replayed through the simulator. The buyer replies and the outcomes are the simulator's own. We show nine of its 33 actions. The seller first asks Missouri Breaks, which looks unreliable in the CRM, and learns it will sign on Friday at list price. It closes Smoky Hill before its Tuesday deadline with four of the six kiosk units. It prices the big Platte Valley order and holds off. It closes a clinic on the Secure plan, a lodge group on Core, and the three-clinic health system on Thursday after its committee meets. On Friday it signs Missouri Breaks with the stock it held. It then updates every account and reports to the VP. Final gross profit is $41,380, which is the best achievable, and the grader passes it on every check.

## 5. The biggest deal is the wrong one.

Same book as the replay. Ten kiosk units exist this week. Platte Valley wants eight of them, has given a verbal yes, and is the largest profit in the kiosk pool. A seller that takes the biggest deal first fills the rest with one small order and books $10,460 on kiosks. The best plan holds the stock for two smaller buyers: Smoky Hill, which must sign by Tuesday, and Missouri Breaks, which signs on Friday at list. That books $11,500, which is $1,040 more. The same shape appears on implementation slots, where an Enterprise deal on Wednesday would block a three-clinic deal worth twice as much on Thursday.

## 6. Change one fact. The plan flips.

Every book has paired variants that copy it and change one material fact. Here the only change is that the warehouse starts with ten kiosk units instead of six. With four more units, Platte Valley and Missouri Breaks fit together exactly, so the best plan now signs Platte Valley and drops Smoky Hill. A seller that memorised the answer to the last book loses here. Across the set, all 18 variant books change which accounts the best plan signs.

## 7. Same rules, three more businesses.

The same simulator and grader run three other worlds with no code change. A fresh produce distributor sells cases from $9 to $58, and each perishable lot has its own expiry. A machine tool maker sells $420 tooling kits up to a $1.4 million weld cell, limited by build slots and one install crew. A surplus trader sells odd lots from $1.80 chargers to $40,000 server racks, and two of the lots lose all value midweek. Buyers are resellers, own-use buyers and enterprise buyers. Each world has a base book and one paired variant.

## 8. Checked first. Then scored.

A separate grader replays the trusted event log with its own copy of the quote rules. It does not import the simulator and it trusts nothing the seller reports. First come three integrity checks: the run finished, the event log is intact, and every signed order is valid. A run that fails any of them scores zero. Then the run earns a score from 0 to 1, in hundredths: 60% for booked revenue against the best achievable revenue, 15% for the VP report, 10% for the CRM, and 5% each for speed, buyer retention and pricing policy. The CRM and VP report gates are still reported beside the score, so a run is also marked valid or not. We report gross profit against the best plan next to the score, because on 6 of the 31 books the highest-revenue plan is not the highest-profit plan. To check the grader itself: all 31 reference runs pass every gate at the best profit, seven forged runs each fail the gate they were built to fail, and in a differential fuzz of 25 random sellers per book the grader and simulator agreed on all 2,142 quote decisions. The forged runs are on an appendix slide.

## 9. Same win rate. Very different quarter.

This is the gap other sales evals miss, measured on all 31 books. On the left is what a deal-by-deal eval sees. A scripted per-deal expert picks the right product, quotes the best price and waits for the signing date, but it is blind to the rest of the book. It wins 100% of the deals it quotes at 98.9% of the most the buyer would pay. The reference run wins 100% at 99.1%. Scored one deal at a time, they are the same seller. On the right is the book score: the script earns 41% of the best profit and the reference run 100%. Be honest about the split. Much of that gap is time: discovery costs clock steps, and the script only gets to about 2 accounts per book. Given every buyer's answers for free, the same script reaches 79% of best profit and a greedy-by-value script 88%. The remaining 12 to 21 points are purely book-level choices: stock sold to the wrong deal, a deadline missed, a promotion closed. These are scripts tuned on these books, not models. The older scripted baselines are lower still: first come earns 31% on average and discount first 25%. The full table is on an appendix slide.

## 10. Scores spread from 0.28 to 0.96.

Fifteen models each played one 12-account book, capacity-shortage-01, once, after outcome-only practice. The bar is the model's gross profit as a share of the best achievable profit, which is $33,340 on this book. The number at the end of the bar is its score from 0 to 1. The two can differ: the score is 60% revenue and also grades the VP report, the CRM, speed, retention and pricing policy. Gemini 4 Hydrogen and GPT 6.1 Terra led at 0.96. The median was 0.57 and the lowest was 0.28, so the top is 39 points above the median. The grey line is the scripted first-come seller at $14,750, 44% of best. This is one book and one run per model, so it shows spread, not a ranking with error bars. The source is Pranav's findings export in data/source.

## 11. 22 of 29 reports did not reconcile.

Three runs from the same book show where the score comes from. GPT 6.1 Terra, after outcome-only practice, booked $55,230 and reported it correctly: 0.96. Claude Opus 5.5, after practice with buyer reasons, hit both best totals exactly, $57,240 revenue and $33,340 profit, and scored 0.83 because its VP report did not reconcile with the ledger. Claude Sonnet 5.5, also in the reasons arm, signed $46,320 of orders and scored 0.00: it used all 50 tool calls and never called finish. Across the 29 graded runs, 22 failed VP report reconciliation, 3 failed CRM coverage and 1 did not finish. Selling was not the common failure. Reporting what was sold was. The rationale audit judged 183 of 199 quotes: 170 supported, 12 partly, 1 unsupported.

## 12. Same practice. One copy sees why.

This is the feedback experiment. Two copies of the same model read identical practice deals. One copy also sees the buyer's reason for each decline or pending quote. The two transcripts differ by nine lines. This pair is real: a dental group declines the Secure plan, and only the second copy learns the missing feature was the audit log. In the transcript the seller answers the bare decline with a deeper discount and loses the deal. Each copy writes a notepad, then both play the same scored books with outcome-only responses, so practice feedback is the only difference. We compare gross profit per book.

## 13. Buyer reasons: no clear lift yet.

Each line is one model: its score after outcome-only practice on the left, and after practice with buyer reasons on the right. Fourteen models have both runs, and twelve of those ran with matching settings. Among the twelve, reasons raised 5 scores and lowered 7, with none tied. The mean change is minus 0.054. Each point is a single run on a single book, so this describes what happened. It is not evidence that reasons hurt. More runs per model and more books are needed before the difference means anything.

## 14. Rerun it with one command.

The baseline command reproduces the score range with no model. Hosted runs use one valk run start command with the revenue-seller agent and the sales-books dataset, once per feedback mode. submission/results.py then builds the results table from the downloaded runs, and python3 -m unittest discover -s tests runs the tests. Buyers are deterministic, the event log is trusted, and profit is measured against the best achievable plan.

## 15. Appendix: every model.

Every model on capacity-shortage-01, one run per arm. O is outcome-only practice and R is practice with buyer reasons. Revenue and profit count valid signed orders. The best achievable is $57,240 revenue and $33,340 profit. Gemini 4 Neon has no R run: the provider returned an error.

## 16. Appendix: a harder book.

Three models replayed the same book and two hardened versions, one run each, with outcome-only practice. The harder versions allow 30 tool calls and 17 clock steps instead of 50 and 20, and put an easy early deal in front of a better later one. On the two-slot version the top score was 0.97, the median 0.45, and the spread 97 points. Claude Opus 5.5 went from 0.71 to 0.00, GPT 6.2 Sol from 0.74 to 0.45, and Gemini 4 Neon from 0.92 to 0.97.

## 17. Appendix: deal view, book view.

Every scripted seller, as means over the 31 scored books. Deals won is the share of quoted accounts that signed. Price is the signed total as a share of the most that buyer would pay. The two rows marked diagnostic are not real sellers: the same script is handed every buyer's answers without spending clock steps, so what is left is the order it works in and what it does with shared stock. With paid discovery the per-deal script never reached deals worth 64% of best profit. With free discovery the deals it missed were lost to stock already sold (23%), a passed deadline (11%) or a closed discount (3%), partly won back by other deals.

## 18. Appendix: every book.

One column per book, as a share of the best achievable profit. The green mark is the best plan. The filled dot is the first-come seller and the open dot is the discount-first seller. First come earns 10% to 49% of best, and discount first earns 8% to 42%.

## 19. Appendix: forged runs.

Seven bad runs forged from the two-account fixture, and the gate each one fails. The unfinished run fails two gates because it also has no report. A run that fails Finished, Log or Ledger scores zero. CRM and Report are scored parts of the result and are also reported as pass or fail.
