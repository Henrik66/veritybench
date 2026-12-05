# Verity Bench: presentation script

Four parts: (a) the live talk, (b) the two-minute demo video, (c) a 30-second pitch, (d) a question crib.

Every number here comes from the repo. Slots in square brackets, like `[RESULT: ...]`, are numbers that do not exist yet: fill them from slide 11 or `submission/results/results.md` after the model runs, and never say a guess. `[CHECK]` marks something to confirm before going on stage. The full list is at the end.

Spoken lengths assume about 150 words a minute.

## (a) Live talk, about 4 minutes

`[next]` is one key press (right arrow, space or click). A press either reveals the next build on the same slide or moves to the next slide. The cues below are every press in order.

| Slide | Time | Running total |
| --- | --- | --- |
| 1. Title | 0:12 | 0:12 |
| 2. One deal is easy | 0:18 | 0:30 |
| 3. The book | 0:18 | 0:48 |
| 4. Replay | 0:38 | 1:26 |
| 5. The trap | 0:28 | 1:54 |
| 6. Variants | 0:20 | 2:14 |
| 7. Other worlds | 0:12 | 2:26 |
| 8. Grader | 0:28 | 2:54 |
| 9. Scripted seller | 0:18 | 3:12 |
| 10. Feedback | 0:20 | 3:32 |
| 11. Results | 0:14 | 3:46 |
| 12. Close | 0:14 | 4:00 |

### Slide 1. "Can an AI manage an entire sales book?" (0:12)

Can an AI manage an entire sales book? Not one deal. The whole book, for a whole week. That is what Verity Bench measures.

`[next]` to slide 2.

### Slide 2. "One deal is easy. A book is not." (0:18, one build)

The sales eval we started from scores one buyer at a time. A real seller has many buyers. Here there are twelve.

`[next]` the stock appears.

And they all draw on the same ten units of stock. Together they want twenty-six. So a quote that is right on its own can be wrong for the week.

`[next]` to slide 3.

### Slide 3. "Twelve accounts. Ten kiosks. One week." (0:18)

This is what the seller gets on Monday. Twelve accounts in a CRM. Six kiosk units in stock, four more on Thursday. Four service slots. And a clock of twenty steps. Each buyer's budget and deadline is private. The seller only learns it by asking, and every question costs a step.

`[next]` to slide 4. The replay starts by itself.

### Slide 4. Replay (0:38, plays by itself, 9 steps)

Talk over it. Do not press anything until it ends. If you need to hold a step, `p` pauses.

This is a real run, replayed through our simulator. The seller starts by asking. It learns one buyer will sign on Friday at full price. It closes a small deal before its Tuesday deadline. Watch the profit on the right, and the stock bars under it. Here it prices the biggest order in the book, and then it holds off. It closes three more deals as the week goes on. On Friday it signs the buyer it saved stock for. Then it reports to its VP. Forty-one thousand three hundred and eighty dollars. That is the best profit this book allows.

`[next]` to slide 5.

### Slide 5. "The biggest deal is the wrong one." (0:28, one build)

Here is why it held off. Platte Valley wants eight of the ten kiosks. It has already said yes. It is the biggest deal in the pool. Take it, and the week's kiosk profit is ten thousand four hundred and sixty dollars.

`[next]` the best plan appears.

Or hold the stock for two smaller buyers. One has to sign by Tuesday. The other signs on Friday. Eleven thousand five hundred. The biggest deal is the wrong deal. You can only see that if you look at the whole book.

`[next]` to slide 6.

### Slide 6. "Change one fact. The plan flips." (0:20, one build)

Could a model just memorise that? Every book has a twin with one fact changed. Here the warehouse starts with six kiosks.

`[next]` the variant: ten kiosks on hand.

Now it starts with ten. The best plan signs Platte Valley and drops Smoky Hill. We have eighteen of these twins. In every one, the best set of accounts changes.

`[next]` to slide 7.

### Slide 7. "Same rules, three more businesses." (0:12)

The same rules run three other businesses with no code change. Fresh produce at nine dollars a case. Machine tools at over a million dollars. Thirty-one books in all.

`[next]` to slide 8. The three words light up by themselves.

### Slide 8. "Checked first. Then scored." (0:28, one build)

The grader trusts nothing the seller says. It replays the event log with its own copy of the rules. Three checks come first: the run finished, the log is intact, every order is valid. Fail one and the score is zero.

`[next]` the score weights appear.

Then the score, from zero to one. Sixty percent revenue. Fifteen for the report to the VP. Ten for the CRM. Five each for speed, keeping buyers, and pricing policy. We forged seven bad runs. Each fails the check it should.

`[next]` to slide 9.

### Slide 9. "A scripted seller earns 38%." (0:18, one build)

How hard is it? A scripted seller works the accounts in order and quotes list price. On this book it earns thirty-eight percent of the best profit. Discounting first earns less.

`[next]` the best plan bar appears.

Across all thirty-one books, scripted sellers earn between eight and forty-nine percent. There is real room above them.

`[next]` to slide 10.

### Slide 10. "Same practice. One copy sees why." (0:20, one build)

Our experiment. Two copies of the same model read the same practice deals. Both see this quote get declined.

`[next]` the reason appears.

Only one copy sees why: the plan was missing the audit log. Then both play the same scored books. The only difference is that one line of feedback.

`[next]` to slide 11.

### Slide 11. Results (0:14)

If the slide still says "awaiting runs", say this:

Model runs are still going, so I will not quote a number we do not have. The scripted seller and the best plan on this slide are real.

If results are in, say this instead:

`[RESULT: model name]` earned `[RESULT: percent of best profit, outcome only]` of the best profit. With buyer reasons it earned `[RESULT: percent of best profit, with reasons]`. That is over `[RESULT: number of runs]` runs on `[RESULT: number of books]` books.

`[next]` to slide 12.

### Slide 12. "Rerun it with one command." (0:14)

Buyers are deterministic, so anyone gets the same numbers. This one command reruns the baselines with no model and no key. Everything is at bench dot verity dot garden. Thank you.

Appendix slides 13 (every book) and 14 (forged runs) are for questions. Press End to jump to the last one.

## (b) Demo video, 110 seconds (hard limit 120)

Record the deck in fullscreen at 1920x1080. The replay runs about 35 seconds by itself, so the video cuts into it rather than showing all nine steps: use `.` to step it by hand while recording so the picture matches the voice.

| Time | On screen | Voiceover |
| --- | --- | --- |
| 0:00 to 0:08 | Slide 1, title | Can an AI manage an entire sales book? Not one deal. Twelve buyers, limited stock, one week. |
| 0:08 to 0:20 | Slide 2, then press once for the stock bar | Other sales evals score one buyer at a time. That misses the hard part: twelve buyers want twenty-six units and there are ten. Verity Bench scores the whole book. |
| 0:20 to 0:46 | Slide 4, replay. Step with `.` through: first question, first accepted quote, the Platte Valley question, the Friday quote, the VP report | This is a real run, replayed through our simulator. The seller asks before it quotes. It closes a small deal before a deadline. It prices the biggest order and holds off. On Friday it signs the buyer it saved stock for. Forty-one thousand three hundred and eighty dollars, the best this book allows. |
| 0:46 to 1:00 | Slide 5, then press once for the best plan | Here is why it waited. The biggest deal takes eight of ten units and earns ten thousand four hundred and sixty. Two smaller buyers earn eleven thousand five hundred. The biggest deal is the wrong deal. |
| 1:00 to 1:10 | Slide 6, press once so the plan flips | Every book has a known best answer, found by a full search. Change one fact and the answer changes, so it cannot be memorised. All thirty-one reference runs reach the best profit. |
| 1:10 to 1:26 | Slide 8, press once for the weights. Cut to slide 14 for the last sentence | The grader trusts nothing the seller reports. It replays the log with its own rules, then scores revenue, the VP report, the CRM, speed, retention and policy. Seven forged runs each fail the right check. Its rationale judge agrees with our human labels on twenty of twenty-six quotes and caught all five forged rationales. |
| 1:26 to 1:40 | Slide 11, results | A scripted seller earns about a third of the best profit. `[RESULT: model name]` earned `[RESULT: percent of best profit]` over `[RESULT: number of trials]` trials per book, and buyer reasons changed that by `[RESULT: points, with interval]`. |
| 1:40 to 1:50 | Terminal: `python3 scenarios/_baselines/run_baselines.py`, output scrolling. Then slide 12 | Buyers are deterministic. Anyone can rerun this with one command. bench dot verity dot garden. |

Where each judging criterion is touched:

| Criterion | Sentence |
| --- | --- |
| Finds what other evals miss | "Other sales evals score one buyer at a time. That misses the hard part." (0:08) |
| Tasks can be trusted (reference answers) | "Every book has a known best answer, found by a full search." and "All thirty-one reference runs reach the best profit." (1:00) |
| Grader checked against human labels | "Its rationale judge agrees with our human labels on twenty of twenty-six quotes and caught all five forged rationales." (1:10) |
| Results tell models apart over several trials | "`[RESULT: model name]` earned ... over `[RESULT: number of trials]` trials per book" (1:26) |
| Anyone can rerun with one command | "Anyone can rerun this with one command." (1:40) |

If there are no model results at recording time, replace the 1:26 line with: "A scripted seller earns about a third of the best profit, and doing nothing earns zero, so the score separates sellers. Model runs are in progress." Do not say a model number.

## (c) Thirty-second hallway pitch

Sales evals test an AI on one deal at a time. Real sellers manage a book. Verity Bench gives a model twelve accounts, limited stock and one week, and scores the whole book against the best plan a full search can find. In one book the biggest deal is the wrong one to take. A scripted seller gets about a third of the best profit. Anyone can rerun it with one command. bench dot verity dot garden.

## (d) Question crib

**1. How do you know your reference answers are right?**
Each book's best profit comes from a search that knows every buyer's private data and obeys the clock, stock and policy. All 31 reference runs replay through the simulator and reach exactly that profit.

**2. Why should we trust the grader?**
It does not import the simulator: it replays the event log with its own copy of the quote rules. In a fuzz of 25 random sellers per book it matched the simulator on all 2,142 quote decisions, and seven forged runs each fail the check they were built to fail.

**3. Where do human labels come in?**
A separate judge model reads each quote's rationale without seeing the outcome. Against 26 hand labels it agreed on 20 and caught all 5 forged rationales, and every miss was the judge being stricter than us. It does not change the score.

**4. The score is 60% revenue. Is revenue the right target?**
On 25 of the 31 books the highest-revenue plan is also the highest-profit plan. On 6 it is not, so we report gross profit against the best plan next to the score, and the slides and baselines use profit.

**5. Can a model just memorise the books?**
Every base book has variants that change one fact, 18 in all, and in all 18 the best set of accounts changes. Three further worlds with different products and prices run on the same rules.

**6. Your buyers are scripted. Is that realistic?**
They are deterministic and rule-based, not negotiating agents, and we list that as a limitation. It is what makes the best answer computable and every run repeatable.

**7. Can the results tell models apart?**
Doing nothing earns 0%, scripted sellers earn 8% to 49% of the best profit, and the best plan is 100%, so there is room to separate sellers. For models: `[RESULT: per-model percent of best profit, trials per book, and the interval on the feedback difference]`.

**8. How do I rerun it?**
`python3 scenarios/_baselines/run_baselines.py` reproduces every baseline with no model and no key, and `python3 -m unittest discover -s tests` runs the tests. Hosted model runs are downloaded and regraded with `python3 submission/results.py`.

## Things to check before presenting

- `[CHECK]` Model results: every `[RESULT: ...]` slot. Slide 11 fills itself after `python3 presentation/refresh.py`.
- `[CHECK]` "All 31 reference runs reach the best profit" is from the ledger (Henrik 13:02, re-verified by Arsh at 13:31 after the scoring change). The fixtures are schema-v1 runs with a pass or fail reward, so do not say the reference runs "score 1.00" on the new 0 to 1 scale unless someone has regraded them that way.
- `[CHECK]` The 2,142 fuzzed quote decisions are from `submission/WRITEUP.md`. The count moves if books or the fuzz seed change.
- `[CHECK]` `submission/WRITEUP.md` still describes the reward as 1 only when five gates pass. `grader/README.md` and `grader/grade.py` describe the current 0 to 1 score, and this script follows those.
- `[CHECK]` "One command": the script uses the baseline command, which needs no model. If the judges mean rerunning the model runs, the command is the `valk run start` line in the speaker note for slide 12.
- `[CHECK]` "Other sales evals score one buyer at a time" is true of the eval we started from (Revenue Bench, per the write-up). If challenged, say "the one we started from".
- `[CHECK]` Team names on slide 12 are still placeholders in `data/team.js`.
