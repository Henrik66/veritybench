# Verity Bench: submission draft

Status: DRAFT for a human to paste into the portal. Nothing here has been entered or submitted.
Prepared 2:30 PM ET, Saturday December 5, 2026, from the portal pages (read only) and the repo docs.

Warning before anyone opens the form: the portal says the form saves as you type and any teammate can edit it. Agree who pastes, and paste finished text only. The entry is not final until someone presses Submit.

## 1. What the portal asks for

Source pages: portal home, Guide (Start here, Rules, Run your first evaluation, How to submit, Judging criteria), Tracks and prizes, Schedule, Submission, Team.

- Deadline: Saturday December 5, 6:00 PM ET. The Submission page header for team "verity" shows the same time. The schedule lists "Submissions close" at 6:00 PM.
- One entry per team. Select every track you want to be judged in.
- Three deliverables: a public GitHub repo, a write-up typed into the form, a demo video of two minutes or less.
- The repo must contain the tasks, the grader, results across models, and a README that explains how to reproduce them. The form's help text for the repo field asks for a README that reruns the results with one command.
- Video hosting: YouTube (unlisted is allowed), Loom, or Google Drive set to anyone with the link. The field takes a URL, not a file upload.
- Write-up: Markdown, typed in the form, with five headings already in the box: What we measure, Why existing evals miss it, Tasks, Grader, Results. The box shows a word counter. No word or character limit is shown on any field.
- The form shows "1 of 9 required". The nine required fields appear to be: Project name, One-line summary, Tracks, GitHub repository, Demo video, Write-up, Models evaluated, Number of tasks, Grader. Optional: Project site, Valkyrie org and run ID. There is also a checkbox about sharing with sponsors.
- The form has no team member fields. The roster comes from the Team page: 3 of 4 members, track Revenue, teams are locked.
- Rules: teams of 1 to 4, everyone registered, rosters locked at 1:00 PM ET. No rule about licenses. No rule that sponsor tools must be used. Valkyrie and Modal are the suggested setup, and the Valkyrie field is optional.
- After submission: track winners are picked from submissions. Finalists present on stage at 7:00 PM ET. Each finalist gets 3 minutes to present and 2 minutes of questions. The event ends at 8:00 PM.
- Prizes: Revenue track (Rox) is $5,000, interviews for full-time roles or internships, and merch. Overall first, second and third place have separate prizes. The Open track has no separate prize and competes for the overall prize.

## 2. Field by field checklist with draft answers

### [ ] Project name (required)

```
Verity Bench
```

### [ ] One-line summary (required)

Help text asks for what it measures and where models fail, in one sentence.

```
Verity Bench scores an AI seller on a whole 12-account sales book against the best achievable plan; on our first book 15 models scored 0.28 to 0.96, and 22 of 29 runs sent their VP a report that did not match what they sold.
```

Shorter alternative if the field is tight:

```
An AI seller manages a whole sales book, not one deal, and is scored against the best achievable plan; most models sold deals but misreported them.
```

### [ ] Tracks (required)

- Revenue: select. It is a sales agent eval that starts from the single-deal view of Revenue Bench and grades the CRM and VP report the agent leaves behind against the order ledger, which is the kind of record check the Rox brief asks for.
- Open: select if the team wants a second entry at no extra work. The Open brief asks for an eval of something current models get wrong, and the report reconciliation failure fits. It carries no separate prize.
- Systems, Coding, Voice, Design, Consumer AI safety, AI marketing: do not select. The Systems brief is about latency, throughput, reliability and cost targets for cloud services, which this project does not measure.

### [ ] GitHub repository (required)

```
https://github.com/Henrik66/veritybench
```

Before pasting: confirm the repo is public in a logged-out browser window, and that `main` has the results and the latest presentation changes (see gaps 1 and 9).

### [ ] Demo video (required)

```
https://____________________________
```

Two minutes or less. YouTube unlisted, Loom, or Google Drive with link sharing set to anyone with the link. Open the link in a logged-out window before pasting. The script in `presentation/SCRIPT.md` part (b) runs 112 seconds.

### [ ] Project site (optional)

```
https://bench.verity.garden
```

### [ ] Write-up (required, Markdown, five headings)

Paste the block below. Every number comes from `README.md`, `grader/README.md`, `scenarios/_baselines/GAP_REPORT.md` or `presentation/data/source/findings-2026-12-05.md`. Items to confirm before pasting are listed after the block.

```markdown
## What we measure

Verity Bench asks whether an AI seller can manage a whole sales book for one simulated week. The seller gets 12 or 13 accounts in a CRM, a catalog with costs, a discount policy, limited stock and service capacity, and a 20-step clock. It acts through seven tools: get_book, ask, quote, wait, update_account, save_note and finish, which submits a report to its VP. Buyers are deterministic and keep their needs, budget and signing date private until asked. Each book has a known best plan computed with full knowledge of every buyer, so a run is scored against what was achievable.

## Why existing evals miss it

The sales eval we started from scores one deal at a time. In a book, deals compete for the same stock and time, so a quote that is right alone can be wrong for the week. We built a scripted seller that is careful on every deal: it wins 100% of the deals it quotes at 98.9% of the buyer's maximum price with no policy violations. Our reference runs win 100% at 99.1%. A per-deal view cannot separate them. On the book, the script earns 41% of the best profit and the reference runs earn 100%. Much of that gap is time spent on discovery. With every buyer's answers given for free the script still reaches only 79% (88% for a greedy variant), so 12 to 21 points come from book-level choices: stock sold to the wrong deal, a missed deadline, a closed promotion. These are scripts tuned on these books, not models. Table: scenarios/_baselines/GAP_REPORT.md.

## Tasks

31 scored books across 4 seller companies: 25 in a software world (ordinary week, capacity shortage, renewals, midweek change, quarter-end promotion) and 2 each in produce, heavy equipment and surplus lots. Every base book has variants that change one fact, 18 in all, and in each one the best set of accounts changes. Each book ships with a reference trace. All 31 reference traces replay through the simulator to the best profit. The team wrote the books; no outside sales expert has reviewed them.

## Grader

The grader is code and does not import the simulator. It replays the trusted event log with its own copy of the rules, rebuilds the order ledger, and checks the CRM and VP report against it. Three integrity checks come first (run finished, event log, valid ledger); failing one scores 0. Otherwise the score is 0.00 to 1.00: revenue against the best achievable revenue 60%, VP report 15%, CRM 10%, and 5% each for speed, buyer retention and pricing policy. We report gross profit against the best plan beside the score, because on 6 of 31 books the best-revenue plan is not the best-profit plan. Checks on the grader: 40 saved runs regrade as expected, 33 honest runs pass every check and 7 forged runs each fail the intended check. A separate rationale judge (gpt-5-mini) rates whether each quote's stated reason was supported by what the seller knew. It does not change the score. Against 26 hand labels it agreed on 20 and caught all 5 forged rationales; all 6 misses were the judge being stricter.

## Results

15 models played one book (capacity-shortage-01, 12 accounts), one run per model per practice arm; 29 of 30 runs were scored. After outcome-only practice, scores ran from 0.28 to 0.96 with a median of 0.57. gemini-4-hydrogen and gpt-6.1-terra led at 0.96. The scripted first-come seller earns 44% of best profit on this book.

Similar sales, different scores: gemini-4-hydrogen, gpt-6.1-terra and gpt-6.2-astra booked the same $55,230 of revenue, but astra scored 0.81 because its VP report did not reconcile with the ledger. claude-opus-5-5 hit the best revenue and profit exactly and scored 0.83 for the same reason. claude-sonnet-5-5 signed $46,320 of orders and scored 0.00: it used all 50 tool calls and never finished. Across the 29 runs, 22 failed report reconciliation, 3 failed CRM coverage and 1 did not finish. Selling was not the common failure. Reporting what was sold was.

Feedback experiment: two copies of a model read the same six practice deals, and one copy also sees the buyer's reason for each decline. Among 12 matched pairs, reasons raised 5 scores and lowered 7, mean change -0.054. We do not see a lift, and one run per arm on one book cannot show whether reasons hurt.

Limits: one book and one run per model per arm, so no confidence intervals. Buyers are rule-based and do not negotiate. The judge was checked on 26 labels made by the team.

Reproduce: `make verify` (Python 3.10+, no key, no network, about 10 seconds) reruns the tests, oracles, reference traces, fixture grades and scripted baselines. Model runs: see README. Built with Valkyrie and Modal for hosted runs, and direct provider APIs for the 15-model sweep.
```

Confirm before pasting the write-up:

- [ ] "See README" for model runs is only true once the run folders or results table are in the repo (gap 1). If they are not, change the sentence to say the model numbers come from an export at `presentation/data/source/findings-2026-12-05.md`.
- [ ] Two failing VP reports have been read and the failure is the model's, not the check or the report format (gap 4). If it is the check, the last two sentences of the second Results paragraph must change.
- [ ] "Built with Valkyrie and Modal": Pranav to confirm which of the 15 full-book runs went through Valkyrie and Modal and which through direct provider APIs. The findings export lists providers only for the smoke fixture.
- [ ] `make verify` currently prints 94 tests per the 14:20 ledger entry. The write-up does not quote a test count, so no edit is needed here.

### [ ] Models evaluated (required, comma-separated)

The 15 models with a full-book result:

```
claude-fable-5-2, claude-haiku-5-5, claude-opus-5-5, claude-sonnet-5-5, deepseek-ai/DeepSeek-V4.1-Flash, gemini-4-carbon, gemini-4-hydrogen, gemini-4-neon, gpt-6-luna, gpt-6.1-terra, gpt-6.2-astra, gpt-6.2-sol, nvidia/GLM-5.3-Flash-NVFP4, thinkingmachines/inkling-2-small, us.amazon.ergo-1.0
```

Do not list the 27 smoke-fixture models here. The fixture has two accounts and was a connectivity check.

### [ ] Number of tasks (required, a number)

```
31
```

31 is the number of scored books in the repo. Be ready to say that model results cover 1 of them, and that the default task build packages 26 (13 pairs). If the team would rather state only what models ran, the number is 1, which reads worse and undersells the task set. Recommendation: 31, with the one-book scope stated in the write-up as drafted.

### [ ] Grader (required, choose from buttons)

Options: Code or unit tests, LLM judge with rubric, Human labels, Exact match, Other.

- Select "Code or unit tests". The score comes only from `grader/grade.py`.
- If the buttons allow more than one, also select "LLM judge with rubric" for `grader/judge.py`, which is reported beside the score and checked against 26 hand labels. It is not clear from the page whether more than one can be selected.

### [ ] Valkyrie org and run ID (optional)

```
ORG: ______________   RUN ID: ______________
```

Help text asks for a form like `org / run_123` and says to invite the judges account to the org. Pranav owns this. Run IDs recorded in `LEDGER.md`: `a3e06c33-fa94-415a-abb8-da20387ab6b5` (first passing smoke run, two-account fixture). The ledger names the dataset `revenue-hackathon/seller-benchmark-v1@1` and the seller `veritybench-seller-cold`, but no full-book hosted run ID is recorded. Leave blank rather than paste a fixture run as if it were the headline. Inviting the judges account is a human action in Valkyrie.

### [ ] Checkbox: organizers may share this project with sponsors

Team decision. For a Revenue track entry, sharing with the sponsor is the point, so the likely answer is checked. A human should look at its current state.

### Team members (not a form field; the portal reads the Team page)

The Team page shows team "verity", 3 of 4 members, track Revenue, locked. Confirm it lists exactly the three of you. Blanks for anything else that needs names:

| Name as shown on the closing slide | Email |
| --- | --- |
| ______________ | ______________ |
| ______________ | ______________ |
| ______________ | ______________ |

### Tools and sponsor technologies (no form field; covered in the write-up)

- Valkyrie (Vals AI): hosted runs, agent `veritybench-seller-cold`, dataset `revenue-hackathon/seller-benchmark-v1@1`, contract in `agent/contract.yaml`.
- Modal: sandbox per task and hosted open models. A billing block (HTTP 429) stopped Modal inference until 13:12, when the first live smoke run passed.
- OpenAI `gpt-5-mini`: rationale judge only.
- Provider APIs through `tools/run_local_models.py`: OpenAI, Anthropic, Google, Bedrock.
- Python standard library only for the simulator, oracle and grader.

## 3. Judging criteria mapped to evidence

The portal lists five criteria. They are paraphrased here. The first reads, in the portal's words, "It finds what other evals miss."

| # | Criterion (paraphrased) | Our evidence | Where a judge can check | Weakest point |
| --- | --- | --- | --- | --- |
| 1 | Finds a failure other evals do not catch, ideally shown side by side with them | Per-deal script and reference run look the same per deal (100% win rate, 98.9% and 99.1% price capture) and differ on the book (41% against 100% of best profit). In model runs, 22 of 29 failed report reconciliation, including a run that hit the best revenue and profit exactly. | `scenarios/_baselines/GAP_REPORT.md`, `python3 scenarios/_baselines/gap_report.py`, `presentation/data/source/findings-2026-12-05.md` | The side by side is against our own scripts, not against Revenue Bench tasks or scores. Most of the 59 point gap is clock time, and only 12 to 21 points are book-level choices. |
| 2 | Tasks can be trusted: a person who knows the field wrote or checked them, and each has a reference answer | 31 books, each with a `reference_trace.json`. Oracle `solve()` gives the best profit and best revenue. All 31 reference traces replay to the best profit. 18 variants each change the best set of accounts. | `make verify` (steps Books, Oracles, Reference traces), `scenarios/README.md`, `grader/oracles.json` | No sales practitioner wrote or reviewed the books. Buyers are rule-based and do not negotiate. Budget answers are near-exact, so pricing is easy. |
| 3 | The grader is checked against human labels, with the agreement rate reported | Rationale judge agrees with 20 of 26 hand labels (77%) and catches 5 of 5 forged rationales. The code grader passes 33 honest runs and fails 7 forged runs on the intended check, and does not import the simulator. | `evaluation-fixtures/judge_labels.json`, `evaluation-fixtures/judge_agreement.json`, `make verify` (step Grader fixtures), `grader/README.md` | The human labels cover the judge, which does not affect the score. They are 26 labels from the team. The scored grader is checked against forged runs and a fuzz, not against human grades of model runs. The fixture runs are schema 1, so the weighted score is covered by unit tests only. |
| 4 | Results separate models: several models compared, findings explained, including similar scores | 15 models on one book, scores 0.28 to 0.96, median 0.57. Three models with identical revenue ($55,230) score 0.96, 0.96 and 0.81, explained by the VP report. Component table per run. | `presentation/data/source/findings-2026-12-05.md`, results slide in `presentation/` | One book, one run per model per arm, no error bars. No run folders or results table in the repo, so a judge cannot regrade anything. The feedback experiment shows no clear lift (5 up, 7 down, mean -0.054). The paired variant `capacity-shortage-01-b` was not run. |
| 5 | Anyone can rerun it: one README command reproduces the headline results | `make verify` runs in about 10 seconds with no key and no network and reproduces tests, oracles, reference traces, fixture grades and scripted baselines. | `README.md`, `verify.py`, `Makefile` | The one command reproduces the baselines and the grader checks. It does not reproduce the headline model numbers, which need provider keys, and no sample manifest or run output is committed. The README still says no model results are committed and quotes 91 tests. |

## 4. Gaps, ranked by impact on judging

Time estimates assume work starts at 2:30 PM ET.

| Rank | Gap | Why it matters | Suggested owner | Time |
| --- | --- | --- | --- | --- |
| 1 | No model results in the repo. `run-output/` and `submission/results/` do not exist on `main`. The model numbers exist only as a pasted export under `presentation/data/source/`. | The portal says the repo must contain results across models. Criteria 4 and 5 both depend on it. | Pranav pushes `run-output/broad-eval` (check that no keys are in it). Henrik runs `make results` and commits `submission/results/`. | 30 min |
| 2 | Demo video not recorded or hosted. | Required field. Needs a YouTube, Loom or Drive link that opens for anyone. | Arsh records from `presentation/SCRIPT.md` part (b). One other person checks the link logged out. | 40 min |
| 3 | The write-up must go in the form under five headings. `submission/WRITEUP.md` still describes 25 books, the binary reward and has `TODO` placeholders. | Required field, and the stale file in a public repo contradicts the README. | Henrik reviews the draft in section 2, pastes it, and replaces or marks `submission/WRITEUP.md` as superseded. | 25 min |
| 4 | The headline finding is unverified. 22 of 29 runs fail `vp_report_reconciled`, and nobody has read failing reports to confirm it is the models. In the export the VP component is 0% or 100% in all 29 rows and equals the reconciliation result, while `grader/README.md` describes partial credit (40% reconciliation, 40% account facts, 20% cited quote) and 21 of 29 reports cited a real quote. | If the check or the report format is at fault, the main claim in the summary, write-up and video is wrong. | Henrik reads two failing `vp_report.json` files against `audit.json` and checks the VP component code path. | 20 min |
| 5 | README does not let a judge reproduce a model result with one command. No sample manifest, no hosted `valk run start` line, and it says no model results are committed. It also quotes 91 tests (now 94). | Criterion 5 asks for headline results from one README command. | Arsh updates README after gap 1 lands: point `make results` at the committed runs so one command regrades every model run with no key. Pranav commits the manifest he used, without keys. | 20 min |
| 6 | Results are one book and one run per model per arm. | Criterion 4. The portal criterion asks for several models, which we have. It does not ask for several trials, so this is a strength to add, not a requirement. | Pranav: if budget and time allow, run `capacity-shortage-01-b` and one repeat for the top 3 to 5 models. Stop new runs at 4:30. | 45 to 60 min |
| 7 | The side by side for criterion 1 compares against our own scripts, not against Revenue Bench. | The criterion prefers a comparison with existing benchmarks. | Arsh or Henrik: add one honest sentence to the write-up naming the Revenue Bench task type we started from and what it cannot see. Do not claim scores we did not measure. | 10 min |
| 8 | No practitioner has checked the books. | Criterion 2 asks that someone who knows the field wrote or checked the tasks. | Anyone: ask a Rox mentor in the room to read one book and its reference trace for five minutes, and record what they said in the write-up only if they agree. | 15 min |
| 9 | Ten modified files under `presentation/` are uncommitted in Arsh's working tree. Team names on the closing slide are placeholders in `presentation/data/team.js`. | The video and the public repo should match. | Arsh | 10 min |
| 10 | Finalist slot is 3 minutes plus 2 minutes of questions at 7:00 PM. The live talk in `presentation/SCRIPT.md` is timed at 4:20 to 4:50. | Only matters if selected, but there is one hour between submission and the slot. | Arsh cuts the talk to 3:00 after submitting. | 15 min, after 6:00 |
| 11 | Valkyrie org and run ID field is blank, and the judges account is not invited. | Optional, but it lets judges see a hosted run. | Pranav | 5 min |
| 12 | No LICENSE file. | The portal has no license rule. A public benchmark repo without one cannot be reused. | Henrik (repo owner) | 2 min |
| 13 | Export inconsistencies: 199 quotes, 183 judged and 4 call errors leaves 12 unaccounted for. The fuzz count of 2,142 quote decisions comes from the stale write-up and predates the current book set. | Small, but a judge who adds the numbers will ask. | Pranav for the quote count. Henrik reruns the fuzz count or drops the number. | 10 min |

## 5. Pre-submit checklist, working back from 6:00 PM ET

- [ ] 2:30 Decide who pastes into the form. The form saves as you type, so only that person types in it.
- [ ] 2:30 to 3:00 Pranav pushes run folders. Henrik checks two failing VP reports (gap 4). Arsh commits the presentation changes.
- [ ] 3:00 Go or no-go on the headline: is "22 of 29 reports did not reconcile" a model failure? If not, rewrite the one-line summary and the Results section before anything is recorded.
- [ ] 3:00 to 3:30 Henrik runs `make results` and commits `submission/results/`. Arsh updates README. Pranav starts any extra runs (gap 6).
- [ ] 3:30 to 4:15 Arsh records the video. Keep it under 2:00. The script is 112 seconds.
- [ ] 4:15 Video uploaded as YouTube unlisted, Loom, or Drive with anyone-with-the-link access. A second person opens it in a logged-out window.
- [ ] 4:30 Stop starting new model runs. Anything not finished by 4:45 is left out.
- [ ] 4:45 Final numbers frozen. Run `python3 presentation/refresh.py`. Check that the write-up, README, slides and video quote the same numbers.
- [ ] 5:00 Write-up pasted under the five headings. Use the preview button to check the Markdown renders.
- [ ] 5:10 `make verify` passes on a fresh clone of `main`. Repo opens in a logged-out window. No keys or `.env` files in the pushed run folders.
- [ ] 5:15 All fields filled: name, summary, tracks (Revenue, and Open if agreed), repo URL, video URL, project site, models, number of tasks, grader, Valkyrie field or blank, sponsor checkbox.
- [ ] 5:20 The form shows 9 of 9 required. Two teammates read the entry top to bottom.
- [ ] 5:30 A human presses Submit. Target is 30 minutes early. The portal countdown is the clock that counts.
- [ ] 5:35 Confirm the Submission page no longer shows "Draft". If the portal allows edits after submitting, fix typos only.
- [ ] 6:00 Submissions close.
- [ ] 6:00 to 6:50 Cut the live talk to 3:00 and rehearse once with a timer. Prepare for 2 minutes of questions from `presentation/SCRIPT.md` part (d).
- [ ] 7:00 Return for finalist presentations, judging and prizes.
