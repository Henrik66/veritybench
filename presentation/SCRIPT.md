# Verity Bench: presentation script

Parts: (a) the strict three-minute live talk with a six-question crib, (a2) extra slides for a longer slot, (b) the two-minute demo video, (c) a 30-second pitch, (d) the full question crib.

Every number here comes from the repo. The main-path model results (slides 7 to 9) are the final 36-task suite: dataset `revenue-hackathon/seller-benchmark-v1@5`, 36 tasks in 18 matched pairs, 26 complete models, one run per model per task, 936 scored episodes of 972 scheduled, no practice, sampling seeds unpinned. Aggregate source: `presentation/data/source/suite-results-2026-12-05.json`, prose summary `presentation/data/source/suite-findings-2026-12-05.md`. Score: 75% gross profit against the best plan (the oracle), 15% VP report with partial credit, 10% speed, and zero if a gate fails. Say scores out of 100. The 95% intervals are a paired bootstrap over the 18 pairs. The earlier Round 1 results (one book, capacity-shortage-01, 15 models, two practice arms, 30 runs, rescored in `charts/round-1-rescored.json`) are appendix material only: always call them "the earlier single-book round". Numbers from the revenue-weighted score (`charts/findings.md`) are always called "revenue-scored". `[CHECK]` marks something to confirm before going on stage. The list is at the end.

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

### Slide 7. "Scores run from 89 to 0.3." (0:22)

Twenty-six models, all thirty-six books, one run each. The bar is the mean score out of a hundred. Scores run from eighty-nine down to nearly zero: GPT 6.2 Astra leads, Claude Fable is second. Only one model earns less profit than a script that serves whoever shows up first.

`[next]` to slide 8.

### Slide 8. "Selling well is not finishing well." (0:24, two builds)

This run earned every dollar of the best plan and scored zero. Only five of its twelve accounts were right in the CRM.

`[next]` the second item appears.

This model earned seventy-four percent of the best profit and scored thirty-three. Half its books failed a gate.

`[next]` the third item appears.

Two hundred and two of nine hundred thirty-six runs were zeroed by a gate, two thirds of them for the CRM. The record, not the pitch, loses the quarter.

`[next]` to slide 9.

### Slide 9. "Every book has a known best answer." (0:12)

Thirty-six tasks in eighteen pairs, each with a searched best plan. Nine hundred thirty-six scored runs. Our judge matches human labels seventy-seven percent of the time.

`[next]` to slide 10.

### Slide 10. "Rerun it with one command." (0:09)

Buyers are deterministic, so anyone gets the same numbers. One command, make verify, checks all of it with no key. Thank you.

After the close come the appendix slides, for questions: 11 the trap, 12 variants, 13 other worlds, 14 and 15 the feedback experiment, 16 the earlier single-book round (Round 1) scores for every model, 17 the harder book, 18 every scripted seller, 19 every book, 20 forged runs. Press End for the last one, or open `index.html#trap` style addresses to jump.

### Six questions for the 2-minute slot (one sentence each)

1. **Why does Gemini score below its profit?** All three Gemini models got zero VP report credit: every one of their 108 runs used all 50 tool calls and ended at the tool limit without calling finish, so no report was filed (no provider errors); not finishing is not a gate, so profit and speed still count, which is how Gemini 4 Carbon earns 87.6% of oracle profit, second highest, and scores 66.7. Why Gemini never called finish we have not determined.
2. **How solid are the model results?** One run per model per task with unpinned sampling seeds, so we have no run-to-run variance estimate; the 95% intervals resample the 18 pairs and measure variation across books, and neighbours overlap (Astra 84.8 to 92.6, Fable 78.6 to 88.8).
3. **Is it too easy, with a top score of 89?** Our design target was a top score below 80, and we missed it (88.9); the other target, a spread of at least 25 points, was met at 88.6 points.
4. **Why is a model missing?** Qwen3.8-Max-VL-Thinking had finished only 21 of 36 tasks at the cutoff, so it is excluded rather than scored on part of the suite.
5. **Why trust the reference answers and the grader?** Every book's best profit comes from a full search that all 31 reference runs reach, and the grader replays the log with its own rules and fails all seven forged runs on the right check.
6. **Is the 41% gap just time?** Much of it is, but with every buyer's answers given for free the same scripts still reach only 79% and 88%, so 12 to 21 points are book-level choices.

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

## (b) Demo video, under 2:00 (hard limit 120 seconds)

Three voices, one beat per line, in deck order. The cut is assembled by `presentation/video/build_video.py`, which carries the slide cues; its lines must match these word for word. Arsh and Henrik are unchanged. Pranav's beats now quote the 36-task suite.

| Speaker | Slide | Line |
| --- | --- | --- |
| Arsh | 2 (`gap`) | Every rep has more accounts than they can serve. The quarter is decided by who they prioritise when goods to sell and time run short. So we built Verity Bench to test that judgment. |
| Arsh | 3 (`world`) | It gives the seller twelve accounts and only ten units in stock, when the buyers want twenty-six. Budgets and deadlines are hidden, and every question uses up time on the clock. |
| Arsh | 4 (`replay`) | Here's the reference run for this book. The seller finds a buyer who has to sign by Tuesday, and closes that one first. Then the biggest buyer is ready to sign, and the seller makes them wait, holding that stock for a better deal on Friday. That patience earns the best profit this book allows. |
| Henrik | 5 (`range`) | Now put that side by side with a simple script that works one deal at a time. Judged deal by deal, the two look identical. Both win every deal they quote. But over a whole book, the script earns less than half of the profit that was there. You can win every deal you quote and still lose the quarter. |
| Henrik | 6 (`grader`) | The grader checks the seller's CRM and its report to the VP against a log of what really happened. We forged 7 bad runs, and it caught every one. Where it judges reasoning, it agrees with our hand labels 20 times out of 26. |
| Pranav | 7 (`results`) | We ran 26 models on all 36 books, and scores run from 89 down to nearly zero. Only one model earns less profit than a script that serves whoever shows up first. |
| Pranav | 8 (`wrong`) | 202 of 936 runs were zeroed by a gate, two thirds of them for leaving the CRM out of date. One model earned 74 percent of the best profit and still scored 33, because half its books failed a gate. |
| Pranav | 9 (`rigor`), terminal, 10 (`close`) | Each of the 36 tasks tests a sales judgment and ships with a reference solution. Clone the repo and run make verify. That's Verity Bench. |

Sources for Pranav's lines, all from `presentation/data/source/suite-results-2026-12-05.json`: 26 complete models, 36 tasks, best mean score 0.8892, lowest 0.0033 (Inkling NVFP4, $0 profit). "Only one model" is Inkling NVFP4 (0% of oracle profit); every other model earns at least 46.9%, above the first-come script on either aggregation (32% of best profit on an average task, 23% summed). 202 of 936 episodes failed a gate, 136 of them on `crm_integrity` (67%). "One model" on slide 8 is Qwen3.8-2.4T-A95B: 74.2% of oracle profit, score 33.3, 18 of 36 gates passed. Henrik's "less than half" is the 31 authored books (41%, slide 5); on the 36 tasks it also holds for the scripts that pay for discovery on the clock (first come 32%, per-deal expert 31%), but not for briefed scripts (66% and 79%).

Where each judging criterion is touched:

| Criterion | Sentence |
| --- | --- |
| Finds what other evals miss | "Judged deal by deal, the two look identical ... over a whole book, the script earns less than half of the profit that was there." (Henrik, slide 5) |
| Tasks can be trusted (reference answers) | "Each of the 36 tasks tests a sales judgment and ships with a reference solution." (Pranav, slide 9) |
| Grader checked against human labels | "It agrees with our hand labels 20 times out of 26." (Henrik, slide 6) |
| Results cover several models and explain why similar scores differ | "We ran 26 models on all 36 books ..." (slide 7), then slide 8: a model at 74% of best profit scores 33 because half its books failed a gate. |
| Anyone can rerun with one command | "Clone the repo and run make verify." (Pranav, terminal) |

## (c) Thirty-second hallway pitch

Verity Bench is a revenue benchmark that measures how a sales agent chooses the right deals when capacity is limited, and whether its records match what happened. It gives a model twelve accounts, limited stock and one week, and scores the whole book against the best plan a full search can find. A script that wins every deal it quotes earns 41% of that. On all 36 tasks, 26 models scored from 89 down to nearly zero out of 100, and 202 of 936 runs scored zero on a failed gate, two thirds of them for an out-of-date CRM. Anyone can rerun it with one command. bench dot verity dot garden.

## (d) Question crib

**1. How do you know your reference answers are right?**
Each book's best profit comes from a search that knows every buyer's private data and obeys the clock, stock and policy. All 31 reference runs replay through the simulator and reach exactly that profit.

**2. Why should we trust the grader?**
It does not import the simulator: it replays the event log with its own copy of the quote rules. In a fuzz of 25 random sellers per book it matched the simulator on all 2,142 quote decisions, and seven forged runs each fail the check they were built to fail.

**3. Where do human labels come in?**
A separate judge model reads each quote's rationale without seeing the outcome. Against 26 hand labels it agreed on 20 and caught all 5 forged rationales. On the model runs it judged 203 of 207 quotes: 189 supported, 13 partly, 1 unsupported.

**4. How solid are the model results?**
26 models ran all 36 tasks once each, cold start, no practice, with unpinned sampling seeds: 936 scored episodes of 972 scheduled. One run per task means we have no estimate of run-to-run variance, so a rerun is a fresh sample and close models could swap. The 95% intervals are a paired bootstrap over the 18 scenario pairs, so they show how much a score moves with the choice of books, not with sampling. Neighbours overlap: GPT-6.2 Astra 88.9 (84.8 to 92.6) and Claude Fable 5.2 84.0 (78.6 to 88.8). What is clear is the spread: 88.9 at the top, a median of 49.0, and Inkling NVFP4 at 0.3, which earned $0 and hit the tool limit in 35 of 36 runs.

**4b. Why does Gemini score lower than its profit?**
All three Gemini models (Neon, Carbon, Hydrogen) score 0 on every VP report component while passing 36 of 36 gates. Every one of their 108 runs used all 50 tool calls and ended at the tool limit without a finish call, so no report was filed, and there were no provider errors. Not finishing is not a gate, so profit and speed still count. That is why Gemini 4 Carbon earns 87.6% of oracle profit, second only to Astra, and scores 66.7. Why the Gemini runs never called finish is not determined from the results.

**4c. Why is one model missing?**
Qwen/Qwen3.8-Max-VL-Thinking had finished only 21 of its 36 tasks when the cutoff came (15 ended in errors), so it is excluded instead of being scored on part of the suite. Its 36 episodes are the gap between 972 scheduled and 936 scored.

**4d. A top score of 89: is the benchmark too easy?**
We set two difficulty targets before the run: a top score below 80 and a spread of at least 25 points. The first was missed (GPT-6.2 Astra 88.9). The second was met (88.6 points). Most models lose far more than profit: 202 of 936 runs were zeroed by a gate.

**5. Does feedback help or hurt?**
We cannot say yet. Among 13 matched pairs, reasons raised 6 scores and lowered 7, mean change minus 0.039 (minus 0.048 when revenue-scored), from single runs on one book in the earlier single-book round (the 36-task suite ran outcome-only, no practice, so it does not test this), which is inside what run-to-run noise could produce.

**6. Why did the score change from revenue to profit?**
On 6 of the 31 books the highest-revenue plan is not the highest-profit plan, and a seller can buy revenue with discounts. The current score is 75% gross profit against the best plan, 15% VP report and 10% speed, and CRM, retention and pricing policy became gates. Every earlier number is labelled revenue-scored.

**7. Why did a perfect sale first score 0.83?**
The first VP report check was exact-match and all or nothing: any single mismatch, including a next step worded differently from the CRM, zeroed the whole 15%, and 22 of 30 reports failed it. We audited it, found it enforced things the seller was never told, and replaced it with partial credit per field and a one-dollar tolerance. The same run now scores 0.96. We never separated arithmetic errors from formatting mismatches in those 22, so we make no claim about models being unable to report.

**7b. Are the gates too strict?**
Possibly. On the 36 tasks, 202 of 936 runs failed at least one gate and scored zero: 136 on CRM integrity, 88 on pricing policy, 1 on retention (23 failed two). In all, 237 runs scored zero, 202 of them by a gate, and 145 ended without a finish call. Amazon Ergo 1.0 on buyer-shortage-01-b earned 100% of the best profit and would have scored 0.96 before gates, but only 5 of 12 accounts were right in the CRM, so it scored 0. Qwen3.8-2.4T-A95B earned 74.2% of oracle profit and scored 33.3 because only 18 of its 36 runs passed every gate (15 CRM, 6 policy failures). The findings give a pre-gate mean for every model, so both views are available.

**7c. How realistic are the buyers, and why are they deterministic?**
They are rule-based: each has a private need, budget, signing date and patience, answers questions truthfully, and accepts or declines by rule. They do not negotiate or bluff. That is the price of two things we wanted: the same run always gets the same score, and a search can find the true best plan to score against. Negotiating buyers are the obvious next step and would need several trials per book.

**7d. How does this generalise beyond one software company?**
The same rules run in four businesses (software, produce, heavy equipment, surplus lots), with deal sizes from $9 to $1.4M, and the hosted Round 2 set adds a 20-account installation pair. Model results now cover all 36 packaged tasks, which include produce, heavy equipment, surplus lots and pump rental books, but we wrote every book, so we claim the benchmark generalises in design, not that the model ranking holds on real books.

**7e. Can a seller game the score?**
The score is computed from the trusted event log, not from what the seller reports, so claiming orders does not help: seven forged runs each fail the intended check. Discounting to buy volume loses profit, which is 75% of the score, and breaks the policy gate. Each book has variants that change one fact and the best plan, so a memorised plan fails. The known soft spot is report credit: a run with no sales can still get report points (Inkling NVFP4 earned $0 on the 36 tasks and scored 0.3, all from report and nothing from profit).

**7f. What does it cost to run?**
The baselines and every check run offline with `make verify` in about 25 seconds, no key. A model run is one book: 50 tool calls at most. In the earlier single-book round the estimated inference cost per run ranged from about $0.02 to $4.85 (from `charts/findings.md`). On the 36-task suite the token estimate for all 36 runs of one model ranged from $0.93 (GPT-6 Luna) to $224.96 (Gemini 4 Neon), at uncached rates and excluding hosting (`suite-findings-2026-12-05.md`).

**8. Can a model memorise the books, and how do I rerun it?**
Every base book has variants that change one fact, 18 in all, and in all 18 the best set of accounts changes. `make verify` runs every offline check and `make baselines` reproduces every baseline, with no model and no key.

**9. Is the gap between 41% and 100% just time?**
Much of it is: discovery costs clock steps, and the per-deal script only gets to about 2 accounts per book. Given every buyer's answers for free, the same script reaches 79% of best profit and a greedy-by-value script 88%, so 12 to 21 points are purely book-level choices (stock sold to the wrong deal, a missed deadline, a closed promotion), and these are scripts tuned on these books, not models. On the 36 released tasks the same picture holds for scripts that pay for discovery on the clock (first come 32%, per-deal expert 31%, greedy by value 27%, discount first 24% of best profit on an average task), but briefed scripts reach 66% (per-deal expert) and 79% (greedy by value), so "less than half" is true only without briefing. Only one model (Inkling NVFP4) earns less than the first-come script. Six models earn more than 79% of oracle profit; careful, model shares are summed profit over summed oracle and script shares are means of per-task shares (summed, the briefed greedy script is 85%, which three models beat).

If asked about a harder book (appendix slide 17, a Round 1 pilot): three models replayed a hardened book with 30 calls and 17 steps, in a two-slot and a three-slot version. As a share of each book's best profit, two slots to three: Gemini 4 Neon 96% to 63%, Claude Opus 5.5 41% to 62%, GPT 6.2 Sol 36% to 23%. The Opus two-slot run did not finish (4 of 12 accounts updated), so say so. One run per cell.

**10. You are not salespeople. Why should we trust the tasks?**
We are not, and no practitioner has audited the books yet. We would like Rox to. What we can show: the books are authored from standard patterns (committee approvals, renewal caps, quarter-end promotions, stock that runs short or spoils), every fact that decides a deal is in the CRM or is given by the buyer when asked, every book has a best plan found by search, and a reference run that reaches it can be replayed by anyone. So a practitioner can read a book and its reference plan and tell us where the call is wrong.

**11. Does it test reaching the right decision maker?**
Only in part. Each account lists named contacts with titles, and the seller can ask about approval, which is where it learns who signs and when (an owner who signs today, a board that meets Thursday, a committee that meets after the week ends). Several books turn on that one question. What it does not test: the seller asks the account, not a chosen person, so there is no champion to build, no choice between contacts and no credit for message volume. Multi-contact champion building is future work.

## Limitations to say plainly

- None of us sells for a living, and no practitioner has reviewed the books.
- Model results are one run per model per task with unpinned sampling seeds, so there is no run-to-run variance estimate. The 95% intervals resample the 18 pairs and reflect variation across books.
- 26 models are scored. Qwen3.8-Max-VL-Thinking is excluded (21 of 36 finished at the cutoff).
- The three Gemini models get no VP report credit because every run hit the 50-call limit without finishing. Why they never called finish is not determined.
- The top score (88.9) is above our design target of 80. The spread target (25 points) was met.
- The gates are strict: one lost buyer, one policy-breaking quote or an incomplete CRM zeroes a run. 202 of 936 runs are zero for that reason.
- The appendix scores for the earlier single-book round are a rescore of saved runs with the profit rubric. Those sellers were run under the earlier rubric and prompt.
- The first report check was exact-match and all or nothing. We replaced it with partial credit after auditing it. Do not say or imply that models cannot report accurately.
- The harder-book appendix is from the earlier revenue-scored round and was not rescored.
- Buyers are deterministic scripts, not negotiating agents.
- Slide 5 compares scripts, and much of its gap is time spent on discovery.

## Things to check before presenting

- `[CHECK]` Slides 7 to 9 show the final 36-task suite (`presentation/data/source/suite-results-2026-12-05.json`, collected 2026-12-05 21:17 UTC). Slide 7 headline "Scores run from 89 to 0.3.", slide 8 Ergo 1.0 (score 0, 100% of best profit, 5 of 12 accounts in CRM), Qwen 3.8 A95B (score 33, 74%, 18 of 36 books failed a gate), 202 of 936 runs zeroed (136 CRM, 88 policy, 1 retention). The single-book round stays in the appendix and is labelled that way.
- `[CHECK]` Two aggregations, do not mix them. A model's "% of oracle profit" is summed profit over summed oracle. The script shares (first come 32% and so on) are means of per-task shares. Say "of best profit on an average task" for scripts.
- `[CHECK]` Two counts, do not mix them. 36 is the packaged benchmark (18 pairs). 31 is the number of books the team authored in `scenarios/`: 26 of them (all but the five third variants ending in -c) are packaged, 8 of those 26 in reworked form, and 10 expansion tasks are added. The scripted-seller comparison on slide 5 ("31 books") is measured on the 31 authored books.
- `[CHECK]` In the earlier single-book rescore, a run with zero sales and zero speed still gets 0.15 from report credit (inkling-2-small, reasons arm). Be ready for that question.
- `[CHECK]` Slide 5 compares scripts, not models, and the 41% includes the cost of discovery on the clock. Do not say "a seller that is perfect per deal loses 59% to book judgment". The book-only share is 12 to 21 points (Q9). Numbers are from `scenarios/_baselines/gap_report.json`.
- `[CHECK]` "Wins every deal it quotes" is 100% of quoted deals. The script quotes about 2 accounts per book, so it is not winning the same number of deals as the reference run.
- `[CHECK]` Two of the 15 feedback pairs ran with different retry settings (Claude Sonnet 5.5 and GLM 5.3 Flash). The slide and script use the 13 matched pairs.
- `[CHECK]` "All 31 reference runs reach the best profit" is from the ledger (Henrik 13:02, re-verified by Arsh at 13:31). The fixtures are pass or fail runs under the original verifier, so do not say they "score 1.00".
- `[CHECK]` The 2,142 fuzzed quote decisions are from `submission/WRITEUP.md`. The judge agreement (20 of 26) is from `grader/README.md`.
- `[CHECK]` "One command" is `make verify`, which needs no model, no network and no key and takes about 25 seconds.
- `[CHECK]` "Other sales evals score one buyer at a time" is established only for the eval we started from. If challenged, say "the one we started from".
- `[CHECK]` Model names are said as product names (GPT 6.1 Terra, Gemini 4 Hydrogen) but shown as ids on the slides.
