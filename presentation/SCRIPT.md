# Verity Bench: presentation script

Four parts: (a) the live talk, (b) the two-minute demo video, (c) a 30-second pitch, (d) a question crib.

Every number here comes from the repo or from Pranav's findings export, saved as `data/source/findings-2026-12-05.md`. Model results are from one book (capacity-shortage-01, 12 accounts), 15 models, two practice arms, one run per model per arm, 29 of 30 runs scored. Say "on one book" whenever you quote a model number. `[CHECK]` marks something to confirm before going on stage. The list is at the end.

Spoken lengths assume about 150 words a minute. The talk is about 730 words: 4:50 at that pace, 4:20 if you keep the per-slide times in the table. To get to 4:00, skip slides 7 and 12.

## (a) Live talk, 4:20 to 4:50

`[next]` is one key press (right arrow, space or click). A press either reveals the next build on the same slide or moves to the next slide. The cues below are every press in order.

| Slide | Time | Running total |
| --- | --- | --- |
| 1. Title | 0:10 | 0:10 |
| 2. One deal is easy | 0:16 | 0:26 |
| 3. The book | 0:16 | 0:42 |
| 4. Replay | 0:36 | 1:18 |
| 5. The trap | 0:26 | 1:44 |
| 6. Variants | 0:16 | 2:00 |
| 7. Other worlds | 0:08 | 2:08 |
| 8. Grader | 0:24 | 2:32 |
| 9. Deal view, book view | 0:18 | 2:50 |
| 10. Model scores | 0:22 | 3:12 |
| 11. What went wrong | 0:26 | 3:38 |
| 12. Feedback design | 0:14 | 3:52 |
| 13. Feedback result | 0:16 | 4:08 |
| 14. Close | 0:12 | 4:20 |

### Slide 1. "Can an AI manage an entire sales book?" (0:10)

Can an AI manage an entire sales book? Not one deal. The whole book, for a whole week. That is what Verity Bench measures.

`[next]` to slide 2.

### Slide 2. "One deal is easy. A book is not." (0:16, one build)

The sales eval we started from scores one buyer at a time. A real seller has many. Here there are twelve.

`[next]` the stock appears.

They all draw on the same ten units of stock, and together they want twenty-six. A quote that is right on its own can be wrong for the week.

`[next]` to slide 3.

### Slide 3. "Twelve accounts. Ten kiosks. One week." (0:16)

This is what the seller gets on Monday. Twelve accounts in a CRM. Six kiosks in stock, four more on Thursday. Four service slots. Twenty steps on the clock. Each buyer's budget and deadline is private, and every question costs a step.

`[next]` to slide 4. The replay starts by itself.

### Slide 4. Replay (0:36, plays by itself, 9 steps)

Talk over it. Do not press anything until it ends. If you need to hold a step, `p` pauses.

This is a real reference run, replayed through our simulator. The seller starts by asking. It learns one buyer will sign on Friday at full price. It closes a small deal before its Tuesday deadline. Watch the profit on the right and the stock under it. Here it prices the biggest order in the book, and holds off. It closes three more deals. On Friday it signs the buyer it saved stock for. Then it reports to its VP. Forty-one thousand three hundred and eighty dollars. That is the best this book allows.

`[next]` to slide 5.

### Slide 5. "The biggest deal is the wrong one." (0:26, one build)

Here is why it held off. Platte Valley wants eight of the ten kiosks. It has already said yes. It is the biggest deal in the pool. Take it, and kiosk profit for the week is ten thousand four hundred and sixty dollars.

`[next]` the best plan appears.

Or hold the stock for two smaller buyers. Eleven thousand five hundred. The biggest deal is the wrong deal. You only see that if you look at the whole book.

`[next]` to slide 6.

### Slide 6. "Change one fact. The plan flips." (0:16, one build)

Could a model memorise that? Every book has a twin with one fact changed. Here the warehouse starts with six kiosks.

`[next]` the variant: ten kiosks on hand.

Now it starts with ten, and the best plan flips. We have eighteen of these twins. In every one, the best set of accounts changes.

`[next]` to slide 7.

### Slide 7. "Same rules, three more businesses." (0:08)

The same rules run three other businesses, from nine-dollar produce to million-dollar machines. Thirty-one books in all.

`[next]` to slide 8. The three words light up by themselves.

### Slide 8. "Checked first. Then scored." (0:24, one build)

The grader trusts nothing the seller says. It replays the event log with its own copy of the rules. Three checks come first. Fail one and the score is zero.

`[next]` the score weights appear.

Then a score from zero to one. Sixty percent revenue. Fifteen for the report to the VP. Ten for the CRM. Five each for speed, keeping buyers and pricing policy. We forged seven bad runs, and each fails the check it should.

`[next]` to slide 9.

### Slide 9. "Same win rate. Very different quarter." (0:18, one build)

Here is what a deal-by-deal eval would see. We wrote a script that is perfect on each deal: right product, best price, right day. It wins every deal it quotes. So does our reference run. Scored one deal at a time, they are the same seller.

`[next]` the book score appears.

Score the whole book. The script earns forty-one percent of the best profit. The reference run earns a hundred. That gap is what one-deal evals cannot see.

`[next]` to slide 10.

### Slide 10. "Scores spread from 0.28 to 0.96." (0:22)

Now real models. Fifteen models, one book, one run each. The bar is profit against the best plan. The number is the score. Two models reached zero point nine six. The median was zero point five seven. The lowest was zero point two eight. Same book, same rules, a spread of sixty-eight points. The grey line is the scripted seller.

`[next]` to slide 11.

### Slide 11. "22 of 29 reports did not reconcile." (0:26, two builds)

Where did the points go? This run sold well and reported it correctly. Zero point nine six.

`[next]` the second run appears.

This one found the best plan exactly. Every dollar. It scored zero point eight three, because its report to the VP did not match what it sold.

`[next]` the third run appears.

This one signed forty-six thousand dollars of orders and scored zero. It ran out of actions and never finished. Twenty-two of twenty-nine reports did not reconcile. Selling was not the common failure. Reporting was.

`[next]` to slide 12.

### Slide 12. "Same practice. One copy sees why." (0:14, one build)

Our experiment. Two copies of a model read the same practice deals. Both see this quote declined.

`[next]` the reason appears.

Only one copy sees why. Then both play the same scored book.

`[next]` to slide 13.

### Slide 13. "Buyer reasons: no clear lift yet." (0:16)

Twelve models ran both ways with matching settings. Reasons raised five scores and lowered seven. The mean change is minus zero point zero five. That is one run each on one book, so we are not claiming reasons hurt. We are saying we do not see a lift yet.

`[next]` to slide 14.

### Slide 14. "Rerun it with one command." (0:12)

Buyers are deterministic, so anyone gets the same numbers. This one command reruns the baselines with no model and no key. Everything is at bench dot verity dot garden. Thank you.

Appendix slides for questions: 15 every model (both arms, revenue, profit), 16 the harder book, 17 deal view against book view for every scripted seller, 18 every book's baselines, 19 forged runs. Press End to jump to the last one.

## (b) Demo video, 112 seconds (hard limit 120)

Record the deck in fullscreen at 1920x1080. The replay runs about 35 seconds by itself, so the video cuts into it: use `.` to step it by hand while recording so the picture matches the voice.

| Time | On screen | Voiceover |
| --- | --- | --- |
| 0:00 to 0:07 | Slide 1, title | Can an AI manage an entire sales book? Not one deal. Twelve buyers, limited stock, one week. |
| 0:07 to 0:17 | Slide 9, then press once for the book score | Score one deal at a time, and a script that ignores the rest of the book looks perfect: every deal won. Score the whole book, and it earns forty-one percent of the best profit. |
| 0:17 to 0:38 | Slide 4, replay. Step with `.` through: first question, first accepted quote, the Platte Valley question, the Friday quote, the VP report | This is a real reference run in our simulator. The seller asks before it quotes. It closes a small deal before a deadline. It prices the biggest order and holds off. On Friday it signs the buyer it saved stock for. Forty-one thousand dollars, the best this book allows. |
| 0:38 to 0:50 | Slide 5, then press once for the best plan | Here is why it waited. The biggest deal earns ten thousand four hundred and sixty. Two smaller buyers earn eleven thousand five hundred. The biggest deal is the wrong deal. |
| 0:50 to 0:59 | Slide 6, press once so the plan flips | Every book has a known best answer, found by a full search, and all thirty-one reference runs reach it. Change one fact and the answer changes. |
| 0:59 to 1:13 | Slide 8, press once for the weights | The grader trusts nothing the seller reports. It replays the log with its own rules, and seven forged runs each fail the right check. A rationale judge agrees with our human labels on twenty of twenty-six quotes. |
| 1:13 to 1:28 | Slide 10, model scores | Fifteen models on one book, one run each. Scores spread from zero point two eight to zero point nine six, with a median of zero point five seven. More trials come next. |
| 1:28 to 1:42 | Slide 11, press twice so all three runs show | One model found the best plan and scored zero point eight three, because its report was wrong. Another signed forty-six thousand dollars and scored zero. It never finished. Twenty-two of twenty-nine reports did not reconcile. |
| 1:42 to 1:52 | Terminal: `python3 scenarios/_baselines/run_baselines.py`, output scrolling. Then slide 14 | Buyers are deterministic. Anyone can rerun this with one command. bench dot verity dot garden. |

Where each judging criterion is touched:

| Criterion | Sentence |
| --- | --- |
| Finds what other evals miss | "Score one deal at a time, and a script that ignores the rest of the book looks perfect ... Score the whole book, and it earns forty-one percent of the best profit." (0:07) |
| Tasks can be trusted (reference answers) | "Every book has a known best answer, found by a full search, and all thirty-one reference runs reach it." (0:50) |
| Grader checked against human labels | "A rationale judge agrees with our human labels on twenty of twenty-six quotes." (0:59) |
| Results tell models apart over several trials | "Scores spread from zero point two eight to zero point nine six ... More trials come next." (1:13). This is honest about the gap: models are told apart, but on one run each. |
| Anyone can rerun with one command | "Anyone can rerun this with one command." (1:42) |

## (c) Thirty-second hallway pitch

Sales evals test an AI on one deal at a time. Real sellers manage a book. Verity Bench gives a model twelve accounts, limited stock and one week, and scores the whole book against the best plan a full search can find. A script that wins every deal it quotes earns 41% of that. On our first book, fifteen models scored from 0.28 to 0.96. Anyone can rerun it with one command. bench dot verity dot garden.

## (d) Question crib

**1. How do you know your reference answers are right?**
Each book's best profit comes from a search that knows every buyer's private data and obeys the clock, stock and policy. All 31 reference runs replay through the simulator and reach exactly that profit.

**2. Why should we trust the grader?**
It does not import the simulator: it replays the event log with its own copy of the quote rules. In a fuzz of 25 random sellers per book it matched the simulator on all 2,142 quote decisions, and seven forged runs each fail the check they were built to fail.

**3. Where do human labels come in?**
A separate judge model reads each quote's rationale without seeing the outcome. Against 26 hand labels it agreed on 20 and caught all 5 forged rationales. On the model runs it judged 183 quotes: 170 supported, 12 partly, 1 unsupported.

**4. How solid are the model results?**
They are one book and one run per model per arm, so there are no confidence intervals yet and the order of nearby models could change on a rerun. What we can say is that the same book spread 15 models from 0.28 to 0.96, and more trials plus the paired variant book are the next step.

**5. Does feedback help or hurt?**
We cannot say yet. Among 12 matched pairs, reasons raised 5 scores and lowered 7, mean change minus 0.054, from single runs on one book, which is inside what run-to-run noise could produce.

**6. The score is 60% revenue. Is revenue the right target?**
On 25 of the 31 books the highest-revenue plan is also the highest-profit plan. On 6 it is not, so we report gross profit against the best plan next to the score, and the bars on the results slide are profit.

**7. Why did a model that found the best plan score 0.83?**
Its orders matched the best revenue and profit exactly, but its VP report did not reconcile with the ledger, and the report is 15% of the score. 22 of 29 runs failed that check, so it is the main thing separating selling well from scoring well.

**8. Can a model memorise the books, and how do I rerun it?**
Every base book has variants that change one fact, 18 in all, and in all 18 the best set of accounts changes. `python3 scenarios/_baselines/run_baselines.py` reproduces every baseline with no model and no key, and model runs are regraded with `python3 submission/results.py`.

**9. Is the gap between 41% and 100% just time?**
Much of it is: discovery costs clock steps, and the per-deal script only gets to about 2 accounts per book. Given every buyer's answers for free, the same script reaches 79% of best profit and a greedy-by-value script 88%, so 12 to 21 points are purely book-level choices (stock sold to the wrong deal, a missed deadline, a closed promotion), and these are scripts tuned on these books, not models.

If asked about a harder book (appendix slide 16): three models replayed a hardened version with 30 calls and 17 steps. Scores on the two-slot version ran from 0.00 to 0.97 with a median of 0.45. One run each.

## Things to check before presenting

- `[CHECK]` Slide 9 compares scripts, not models, and the 41% includes the cost of discovery on the clock. Do not say "a seller that is perfect per deal loses 59% to book judgment". The book-only share is 12 to 21 points (Q9). Numbers are from `scenarios/_baselines/gap_report.json`.
- `[CHECK]` "Wins every deal it quotes" is 100% of quoted deals. The script quotes about 2 accounts per book, so it is not winning the same number of deals as the reference run. The headline says "Same deals won" in the sense of the same win rate.

- `[CHECK]` Model numbers come from a pasted findings export, not from run folders in this repo. `run-output/` is not on main, so nothing here could be regraded locally. If the runs land in the repo, run `python3 presentation/refresh.py` and compare.
- `[CHECK]` The findings say 199 quotes, 183 judged and 4 call errors. That leaves 12 quotes unaccounted for. The script says "judged 183" and does not say "of 199" aloud.
- `[CHECK]` Two of the 14 feedback pairs ran with different retry settings (Claude Sonnet 5.5 and GLM 5.3 Flash). The slide and script use the 12 matched pairs. The 0.00 run on slide 11 is one of the two unmatched ones.
- `[CHECK]` On slide 10 the order is by score but the bar is profit, so GPT 6.2 Astra has a longer bar than Gemini 4 Neon with a lower score (0.81 against 0.92). The sub line says which is which. Be ready to explain it: Astra's report did not reconcile.
- `[CHECK]` "All 31 reference runs reach the best profit" is from the ledger (Henrik 13:02, re-verified by Arsh at 13:31). The fixtures are schema-v1 pass or fail runs, so do not say they "score 1.00".
- `[CHECK]` The 2,142 fuzzed quote decisions are from `submission/WRITEUP.md`.
- `[CHECK]` `submission/WRITEUP.md` still describes the old pass or fail reward. This script follows `grader/README.md` and `grader/grade.py`.
- `[CHECK]` "One command" is the baseline command, which needs no model.
- `[CHECK]` "Other sales evals score one buyer at a time" is established only for the eval we started from. If challenged, say "the one we started from".
- `[CHECK]` Model names are said as product names (GPT 6.1 Terra, Gemini 4 Hydrogen) but shown as ids on the slides. Team names on slide 14 are still placeholders in `data/team.js`.
