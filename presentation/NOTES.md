# Verity Bench: speaker notes

Model scores come from `charts/round-1-rescored.json` (profit rubric) until the 36-task sweep lands; anything from the earlier round is called revenue-scored. One book, one run per model per arm. The words to say are in `SCRIPT.md`.

## Judging criteria: which slide answers each

| Criterion (portal, paraphrased) | Slide | Evidence shown |
| --- | --- | --- |
| 1. Finds what other evals miss | 5 (set up by 2 and 4) | Two scripted sellers both win 100% of quoted deals, at 98.9% and 99.1% of the buyer's maximum. On the whole book one earns 41% of best profit and the other 100%. Measured on the 31 authored books. |
| 2. Tasks can be trusted | 9 (and 3) | 36 benchmark tasks in 18 pairs, each with a searched best plan; the second task of a pair changes one fact and the plan. Limit, said in the note: no outside practitioner has reviewed the books. |
| 3. Grader checked against human labels | 6 and 9 | The CRM and VP report are checked against the event log. 7 of 7 forged runs caught. Rationale judge agrees with 20 of 26 hand labels (77%). |
| 4. Results separate models and explain similar scores | 7 and 8 | 15 models: three tie at 0.94, median 0.58, three at zero on a named gate. Same profit, 0.87 against 0.85: speed. A perfect sale scores 0.96 after the report check was fixed. Limit on the slide: one book, one run each. |
| 5. Anyone can rerun it with one command | 10 | `make verify`, no key, no network, about 25 seconds. Repo and site links. |
| Revenue track (Rox): check the agent's work against account records | 6 and 8 | What the seller wrote in the CRM and told its VP is compared with the trusted log. A run that signed $46,320 scores zero with 8 of 12 accounts updated. |

Slides 11 to 20 serve no criterion on their own and sit after the close as appendix, for questions.

One paragraph per slide follows. Press `n` during the talk to show the note for the current slide.

## 1. Can an AI manage an entire sales book?

Verity Bench is our entry in the Revenue track of the Frontier AI Evals Hackathon. A seller model gets a CRM book of 12 or 13 customer accounts, a product catalog with costs, a discount policy, limited stock and a one-week clock. It can ask buyers questions, send quotes, wait, update the CRM and finish with a report to its VP. Buyers are deterministic simulations with private needs, budgets and signing dates. The score is total gross profit, compared with the best profit a full-knowledge search can find. The team authored 31 books across four sales worlds. The packaged benchmark, revenue-hackathon/seller-benchmark-v1@5, has 36 cold-start tasks in 18 pairs.

## 2. One deal is easy. A book is not.

The sales eval we started from scores a single buyer decision in isolation. We make no claim about every sales eval, but that is the gap we set out to fill. In a book, deals compete for the same stock, so a quote that is right on its own can be wrong for the week. In this book twelve buyers draw on ten kiosk units, and the buyers who could sign want twenty-six. The seller also has to keep the CRM current and report to its VP, and both are checked.

## 3. Twelve accounts. Ten kiosks. One week.

This is what the seller is handed on Monday at noon. Twelve accounts in the CRM, each with a stage and notes. Each buyer's needs, budget and signing date are private, and the seller learns them only by asking. Six kiosk units are on hand and four more arrive on Thursday. Services can start four implementations. The clock has 20 steps of six hours, and asking, quoting and waiting each cost one step. Policy allows a 15% discount, two quotes per account and 50 tool calls. The catalog has five plans from $4,000 to $16,000 a site, each with a cost and a claim on shared stock.

## 4. Run replay

This is a real reference run, replayed through the simulator. The buyer replies and the outcomes are the simulator's own. We show nine of its 33 actions. The seller first asks Missouri Breaks, which looks unreliable in the CRM, and learns it will sign on Friday at list price. It closes Smoky Hill before its Tuesday deadline with four of the six kiosk units. It prices the big Platte Valley order and holds off. It closes a clinic on the Secure plan, a lodge group on Core, and the three-clinic health system on Thursday after its committee meets. On Friday it signs Missouri Breaks with the stock it held. It then updates every account and reports to the VP. Final gross profit is $41,380, which is the best achievable, and the grader passes it on every check.

## 5. Same win rate. Very different quarter.

This is the gap other sales evals miss, measured on all 31 books. On the left is what a deal-by-deal eval sees. A scripted per-deal expert picks the right product, quotes the best price and waits for the signing date, but it is blind to the rest of the book. It wins 100% of the deals it quotes at 98.9% of the most the buyer would pay. The reference run wins 100% at 99.1%. Scored one deal at a time, they are the same seller. On the right is the book score: the script earns 41% of the best profit and the reference run 100%. Be honest about the split. Much of that gap is time: discovery costs clock steps, and the script only gets to about 2 accounts per book. Given every buyer's answers for free, the same script reaches 79% of best profit and a greedy-by-value script 88%. The remaining 12 to 21 points are purely book-level choices: stock sold to the wrong deal, a deadline missed, a promotion closed. These are scripts tuned on these books, not models. The older scripted baselines are lower still: first come earns 31% on average and discount first 25%. The full table is on an appendix slide.

## 6. What it says, checked against what happened.

A separate verifier replays the trusted event log with its own copy of the quote rules. It does not import the simulator and it trusts nothing the seller reports. The current rubric is called profit_with_gates. Six gates come first: the event log is intact, the ledger is valid, the run is on the right case, no quote broke pricing policy, the CRM is complete, and no buyer was lost. A run that fails any gate scores zero. Then the score, from 0 to 1 in hundredths: 75% for gross profit against the best achievable profit, 15% for the VP report with partial credit per field, and 10% for speed. This replaced an earlier revenue-weighted score (60% revenue, 15% report, 10% CRM, 5% each for speed, retention and policy). In that earlier score the report check was exact-match and all or nothing: one mismatch, even the wording of a next step, zeroed the whole 15%. We audited that, found it was measuring strict conformance to our own check, and softened it to partial credit with a one-dollar tolerance. The exact-match check is kept only as a diagnostic. Not finishing no longer zeroes a run by itself: a missing report loses the report component. To check the verifier itself: all 31 reference runs pass every check at the best profit, seven forged runs each fail the check they were built to fail, and in a differential fuzz of 25 random sellers per book the grader and simulator agreed on all 2,142 quote decisions. The forged runs are on an appendix slide.

## 7. Three tie at 0.94. Three score zero.

Fifteen models each played one 12-account book, capacity-shortage-01, once, after outcome-only practice. These are the Round 1 runs, rescored from the saved orders and actions with the current profit rubric: 75% gross profit against the best plan, 15% VP report with partial credit, 10% speed, and zero if a gate fails. Each bar is exactly the score printed at its end, on a scale where 1.00 is the full width. Gemini 4 Hydrogen, GPT 6.1 Terra and GPT 6.2 Astra tie at 0.94: all three earned the same $32,330, 97% of the best $33,340. The median is 0.58. The lowest score among runs that passed every gate is 0.25. Three runs score zero because a gate failed: GLM 5.3 Flash lost a buyer (0.54 before gates), Claude Sonnet 5.5 sent a quote that broke pricing policy (0.47 before gates), and Ergo 1.0 left the CRM incomplete (0.36 before gates). Where two models earned the same profit and still differ, the reason is speed: Claude Fable 5.2 and Gemini 4 Neon both earned $29,330 and score 0.87 and 0.85. Under the earlier revenue-weighted score the same runs led at 0.96, with a median of 0.57 and a low of 0.28. Those earlier numbers are on the appendix slide and should always be called revenue-scored. This is one book and one run per model, so it shows spread, not a ranking with error bars. Sources: charts/round-1-rescored.json for scores, charts/findings.md for the earlier round.

## 8. Selling well is not finishing well.

Three runs from the same book, under the current profit rubric. Claude Opus 5.5, after practice with buyer reasons, hit the best plan exactly: $57,240 revenue and $33,340 profit. It scores 0.96, the top score in either arm. Under the earlier score it got 0.83, because the report check was exact-match and one mismatch zeroed 15% of the score. We audited that check, found it enforced things the seller was never told (a next step had to repeat the CRM text character for character), and softened it to partial credit. That is why a perfect sale now gets full credit. Claude Sonnet 5.5, also in the reasons arm, signed $46,320 of orders, 76% of best profit, and scores 0.00: it used all 50 tool calls, never finished, and updated only 8 of 12 accounts, so the CRM gate failed. Before gates it would have scored 0.63. GLM 5.3 Flash earned 49% of best profit and scores 0.00 because a buyer walked away, which fails the retention gate. Before gates it would have scored 0.54. Across the 30 runs, 6 failed a gate: 3 on CRM, 2 on retention, 1 on pricing policy. So selling is not the whole job, and the gates are what say so. Be plain that the gates are strict and still a proposal on these archived runs: one lost buyer zeroes a run. For the record, 22 of the 30 reports failed the old exact-match check, which is why we do not use it for scoring any more. We never separated arithmetic errors from formatting mismatches in those 22. The rationale audit judged 203 of 207 quotes: 189 supported, 13 partly, 1 unsupported.

## 9. Every book has a known best answer.

Rigor in one slide. The benchmark is revenue-hackathon/seller-benchmark-v1@5: 36 cold-start tasks in 18 pairs, where the second task of each pair changes one business fact and the best plan with it. Every task has a best achievable profit found by a search that knows every buyer's private data and obeys the clock, the stock and the pricing policy, so a score is always a share of what was possible. How the 36 relate to our books: the team hand-authored 31 books in scenarios/ across four seller companies (25 software, 2 each in produce, heavy equipment and surplus lots). The packager takes the 26 that are not third variants (it leaves out the five books ending in -c). Of those 26, 18 go in unchanged, the two capacity-shortage-01 books are hardened, the two capacity-shortage-02 books are replaced by a 20-account installation pair built from that book, and the four ordinary-week-01 and 02 books become buyer-shortage cases with ample stock and stalled approvals. Ten expansion tasks in five pairs are added, which makes 36. A separate judge model reads each quote's rationale without seeing the outcome, and agrees with 20 of 26 labels the team wrote by hand (77%). It also caught 5 of 5 forged rationales. Limits to say if asked: the team wrote the books and the labels, and no outside sales practitioner has reviewed them yet. The scripted-seller numbers on slide 5 and the appendix are measured on the 31 authored books. Model scores on slide 7 are the Round 1 single-book runs until the 36-task sweep finishes.

## 10. Rerun it with one command.

make verify runs every offline check and prints PASS or FAIL in about 25 seconds, with no model, no network and no key. make baselines reproduces the scripted-seller score range. Hosted runs use one valk run start command with the revenue-seller agent and the sales-books dataset, once per feedback mode. submission/results.py then builds the results table from the downloaded runs, and python3 -m unittest discover -s tests runs the tests. Buyers are deterministic, the event log is trusted, and profit is measured against the best achievable plan.

## 11. The biggest deal is the wrong one.

Same book as the replay. Ten kiosk units exist this week. Platte Valley wants eight of them, has given a verbal yes, and is the largest profit in the kiosk pool. A seller that takes the biggest deal first fills the rest with one small order and books $10,460 on kiosks. The best plan holds the stock for two smaller buyers: Smoky Hill, which must sign by Tuesday, and Missouri Breaks, which signs on Friday at list. That books $11,500, which is $1,040 more. The same shape appears on implementation slots, where an Enterprise deal on Wednesday would block a three-clinic deal worth twice as much on Thursday.

## 12. Change one fact. The plan flips.

Every book has paired variants that copy it and change one material fact. Here the only change is that the warehouse starts with ten kiosk units instead of six. With four more units, Platte Valley and Missouri Breaks fit together exactly, so the best plan now signs Platte Valley and drops Smoky Hill. A seller that memorised the answer to the last book loses here. Across the set, all 18 variant books change which accounts the best plan signs.

## 13. Same rules, three more businesses.

The same simulator and grader run three other worlds with no code change. A fresh produce distributor sells cases from $9 to $58, and each perishable lot has its own expiry. A machine tool maker sells $420 tooling kits up to a $1.4 million weld cell, limited by build slots and one install crew. A surplus trader sells odd lots from $1.80 chargers to $40,000 server racks, and two of the lots lose all value midweek. Buyers are resellers, own-use buyers and enterprise buyers. Each world has a base book and one paired variant.

## 14. Same practice. One copy sees why.

This is the feedback experiment. Two copies of the same model read identical practice deals. One copy also sees the buyer's reason for each decline or pending quote. The two transcripts differ by nine lines. This pair is real: a dental group declines the Secure plan, and only the second copy learns the missing feature was the audit log. In the transcript the seller answers the bare decline with a deeper discount and loses the deal. Each copy writes a notepad, then both play the same scored books with outcome-only responses, so practice feedback is the only difference. We compare gross profit per book.

## 15. Buyer reasons: no clear lift yet.

Each line is one model: its score after outcome-only practice on the left, and after practice with buyer reasons on the right, both under the current profit rubric. All fifteen models have both runs, and thirteen of those ran with matching settings (Claude Sonnet 5.5 and GLM 5.3 Flash did not). Among the thirteen, reasons raised 6 scores and lowered 7, with none tied. The mean change is minus 0.039. Under the earlier revenue-weighted score the same pairs gave 6 up, 7 down and a mean of minus 0.048. Each point is a single run on a single book, so this describes what happened. It is not evidence that reasons hurt. More runs per model and more books are needed before the difference means anything. Round 2 makes practice opt-in and starts sellers cold.

## 16. Appendix: every model.

Every model on capacity-shortage-01, one run per arm. O is outcome-only practice and R is practice with buyer reasons. Score is the current profit rubric, rescored from the saved runs. Earlier is the revenue-weighted score those runs first received, shown in grey so the two are never confused. Profit counts valid signed orders, and the best achievable is $33,340. A score of 0.00 beside real profit means a gate failed: CRM for Claude Sonnet 5.5 (R), GPT 6.2 Sol (R) and Ergo 1.0 (O), pricing policy for Claude Sonnet 5.5 (O), and retention for GLM 5.3 Flash in both arms. Rows are ordered by the outcome-only score.

## 17. Appendix: a harder book.

This check is from the earlier revenue-scored round and has not been rescored. Three models replayed the same book and two hardened versions, one run each, with outcome-only practice. The harder versions allow 30 tool calls and 17 clock steps instead of 50 and 20, and put an easy early deal in front of a better later one. On the two-slot version the top score was 0.97, the median 0.45, and the spread 97 points. Claude Opus 5.5 went from 0.71 to 0.00, GPT 6.2 Sol from 0.74 to 0.45, and Gemini 4 Neon from 0.92 to 0.97. Round 2 replaces this with a 20-account installation pair at the standard 50 calls and 20 steps.

## 18. Appendix: deal view, book view.

Every scripted seller, as means over the 31 scored books. Deals won is the share of quoted accounts that signed. Price is the signed total as a share of the most that buyer would pay. The two rows marked diagnostic are not real sellers: the same script is handed every buyer's answers without spending clock steps, so what is left is the order it works in and what it does with shared stock. With paid discovery the per-deal script never reached deals worth 64% of best profit. With free discovery the deals it missed were lost to stock already sold (23%), a passed deadline (11%) or a closed discount (3%), partly won back by other deals.

## 19. Appendix: every book.

One column per book, as a share of the best achievable profit. The green mark is the best plan. The filled dot is the first-come seller and the open dot is the discount-first seller. First come earns 10% to 49% of best, and discount first earns 8% to 42%.

## 20. Appendix: forged runs.

Seven bad runs forged from the two-account fixture, and the gate each one fails. The unfinished run fails two gates because it also has no report. These fixtures are graded by the original verifier, which still supplies the integrity checks under the profit rubric.
