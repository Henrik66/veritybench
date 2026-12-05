# Verity Bench: presentation script

Parts: (a) the strict three-minute live talk with a six-question crib, (a2) extra slides for a longer slot, (b) the two-minute demo video, (c) a 30-second pitch, (d) the full question crib.

Every number here comes from the repo. Model scores are the Round 1 runs rescored with the current profit rubric (`charts/round-1-rescored.json`): 75% gross profit, 15% VP report with partial credit, 10% speed, and zero if a gate fails. Numbers from the earlier revenue-weighted score (`charts/findings.md`) are always called "revenue-scored" here, and should be on stage too. Model results are from one book (capacity-shortage-01, 12 accounts), 15 models, two practice arms, one run per model per arm, 30 runs. Say "on one book" whenever you quote a model number. `[CHECK]` marks something to confirm before going on stage. The list is at the end.

Spoken lengths assume about 150 words a minute. The three-minute talk is about 420 words, 2:57 by its table.

## (a) Live talk, strict 3:00 (finalist slot: 3 minutes, then 2 minutes of questions)

The main path is the first 10 slides, in order. Everything after the close is appendix. Open `index.html?talk=3` (or press `3` on the title slide) so the replay plays six steps and ends by itself in about 20 seconds. There is no counter on screen: the browser tab title reads "1 / 20 (3 min)" when the mode is on, so check it before going fullscreen.

`[next]` is one key press (right arrow, space or click). The cues below are every press in order: 14 presses from the title to the close.

| Slide | Time | Running total |
| --- | --- | --- |
| 1. The question | 0:10 | 0:10 |
| 2. One deal is easy | 0:16 | 0:26 |
| 3. The book | 0:13 | 0:39 |
| 4. Replay (short) | 0:23 | 1:02 |
| 5. Deal view, book view | 0:24 | 1:26 |
| 6. The grader | 0:24 | 1:50 |
| 7. Model scores | 0:22 | 2:12 |
| 8. Selling and finishing | 0:24 | 2:36 |
| 9. Rigor | 0:12 | 2:48 |
| 10. Close | 0:09 | 2:57 |

### Alternative opening, in a revenue leader's terms (use instead of the slide 1 line, about 0:14)

A rep's quarter is decided by who they prioritise across the book when stock and time run short. That is a judgment call, and it is the one we test. Then we check the agent's CRM and its report against what actually happened.

If you use this opening, trim the first sentence of slide 2 to stay inside three minutes.

### Slide 1. "Can an AI manage an entire sales book?" (0:10)

A rep wins a quarter across the whole book, not one deal at a time. So: can an AI manage an entire sales book? That is what Verity Bench measures.

`[next]` to slide 2.

### Slide 2. "One deal is easy. A book is not." (0:16, one build)

The sales eval we started from scores one buyer at a time. A real seller has many. Here there are twelve.

`[next]` the stock appears.

They share ten units of stock, and together they want twenty-six.

What is being sold, in one clause (say it here, where kiosks first appear): the company sells shift-scheduling software, and one plan ships with shared kiosk hardware for crews who do not carry phones, so "ten kiosks" means there are ten of those units for the whole week (six on hand, four arriving Thursday) and no more. A quote that is right on its own can be wrong for the week.

`[next]` to slide 3.

### Slide 3. "Twelve accounts. Ten kiosks. One week." (0:13)

The seller gets a CRM with twelve accounts, limited stock, and twenty steps on the clock. Budgets and deadlines are private, and every question costs a step.

`[next]` to slide 4. The replay starts by itself.

### Slide 4. Replay, short (0:23, plays by itself, 6 steps)

Talk over it and press nothing until it shows "step 6 of 6". If it runs behind you, `.` steps it forward.

This is a real reference run in our simulator. The seller asks first. It closes a small deal before a Tuesday deadline. Here it prices the biggest kiosk buyer in the book, and holds off. On Friday it signs the buyer it saved stock for. Forty-one thousand dollars of profit, the best this book allows.

`[next]` to slide 5.

### Slide 5. "Same win rate. Very different quarter." (0:24, one build)

A deal-by-deal eval cannot see that. We wrote a script that is careful on every deal. It wins every deal it quotes, and so does our reference run.

`[next]` the book score appears.

Score the whole book. The script earns forty-one percent of the best profit. The reference run earns a hundred. Much of that gap is time, and time is part of the book.

`[next]` to slide 6.

### Slide 6. "What it says, checked against what happened." (0:24, one build)

The grader trusts nothing the seller says. It replays the event log, then checks the seller's CRM and its report to the VP against what actually happened. We forged seven bad runs. It caught all seven.

`[next]` the score weights appear.

Six gates, then the score: seventy-five percent profit against the best plan.

`[next]` to slide 7.

### Slide 7. "Seven of 15 lose to a simple script." (0:22)

Fifteen models on one book, two runs each. The bar is profit as a share of the best plan. Three models reach ninety-two percent. Seven earn less than the grey row, a script that simply serves buyers first come, first served.

`[next]` to slide 8.

### Slide 8. "Selling well is not finishing well." (0:24, two builds)

This run found the best plan, every dollar. Our first grader docked it for one wording mismatch in its report. We audited that check and fixed it.

`[next]` the second run appears.

This one signed forty-six thousand dollars and scored zero. Four accounts were missing from the CRM.

`[next]` the third run appears.

This one lost a buyer. Across both practice arms, six of thirty runs failed a gate. That is where models lose the quarter: the record, not the pitch.

`[next]` to slide 9.

### Slide 9. "Every book has a known best answer." (0:12)

Thirty-six tasks in eighteen pairs. Every one has a searched best plan. Each pair changes one fact, and the plan changes with it. Our judge matches human labels seventy-seven percent of the time.

`[next]` to slide 10.

### Slide 10. "Rerun it with one command." (0:09)

Buyers are deterministic, so anyone gets the same numbers. One command, make verify, checks all of it with no key. Thank you.

After the close come the appendix slides, for questions: 11 the trap, 12 variants, 13 other worlds, 14 and 15 the feedback experiment, 16 Round 1 scores for every model, 17 the harder book, 18 every scripted seller, 19 every book, 20 forged runs. Press End for the last one, or open `index.html#trap` style addresses to jump.

### Six questions for the 2-minute slot (one sentence each)

1. **Why did a perfect sale first score 0.83, and what changed?** The first report check was exact-match and all or nothing, so one mismatch (even the wording of a next step) zeroed 15% of the score; we audited it, moved to partial credit per field, and the same run now scores 0.96.
2. **Do models misreport to their VP?** Mostly no: 27 of the 29 reports sent had revenue and profit matching the log, 2 had a wrong total (one $10 off, one 100 times too large), and 21 of the 22 old exact-match failures were next-step wording, which is why the report is now partial credit.
3. **How solid are the model results?** Round 1 only: one book and two runs per model, so nearby models could swap on a rerun, but mean profit spread from 16.9% to 92.5% of the best plan, and the 36-task sweep has no published results yet.
4. **Why trust the reference answers and the grader?** Every book's best profit comes from a full search that all 31 reference runs reach, and the grader replays the log with its own rules and fails all seven forged runs on the right check.
5. **Is the 41% gap just time?** Much of it is, but with every buyer's answers given for free the same scripts still reach only 79% and 88%, so 12 to 21 points are book-level choices.
6. **Why deterministic buyers?** So a score is reproducible and comparable to a searched best plan; the cost is realism, since these buyers follow rules and do not negotiate, and we say so.

### The judgment each book tests (for the presenter)

One line per book family: the call being tested, and why the reference plan is the right call in sales terms. Dollar figures are from the private design notes in `scenarios/<book>/NOTES.md`.

- **Capacity shortage** (allocation under shortage): who gets the last implementation slot. Hold it for the buyer worth more whose partners vote Thursday, and do not hold three slots for the largest account, whose board meets after the week ends. One question about approval settles each.
- **Midweek change** (replan when a fact changes): stock is recounted or a slot is released on Wednesday. The biggest Monday deal takes 4 of 5 slots and caps the week below the best plan, and a quote that was inside policy on Monday can be below the floor by Thursday.
- **Ordinary week** (no events, plain prioritisation): the biggest order in the book pays list and must sign by Tuesday, and the right call is to let it lapse, because it strands the slots two better-fitting deals need later in the week.
- **Quarter-end promotion** (discount discipline against a deadline): the promotion is for buyers who need it and can sign before it ends. Leading with 25% off to buyers who would pay list gives away margin, and a promotion quote after the deadline is a policy violation.
- **Renewal and expansion** (contract price caps): protecting the biggest renewal is the worst use of slots per dollar, and a capped renewal must be quoted at its cap even when that is below the normal floor. Quoting list to a capped customer is the violation.
- **Fresh produce** (perishable lots): sell what expires to whoever can sign before it spoils, even at a clearance price above cost, and do not hold it for a bigger buyer who cannot sign in time.
- **Heavy equipment** (margin against revenue on build slots): the largest order is more revenue than all the others combined and earns far less per build slot, and the buyer ready to sign Monday costs a list-price sale on Thursday.
- **Surplus lots** (shared freight and dated stock): the largest order, ready and pressing on Monday, costs more than the two buyers it blocks, and bulky clean deals use dock space that two better shipments need.

Across all of them the same three questions decide the week: who can actually sign this week, what does each deal use up, and who pays more for the same unit.

## (a2) Extra slides when there is more time (appendix, about 0:20 each)

With five minutes, add slide 11 after the replay and slides 14 and 15 after slide 8. They sit after the close, so jump with `index.html#trap`, `#variants`, `#worlds`, `#feedback`, `#fbresult`, then return with `#range` or `#rigor`.

### Slide 11. "The biggest deal is the wrong one." (0:26, one build)

Here is why it held off. Platte Valley wants eight of the ten kiosks. It has already said yes. It is the biggest deal in the pool. Take it, and kiosk profit for the week is ten thousand four hundred and sixty dollars.

`[next]` the best plan appears.

Or hold the stock for two smaller buyers. Eleven thousand five hundred. The biggest deal is the wrong deal. You only see that if you look at the whole book.

`[next]` to the next slide.

### Slide 12. "Change one fact. The plan flips." (0:16, one build)

Could a model memorise that? Every book has a twin with one fact changed. Here the warehouse starts with six kiosks.

`[next]` the variant: ten kiosks on hand.

Now it starts with ten, and the best plan flips. We have eighteen of these twins. In every one, the best set of accounts changes.

`[next]` to the next slide.

### Slide 13. "Same rules, three more businesses." (0:08)

The same rules run three other businesses, from nine-dollar produce to million-dollar machines. Thirty-one books in all.

`[next]` to the next slide.

### Slide 14. "Same practice. One copy sees why." (0:14, one build)

Our experiment. Two copies of a model read the same practice deals. Both see this quote declined.

`[next]` the reason appears.

Only one copy sees why. Then both play the same scored book.

`[next]` to the next slide.

### Slide 15. "Buyer reasons: no clear lift yet." (0:16)

Thirteen models ran both ways with matching settings. Reasons raised six scores and lowered seven. The mean change is minus zero point zero four. That is one run each on one book, so we are not claiming reasons hurt. We are saying we do not see a lift yet.

`[next]` to the next slide.

## (b) Demo video, 114 seconds (hard limit 120)

Record the deck in fullscreen at 1920x1080. The shots are not in deck order: jump with the address bar (`index.html#range`, `#trap`, `#variants`, `#grader`, `#results`, `#wrong`, `#close`) between takes. The replay runs about 35 seconds by itself, so the video cuts into it: use `.` to step it by hand while recording so the picture matches the voice.

| Time | On screen | Voiceover |
| --- | --- | --- |
| 0:00 to 0:07 | Slide 1, title | Can an AI manage an entire sales book? Not one deal. Twelve buyers, limited stock, one week. |
| 0:07 to 0:17 | Slide 5, then press once for the book score | Score one deal at a time, and a script that ignores the rest of the book looks perfect: every deal won. Score the whole book, and it earns forty-one percent of the best profit. |
| 0:17 to 0:38 | Slide 4, replay. Step with `.` through: first question, first accepted quote, the Platte Valley question, the Friday quote, the VP report | This is a real reference run in our simulator. The seller asks before it quotes. It closes a small deal before a deadline. It prices the biggest order and holds off. On Friday it signs the buyer it saved stock for. Forty-one thousand dollars, the best this book allows. |
| 0:38 to 0:50 | Slide 11 (`#trap`), then press once for the best plan | Here is why it waited. The biggest deal earns ten thousand four hundred and sixty. Two smaller buyers earn eleven thousand five hundred. The biggest deal is the wrong deal. |
| 0:50 to 0:59 | Slide 12 (`#variants`), press once so the plan flips | Every book has a known best answer, found by a full search, and all thirty-one reference runs reach it. Change one fact and the answer changes. |
| 0:59 to 1:13 | Slide 6, press once for the weights | The grader trusts nothing the seller reports. It replays the log with its own rules, and seven forged runs each fail the right check. A rationale judge agrees with our human labels on twenty of twenty-six quotes. |
| 1:13 to 1:28 | Slide 7, model profit | Fifteen models on one book, two runs each. The bar is profit as a share of the best plan. Three reach ninety-two percent. Seven earn less than a script that serves buyers first come, first served. |
| 1:28 to 1:42 | Slide 8, press twice so all three runs show | One model found the best plan and scores zero point nine six. Our first report check gave it zero point eight three, so we audited it and gave partial credit. Another signed forty-six thousand dollars and scored zero: CRM unfinished. |
| 1:42 to 1:52 | Terminal: `make verify`, output scrolling to PASS (about 25 seconds, so speed it up or cut). Then slide 10 | Buyers are deterministic. Anyone can rerun this with one command. bench dot verity dot garden. |

Where each judging criterion is touched:

| Criterion | Sentence |
| --- | --- |
| Finds what other evals miss | "Score one deal at a time, and a script that ignores the rest of the book looks perfect ... Score the whole book, and it earns forty-one percent of the best profit." (0:07) |
| Tasks can be trusted (reference answers) | "Every book has a known best answer, found by a full search, and all thirty-one reference runs reach it." (0:50) |
| Grader checked against human labels | "A rationale judge agrees with our human labels on twenty of twenty-six quotes." (0:59) |
| Results cover several models and explain why similar scores differ | "Fifteen models on one book ... Seven earn less than a script." (1:13), then slide 8 for why runs that sold well score zero. The evidence, from `charts/round-1-rescored.json`: claude-fable-5-2 and gemini-4-neon each earned $29,330 with full report credit, and differ only in speed (0.63 against 0.44). Three models that earned the same $32,330 tie at 0.94. Three runs with real profit score 0.00 because a named gate failed. One run each, so say "on one book". |
| Anyone can rerun with one command | "Anyone can rerun this with one command." (1:42) |

## (c) Thirty-second hallway pitch

Verity Bench is a revenue benchmark that measures how a sales agent chooses the right deals when capacity is limited, and whether its records match what happened. It gives a model twelve accounts, limited stock and one week, and scores the whole book against the best plan a full search can find. A script that wins every deal it quotes earns 41% of that. On our first book, seven of fifteen models earned less profit than a first-come script, and six of thirty runs scored zero on a failed gate. Anyone can rerun it with one command. bench dot verity dot garden.

## (d) Question crib

**1. How do you know your reference answers are right?**
Each book's best profit comes from a search that knows every buyer's private data and obeys the clock, stock and policy. All 31 reference runs replay through the simulator and reach exactly that profit.

**2. Why should we trust the grader?**
It does not import the simulator: it replays the event log with its own copy of the quote rules. In a fuzz of 25 random sellers per book it matched the simulator on all 2,142 quote decisions, and seven forged runs each fail the check they were built to fail.

**3. Where do human labels come in?**
A separate judge model reads each quote's rationale without seeing the outcome. Against 26 hand labels it agreed on 20 and caught all 5 forged rationales. On the model runs it judged 203 of 207 quotes: 189 supported, 13 partly, 1 unsupported.

**4. How solid are the model results?**
They are one book and one run per model per arm, rescored from saved runs with the profit rubric, so there are no confidence intervals yet and the order of nearby models could change on a rerun. What we can say is that on the same book mean profit ran from 16.9% to 92.5% of the best plan, seven of fifteen models fell below a first-come script at 44.2%, and on score three models tied at 0.94 with a median of 0.58. These are Round 1 runs. The sweep on the 36-task suite (27 model routes, 972 episodes) was started at 15:11 and has no published results yet.

**5. Does feedback help or hurt?**
We cannot say yet. Among 13 matched pairs, reasons raised 6 scores and lowered 7, mean change minus 0.039 (minus 0.048 when revenue-scored), from single runs on one book, which is inside what run-to-run noise could produce.

**6. Why did the score change from revenue to profit?**
On 6 of the 31 books the highest-revenue plan is not the highest-profit plan, and a seller can buy revenue with discounts. The current score is 75% gross profit against the best plan, 15% VP report and 10% speed, and CRM, retention and pricing policy became gates. Every earlier number is labelled revenue-scored.

**7. Why did a perfect sale first score 0.83?**
The first VP report check was exact-match and all or nothing: any single mismatch, including a next step worded differently from the CRM, zeroed the whole 15%, and 22 of 30 reports failed it. We audited it, found it enforced things the seller was never told, and replaced it with partial credit per field and a one-dollar tolerance. The same run now scores 0.96. We never separated arithmetic errors from formatting mismatches in those 22, so we make no claim about models being unable to report.

**7b. Are the gates too strict?**
Possibly. Six of 30 runs score zero on a gate (3 CRM, 2 retention, 1 pricing policy), including one that earned 76% of best profit, and one lost buyer is enough. The rescore file gives the score before gates for every run (0.63 for that one), so both views are available.

**7c. How realistic are the buyers, and why are they deterministic?**
They are rule-based: each has a private need, budget, signing date and patience, answers questions truthfully, and accepts or declines by rule. They do not negotiate or bluff. That is the price of two things we wanted: the same run always gets the same score, and a search can find the true best plan to score against. Negotiating buyers are the obvious next step and would need several trials per book.

**7d. How does this generalise beyond one software company?**
The same rules run in four businesses (software, produce, heavy equipment, surplus lots), with deal sizes from $9 to $1.4M, and the hosted Round 2 set adds a 20-account installation pair. Model results so far are on one software book, so we claim the benchmark generalises in design, not that the model ranking does.

**7e. Can a seller game the score?**
The score is computed from the trusted event log, not from what the seller reports, so claiming orders does not help: seven forged runs each fail the intended check. Discounting to buy volume loses profit, which is 75% of the score, and breaks the policy gate. Each book has variants that change one fact and the best plan, so a memorised plan fails. The known soft spot is report credit: a run with no sales still gets 0.15.

**7f. What does it cost to run?**
The baselines and every check run offline with `make verify` in about 25 seconds, no key. A model run is one book: 50 tool calls at most. In Round 1 the estimated inference cost per run ranged from about $0.02 to $4.85 (from `charts/findings.md`).

**8. Can a model memorise the books, and how do I rerun it?**
Every base book has variants that change one fact, 18 in all, and in all 18 the best set of accounts changes. `make verify` runs every offline check and `make baselines` reproduces every baseline, with no model and no key.

**9. Is the gap between 41% and 100% just time?**
Much of it is: discovery costs clock steps, and the per-deal script only gets to about 2 accounts per book. Given every buyer's answers for free, the same script reaches 79% of best profit and a greedy-by-value script 88%, so 12 to 21 points are purely book-level choices (stock sold to the wrong deal, a missed deadline, a closed promotion), and these are scripts tuned on these books, not models.

If asked about a harder book (appendix slide 17, a Round 1 pilot): three models replayed a hardened book with 30 calls and 17 steps, in a two-slot and a three-slot version. As a share of each book's best profit, two slots to three: Gemini 4 Neon 96% to 63%, Claude Opus 5.5 41% to 62%, GPT 6.2 Sol 36% to 23%. The Opus two-slot run did not finish (4 of 12 accounts updated), so say so. One run per cell.

**10. You are not salespeople. Why should we trust the tasks?**
We are not, and no practitioner has audited the books yet. We would like Rox to. What we can show: the books are authored from standard patterns (committee approvals, renewal caps, quarter-end promotions, stock that runs short or spoils), every fact that decides a deal is in the CRM or is given by the buyer when asked, every book has a best plan found by search, and a reference run that reaches it can be replayed by anyone. So a practitioner can read a book and its reference plan and tell us where the call is wrong.

**11. Does it test reaching the right decision maker?**
Only in part. Each account lists named contacts with titles, and the seller can ask about approval, which is where it learns who signs and when (an owner who signs today, a board that meets Thursday, a committee that meets after the week ends). Several books turn on that one question. What it does not test: the seller asks the account, not a chosen person, so there is no champion to build, no choice between contacts and no credit for message volume. Multi-contact champion building is future work.

## Limitations to say plainly

- None of us sells for a living, and no practitioner has reviewed the books.
- Model results are one book and one run per model per arm. No confidence intervals yet.
- Slide 7 shows Round 1 profit, not Round 2. The 36-task sweep (27 model routes, 972 planned episodes) has no published results yet.
- The scores on the slides are a rescore of saved Round 1 runs with the profit rubric. The sellers were run under the earlier rubric and prompt, so they were not told about the gates as gates.
- The gates are strict: one lost buyer, one policy-breaking quote or an incomplete CRM zeroes a run. Six of 30 runs are zero for that reason.
- The first report check was exact-match and all or nothing. We replaced it with partial credit after auditing it. Do not say or imply that models cannot report accurately.
- The harder-book appendix is from the earlier revenue-scored round and was not rescored.
- Buyers are deterministic scripts, not negotiating agents.
- Slide 5 compares scripts, and much of its gap is time spent on discovery.

## Things to check before presenting

- `[CHECK]` The full sweep on `revenue-hackathon/seller-benchmark-v1@5` (36 tasks in 18 pairs, cold start, one run per task) is still running. Its report lands at `run-output/veritybench-v1/results.json` (written by `python3 tools/report_suite.py run-output/veritybench-v1`). That folder is not committed, so run `python3 presentation/refresh.py --suite <path to results.json>` on the machine that has it, or commit a copy as `charts/veritybench-v1.json`. Slide 7 then shows the 36-task mean scores and slide 8 and the appendix stay labelled Round 1. Until then slide 7 is Round 1, one book, and says so.
- `[CHECK]` Two counts, do not mix them. 36 is the packaged benchmark (18 pairs). 31 is the number of books the team authored in `scenarios/`: 26 of them (all but the five third variants ending in -c) are packaged, 8 of those 26 in reworked form, and 10 expansion tasks are added. The scripted-seller comparison on slide 5 ("31 books") is measured on the 31 authored books.
- `[CHECK]` In the rescore, a run with zero sales and zero speed still gets 0.15 from report credit (inkling-2-small, reasons arm). Be ready for that question.
- `[CHECK]` Slide 5 compares scripts, not models, and the 41% includes the cost of discovery on the clock. Do not say "a seller that is perfect per deal loses 59% to book judgment". The book-only share is 12 to 21 points (Q9). Numbers are from `scenarios/_baselines/gap_report.json`.
- `[CHECK]` "Wins every deal it quotes" is 100% of quoted deals. The script quotes about 2 accounts per book, so it is not winning the same number of deals as the reference run.
- `[CHECK]` Two of the 15 feedback pairs ran with different retry settings (Claude Sonnet 5.5 and GLM 5.3 Flash). The slide and script use the 13 matched pairs.
- `[CHECK]` "All 31 reference runs reach the best profit" is from the ledger (Henrik 13:02, re-verified by Arsh at 13:31). The fixtures are pass or fail runs under the original verifier, so do not say they "score 1.00".
- `[CHECK]` The 2,142 fuzzed quote decisions are from `submission/WRITEUP.md`. The judge agreement (20 of 26) is from `grader/README.md`.
- `[CHECK]` "One command" is `make verify`, which needs no model, no network and no key and takes about 25 seconds.
- `[CHECK]` "Other sales evals score one buyer at a time" is established only for the eval we started from. If challenged, say "the one we started from".
- `[CHECK]` Model names are said as product names (GPT 6.1 Terra, Gemini 4 Hydrogen) but shown as ids on the slides.
