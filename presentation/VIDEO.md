# Verity Bench: demo video script and production plan

Target length 1:50. Hard cap 2:00 (portal rule). Host as YouTube unlisted, Loom, or Google Drive with link sharing on. Due 6:00 PM ET today, upload target 5:30 PM.

Every number below was checked against the repo and the running deck on December 5 at 3:15 PM. The deck has 20 slides. The first 10 are the main path and the video follows them in order. Where a file disagreed with another file or with what the team has been saying, this plan follows the deck and its data. The disagreements are listed in section 8. Read that section before recording.

The 36-task suite results have landed and shots 7 and 8 now use them (source: `presentation/data/source/suite-results-2026-12-05.json`): 26 complete models, all 36 tasks, one run each, 936 scored runs. Slide 7 reads "Scores run from 89 to 0.3." and slide 8 shows Ergo 1.0, Qwen 3.8 A95B and the gate count. The earlier single-book round (15 models, one book) is appendix only. The voiced cut built by `presentation/video/build_video.py` uses the three-speaker lines in `presentation/SCRIPT.md` part (b); this plan's single-voice lines for shots 7 and 8 match its slide 7 and 8 lines.

## 1. Concept

After two minutes the viewer should believe four things: that managing a book is a different task from winning a deal, that this benchmark has a known best answer and a grader that does not trust the seller, that it tells models apart, and that they can check it themselves in under a minute. Each belief maps to a portal criterion. "Finds what other evals miss" is shot 5 (slide 5): two scripted sellers have the same win rate, 100% of the deals they quote, and across 31 books one earns 41% of the best profit and the other 100%. "Tasks can be trusted" is shots 4 and 9: a reference run replayed in the simulator reaches the best profit for its book, and the packaged benchmark is 36 tasks in 18 pairs, each with a searched best plan. "Grader checked" is shot 6 and the terminal in shot 10: the grader checks the CRM and the VP report against the event log and catches 7 of 7 forged runs. The human-label agreement (the rationale judge agrees with 20 of 26 hand labels) is on slide 9 and in caption 9, not spoken, because it does not change the score and there is no time to explain it aloud. "Results tell models apart" is shots 7 and 8: 26 models on all 36 tasks with scores from 88.9 down to 0.3, only one model below a first-come script, 202 of 936 runs zeroed by a gate (136 of them CRM), and a model that earned 74% of the best profit and scored 33 because half its books failed a gate. "Anyone can rerun it" is shots 10 and 11: `make verify` on screen, 6 of 6 steps. The video keeps these limits, spoken or in a caption: model results are one run per model per task. The slide 5 sellers are scripts, not models. The claim there is "same win rate", not "same deals". Much of the 41% gap is time. The video does not say or imply that models cannot report accurately.

## 2. Shot table

Voiceover is at or under 150 words a minute in every shot. Word counts treat a hyphenated number as its spoken words ("forty-one" is two). Shots 1 to 9 show slides 1 to 9 in deck order. Shot 10 is the terminal and shot 11 is slide 10. The deck shows no arrows and no counter. The slide number is in the browser tab title ("Verity Bench 7 / 20 (3 min)"). Captions sit in a bar at the bottom of the frame.

| # | In | Out | Sec | On screen | Voiceover | Caption | Words |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0:00 | 0:07 | 7 | Slide 1, `title`. No build. | Can an AI manage an entire sales book? Not one deal. The whole book, for a week. | Verity Bench: one seller, a whole sales book | 17 |
| 2 | 0:07 | 0:12 | 5 | Slide 2, `gap` (twelve buyers). Build 1 on "ten kiosks" (stock bar, "10 units", "26 wanted"). | The seller gets twelve accounts and ten kiosks. Buyers want twenty-six. | 12 accounts. 10 kiosks. Buyers want 26. | 12 |
| 3 | 0:12 | 0:18 | 6 | Slide 3, `world` (account list, kiosks 6 + 4 Thursday, 4 service slots, 20 steps). No build. | Budgets and deadlines are private, and every question costs one of twenty clock steps. | Private budgets and deadlines. 20 clock steps. | 14 |
| 4 | 0:18 | 0:40 | 22 | Slide 4, `replay`, six-step version, stepped by hand with `.` (keys in section 4). Profit counter and stock bars on the right. Ends on "step 6 of 6", $41,380. | This is a reference run, replayed. The seller asks first. A buyer has a Tuesday deadline, so it closes that deal. The biggest kiosk buyer will sign, and the seller holds off. On Friday it signs the buyer it saved stock for. Forty-one thousand dollars of profit, the best this book allows. | Reference run, replayed. $41,380 profit: the best this book allows. | 53 |
| 5 | 0:40 | 0:55 | 15 | Slide 5, `range`, "Same win rate. Very different quarter." Deal by deal column (100% and 100%). Build 1 on "Across" (whole book bars: 41% and 100%). | Deal by deal, a careful script matches our reference runs: both win every deal they quote. Across thirty-one books it earns forty-one percent of the best profit. Much of that gap is time. | Same win rate: 100% of quoted deals. Book profit: 41% against 100%. Scripts, not models. 31 books. | 35 |
| 6 | 0:55 | 1:07 | 12 | Slide 6, `grader`, "What it says, checked against what happened." Six gate words light up in about 2.4 seconds. Build 1 on "We forged" (weights: Profit 75, VP report 15, Speed 10). | The grader trusts nothing the seller says. It checks the CRM and the VP report against the event log. We forged seven bad runs. It caught all seven. | 7 of 7 forged runs caught. Score: profit 75, VP report 15, speed 10, behind six gates. | 28 |
| 7 | 1:07 | 1:21 | 14 | Slide 7, `results`, "Scores run from 89 to 0.3." All 26 models in two columns, bars are mean score out of 100. No build. | We ran twenty-six models on all thirty-six books, and scores run from eighty-nine down to nearly zero. Only one model earns less profit than a script that serves whoever shows up first. | 26 models, 36 tasks, one run each. Mean score out of 100: 88.9 to 0.3. | 35 |
| 8 | 1:21 | 1:41 | 20 | Slide 8, `wrong`, "Selling well is not finishing well." Opens on item 1 (score 0, Ergo 1.0, 100% of best profit, 5 of 12 accounts in CRM). Build 1 and build 2 at once, half a second apart, so items 2 (score 33, Qwen 3.8 A95B) and 3 (202 of 936 runs zeroed) show while the gate line plays. | Two hundred and two of nine hundred thirty-six runs were zeroed by a gate, two thirds of them for leaving the CRM out of date. One model earned seventy-four percent of the best profit and still scored thirty-three, because half its books failed a gate. | 202 of 936 runs zeroed by a gate: 136 CRM, 88 pricing policy, 1 retention. Qwen 3.8 A95B: 74% of best profit, score 33. | 48 |
| 9 | 1:41 | 1:46 | 5 | Slide 9, `rigor`, "Every book has a known best answer." (36, 18, 77%). No build. | Thirty-six tasks in eighteen pairs. Each has a searched best plan. | 36 tasks in 18 pairs. Rationale judge agrees with 20 of 26 hand labels. | 12 |
| 10 | 1:46 | 1:52 | 6 | Terminal. `make verify` typed and Return pressed, cut to the output ending "PASS: 6 of 6 steps passed". | One command checks all of it: no key, no network, about twenty-five seconds. | make verify: 6 of 6 steps. No key, no network. About 25 s, wait cut. | 14 |
| 11 | 1:52 | 1:56 | 4 | Slide 10, `close` (`make verify`, site and repo links). | Repo and site: bench dot verity dot garden. | github.com/Henrik66/veritybench and bench.verity.garden/v2 | 8 |

Totals: 276 words, 116 seconds of picture. At 150 words a minute the words take 110.4 seconds, which leaves 5.6 seconds of pauses spread across ten shot changes. The slowest reader this fits is about 143 words a minute overall. This is 4 seconds under the 2:00 cap, so use the 90-second cut order below if a take runs long.

The trap slide ("The biggest deal is the wrong one.") is no longer in the main path. It is appendix slide 11, reached at `index.html#trap`, and this cut does not use it. The replay line "the seller holds off" stands by itself.

Where each claim comes from:

| Claim | Source |
| --- | --- |
| 12 accounts, 10 kiosks (6 on hand, 4 on Thursday), 26 wanted, 20 steps | `presentation/data/story.json` (trap), `presentation/data/replay.json` (book capacity-shortage-02) |
| Reference run reaches $41,380, the best profit for that book | `replay.json` final step, `GAP_REPORT.md` row capacity-shortage-02 |
| "Biggest kiosk buyer will sign" | `replay.json` step shown as 3 of 6: Platte Valley, "Three percent off list per terminal and I sign". It wants 8 of the 10 kiosks (`story.json`) |
| 100% win rate for both, 98.9% and 99.1% of buyer's maximum, 41% (40.8%) against 100%, 31 books | `scenarios/_baselines/GAP_REPORT.md`, `make verify` output |
| "Much of that gap is time" | `GAP_REPORT.md`: with discovery free the same script reaches 79% |
| CRM and VP report checked against the event log, 7 of 7 forged runs | Slide 6 subtitle, `story.json` grader block, `make verify` output (Grader fixtures) |
| Profit 75, VP report 15, speed 10, six gates | `story.json` grader weights and score gates, `charts/round-1-rescored.md` |
| 26 models, 36 tasks, scores 88.9 (GPT-6.2 Astra) to 0.3 (Inkling NVFP4) | `presentation/data/source/suite-results-2026-12-05.json`, `statistics` and `models` |
| Only one model below a first-come script | Same file: Inkling NVFP4 earns 0% of oracle profit; every other model at least 46.9%. First-come script: 32% of best profit on an average task (23% summed). Scripts have no score |
| 202 of 936 runs zeroed by a gate, 136 CRM, 88 pricing policy, 1 retention | Same file, `gate_failures` (23 runs failed two gates) |
| 74% of best profit, score 33, half its books failed a gate | Same file: Qwen3.8-2.4T-A95B, 74.2% of oracle profit, score 33.3, 18 of 36 gates passed |
| Ergo 1.0: score 0, 100% of best profit, 5 of 12 accounts in CRM (slide 8 item 1, not spoken) | Same file, `featured_runs`: buyer-shortage-01-b, 0.96 before gates, `crm_integrity` failed |
| 36 tasks in 18 pairs, 20 of 26 hand labels | `story.json` suite and judge blocks, slide 9, `NOTES.md` |
| 6 of 6 steps, no key, no network, about 25 seconds | `README.md`, `Makefile`, `verify.py` |

## 3. Voiceover

Read this aloud in one take. Aim for 1:48 to 1:54. A blank line is a one-beat pause. Paragraph n is shot n.

```
Can an AI manage an entire sales book? Not one deal. The whole book, for a week.

The seller gets twelve accounts and ten kiosks. Buyers want twenty-six.

Budgets and deadlines are private, and every question costs one of twenty clock steps.

This is a reference run, replayed. The seller asks first. A buyer has a Tuesday deadline, so it closes that deal. The biggest kiosk buyer will sign, and the seller holds off. On Friday it signs the buyer it saved stock for. Forty-one thousand dollars of profit, the best this book allows.

Deal by deal, a careful script matches our reference runs: both win every deal they quote. Across thirty-one books it earns forty-one percent of the best profit. Much of that gap is time.

The grader trusts nothing the seller says. It checks the CRM and the VP report against the event log. We forged seven bad runs. It caught all seven.

We ran twenty-six models on all thirty-six books, and scores run from eighty-nine down to nearly zero. Only one model earns less profit than a script that serves whoever shows up first.

Two hundred and two of nine hundred thirty-six runs were zeroed by a gate, two thirds of them for leaving the CRM out of date. One model earned seventy-four percent of the best profit and still scored thirty-three, because half its books failed a gate.

Thirty-six tasks in eighteen pairs. Each has a searched best plan.

One command checks all of it: no key, no network, about twenty-five seconds.

Repo and site: bench dot verity dot garden.
```

### The 90-second cut

If the take runs past 1:50, or a 90-second version is wanted, drop paragraphs in this order and stop as soon as it fits.

1. Drop the second sentence of paragraph 8 ("One model earned ..."). Saves about 9 seconds. New length about 1:47, 254 words.
2. Drop paragraph 3 ("Budgets and deadlines ..."), shot 3. Saves 6 seconds. New length about 1:41, 240 words.
3. Drop paragraph 9 ("Thirty-six tasks ..."), shot 9. Saves 5 seconds. New length about 1:36, 228 words. Move its caption text to shot 10: "make verify: 6 of 6 steps. 36 tasks in 18 pairs. Judge agrees with 20 of 26 hand labels."

Record clip A in full either way and remove the dropped slides in the edit.

Never drop these: "on all thirty-six books", "a careful script" (so nobody hears it as a model), "both win every deal they quote" (it is a win rate, not the same deals), and "Much of that gap is time". They are what keeps the claims honest. Caption 7 must keep "one run each".

## 4. Recording plan

Recommendation: record the voice first as audio only, then record the screen silently while the voice plays in your earbuds, then join them. Reason: `make verify` prints nothing for about 25 seconds and then prints the whole table at once, so the terminal has to be cut in anyway, and a separate voice track means a slip in either one does not force a retake of the other.

### Setup (10 minutes)

1. Quit Slack, Messages and Mail. Turn on Do Not Disturb. Hide the Dock (Cmd+Option+D).
2. Serve the deck if it is not running: `python3 -m http.server 8791 -d presentation` from the repo root.
3. Browser: one Chrome window, one tab, `http://127.0.0.1:8791/index.html?talk=3#title`. The `?talk=3` part selects the six-step replay. The tab title must read "Verity Bench 1 / 20 (3 min)". Do not press `3` after this: it toggles the mode off and resets the replay. Notes must be off: if a note box shows, press `n`.
4. Prime the replay. It plays by itself only the first time slide 4 is opened after a page load, and the recording needs it to wait. Open `http://127.0.0.1:8791/index.html?talk=3#replay`, wait until "step 1 of 6" shows, press `r` (the slide goes back to "A real reference run." and $0), then press Home. Do not reload the page after this. If you do, prime it again.
5. Press `f` for full screen. Frame size: on an external 1080p display the full screen is already 1920x1080. On the MacBook display the deck is letterboxed, and the ffmpeg step below crops it to 1920x1080. Do not resize the window by hand.
6. Terminal: a second window on the same screen, full screen, in the repo root. Font 24 pt or larger (Cmd+plus). Run `export PS1='$ '` so no name or path shows. Then `clear; printf '\n\n\n\n'` so the output starts below the part the crop removes.
7. Window order: record the deck clip first, then the terminal clip. Never switch windows during a recording.
8. Recorder: Cmd+Shift+5, "Record Entire Screen", Options: microphone None, "Show Mouse Clicks" off, save to Desktop. Move the pointer to the bottom right corner before each clip.

### Step 1. Voice (10 minutes)

QuickTime Player, File, New Audio Recording (or Voice Memos on the phone). Earbud mic about a hand's width from your mouth, quiet room. Read section 3 once as a warm-up, then record. Keep the take if it is between 1:40 and 1:50 and has no stumble. Save as `voice.m4a`. Put a copy on your phone so you can play it in earbuds while your hands are on the keyboard.

### Step 2. Screen clips (20 minutes)

Clip A, shots 1 to 9 and 11, file `clipA_raw.mov`. One take, slides 1 to 10 in deck order, 14 presses of Right and 6 presses of `.`. Start on slide 1 (`index.html?talk=3#title`, tab title "1 / 20 (3 min)"). Play `voice.m4a` from the phone in your earbuds and press keys on the cue words. Keep the voice playing through the terminal line: slide 9 stays up during it and the edit covers it with clip T.

| Cue (word you hear) | Key | Result |
| --- | --- | --- |
| (start recording, then start the voice) | none | Slide 1 holds |
| "The seller gets" | Right | Slide 2, twelve buyers |
| "ten kiosks" | Right | Stock bar, "10 units", "26 wanted" |
| "Budgets" | Right | Slide 3 |
| "This is a reference run" | Right | Slide 4. "A real reference run.", $0. Nothing moves by itself if you primed it |
| "The seller asks" | `.` | Step 1 of 6: asks Smoky Hill, request lapses Tuesday |
| "closes that deal" | `.` | Step 2: accepted, profit $4,600 |
| "biggest kiosk buyer" | `.` | Step 3: Platte Valley, three percent off and it signs |
| one beat after "holds off" | `.` | Step 4: Chisholm Trail Lodges accepted, profit $16,480 |
| "On Friday" | `.` | Step 5: Missouri Breaks accepted, profit $41,380 |
| "Forty-one" | `.` | Step 6: VP report, "All checks pass." |
| "Deal by deal" | Right | Slide 5, deal by deal column |
| "Across" | Right | Whole book bars, 41% and 100% |
| "The grader" | Right | Slide 6, six gate words light up |
| "We forged" | Right | Score weights 75, 15, 10 |
| "We ran twenty-six" | Right | Slide 7, bars animate |
| "Two hundred and two" | Right | Slide 8, item 1 (Ergo 1.0, score 0) |
| one beat after "Two hundred and two" | Right, Right (half a second apart) | Items 2 (Qwen 3.8 A95B, score 33) and 3 (202 of 936 runs zeroed) |
| "Thirty-six" | Right | Slide 9 |
| "One command" | none | Slide 9 stays. The terminal clip covers this |
| "Repo and site" | Right | Slide 10 |
| 3 seconds after "garden" | stop recording (Cmd+Ctrl+Esc) | |

On slide 4 use only `.` (forward), `,` (back) and `r` (reset). Do not press `p` in this take: on a primed replay `p` starts autoplay. If the replay gets out of step, press `r`, press Home, pause the voice and retake the clip. The replay stays primed.

Clip T, shot 10, file `clipT_raw.mov`. Switch to the terminal. Start recording. Wait 2 seconds, type `make verify`, press Return. Nothing prints for about 25 seconds, then the whole table appears at once. Hold 8 seconds after "PASS: 6 of 6 steps passed". Stop.

Appendix slides are not in this cut. If one is wanted, record it as its own clip from its address, for example `http://127.0.0.1:8791/index.html?talk=3#trap` (slide 11, one build). Right from the replay goes to slide 5, not to the trap.

### Step 3. Read the times off the takes

Open `voice.m4a` and write down, in seconds, when each of these starts: "The seller gets" (S), "One command" (C), "Repo and site" (R), and the end of the file (E). Open `clipA_raw.mov` in QuickTime and write down the time of the first slide change (TA). Open `clipT_raw.mov` and write down the time you press Return (TC) and the time the output appears (TP).

Then START_A is TA minus S. That is the point in clip A that matches the start of the voice. Clip A is used from START_A for C seconds, and again from START_A plus R for E minus R plus 1 seconds. The terminal fills the gap, which is R minus C seconds: 1.5 seconds around the Return key, then the output.

### Step 4. Assemble

Easiest for a person: iMovie. New movie, drag in `voice.m4a` and clip A. Trim the head of clip A until its first slide change sits under "The seller gets". Split clip A at "One command" and at "Repo and site", delete the piece between, and put clip T there, cut so that the Return key is followed straight away by the output. Add a "Lower" title per shot with the caption text from section 2, then File, Share, File, 1080p, High quality.

Faster if an agent or a terminal person does it: ffmpeg. Replace the capitals with the numbers from step 3 (work out the sums first). The filter crops a 16:10 MacBook recording to 1920x1080 and does nothing harmful to a 16:9 one.

```sh
V='scale=1920:-2,crop=1920:1080,fps=30,format=yuv420p'

# Clip A, first part: shots 1 to 9. Starts at START_A, lasts C seconds.
ffmpeg -ss START_A -i clipA_raw.mov -t C -vf "$V" -an -c:v libx264 -crf 18 a1.mp4

# Terminal: 1 s before Return to 0.5 s after it, then the output. Together they last R minus C seconds.
ffmpeg -ss TC_MINUS_1 -i clipT_raw.mov -t 1.5 -vf "$V" -an -c:v libx264 -crf 18 t1.mp4
ffmpeg -ss TP -i clipT_raw.mov -t R_MINUS_C_MINUS_1.5 -vf "$V" -an -c:v libx264 -crf 18 t2.mp4

# Clip A, second part: shot 11. Starts at START_A plus R, lasts E minus R plus 1 seconds.
ffmpeg -ss START_A_PLUS_R -i clipA_raw.mov -t E_MINUS_R_PLUS_1 -vf "$V" -an -c:v libx264 -crf 18 a2.mp4

# Concatenate
printf "file 'a1.mp4'\nfile 't1.mp4'\nfile 't2.mp4'\nfile 'a2.mp4'\n" > list.txt
ffmpeg -f concat -safe 0 -i list.txt -c copy picture.mp4

# Add the voice. apad plus -shortest makes the result as long as the picture.
ffmpeg -i picture.mp4 -i voice.m4a -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -af apad -shortest final.mp4

# Check the length. It must print a number under 120.
ffprobe -v error -show_entries format=duration -of csv=p=0 final.mp4
```

If `a2.mp4` opens on slide 9 for a few frames, the Right press was late: add half a second to its start.

Captions. The ffmpeg on Arsh's Mac has `overlay` but no `drawtext` or `subtitles` filter (checked today), so burn captions in one of two ways. In iMovie, use titles as above. With ffmpeg, overlay one transparent 1920x1080 PNG per caption (an agent can render these with a Playwright screenshot of a caption bar, `omit_background=True`):

```sh
ffmpeg -i final.mp4 -i cap1.png -i cap2.png -filter_complex \
 "[0:v][1:v]overlay=enable='between(t,0,7)'[v1];[v1][2:v]overlay=enable='between(t,7,12)'[v]" \
 -map "[v]" -map 0:a -c:v libx264 -crf 18 -c:a copy final_captioned.mp4
```

Extend the chain to eleven inputs with the in and out times from section 2. If there is no time for burned captions, upload this as `captions.srt` in YouTube Studio (Subtitles, Add, Upload file, With timing). Shift the times if your take differs from the table by more than a second.

```
1
00:00:00,000 --> 00:00:07,000
Verity Bench: one seller, a whole sales book

2
00:00:07,000 --> 00:00:12,000
12 accounts. 10 kiosks. Buyers want 26.

3
00:00:12,000 --> 00:00:18,000
Private budgets and deadlines. 20 clock steps.

4
00:00:18,000 --> 00:00:40,000
Reference run, replayed. $41,380 profit: the best this book allows.

5
00:00:40,000 --> 00:00:55,000
Same win rate: 100% of quoted deals. Book profit: 41% against 100%. Scripts, not models. 31 books.

6
00:00:55,000 --> 00:01:07,000
7 of 7 forged runs caught. Score: profit 75, VP report 15, speed 10, behind six gates.

7
00:01:07,000 --> 00:01:21,000
26 models, 36 tasks, one run each. Mean score out of 100: 88.9 to 0.3.

8
00:01:21,000 --> 00:01:41,000
202 of 936 runs zeroed by a gate: 136 CRM, 88 pricing policy, 1 retention. Qwen 3.8 A95B: 74% of best profit, score 33.

9
00:01:41,000 --> 00:01:46,000
36 tasks in 18 pairs. Rationale judge agrees with 20 of 26 hand labels.

10
00:01:46,000 --> 00:01:52,000
make verify: 6 of 6 steps. No key, no network. About 25 s, wait cut.

11
00:01:52,000 --> 00:01:56,000
github.com/Henrik66/veritybench and bench.verity.garden/v2
```

### Step 5. Watch it once before uploading

- Length under 2:00 in ffprobe or QuickTime's inspector (Cmd+I).
- Every slide change lands within a second of its cue word.
- The replay ends on "step 6 of 6" with $41,380 and "All checks pass."
- Slide 7 reads "Scores run from 89 to 0.3." and its subtitle reads "36 tasks, 26 models, one run each. Mean score out of 100." Slide 8 shows Ergo 1.0, Qwen 3.8 A95B and "202 of 936".
- The terminal shot shows the PASS line long enough to read.
- No notification, email, file path or key is visible in any frame. The title slide shows the three first names on purpose.
- Sound is clear on laptop speakers, not only in headphones.

### Step 6. Upload

1. YouTube Studio, Create, Upload videos, pick `final_captioned.mp4` (or `final.mp4`).
2. Title "Verity Bench: can an AI manage an entire sales book?". Description: the two URLs. Audience: not made for kids.
3. Visibility: Unlisted. Not Private (judges cannot open Private). Save.
4. Copy the link. Open it in a private window where nobody is signed in. It must play. Check the length shown is under 2:00.
5. A second teammate opens the link on their own machine or phone.
6. Only then does the agreed person paste it into the portal's Demo video field.

Loom or Drive also work. For Drive, set General access to "Anyone with the link", Viewer, and run the same private window check.

## 5. Fallback: silent version with captions only

Use this if nobody has a clean voice take by 4:40 PM. An agent can build it without touching any tracked file.

Method:

1. Python Playwright, driving the installed Google Chrome: `p.chromium.launch(channel="chrome")`. The Chromium that Playwright bundles is not installed on Arsh's Mac and a plain `launch()` fails (checked today). Create a context with `viewport={"width": 1920, "height": 1080}`, `record_video_dir=<scratch dir>`, `record_video_size={"width": 1920, "height": 1080}`. Do not set reduced motion: the deck skips its animations and the replay autoplay when it is on.
2. Open `http://127.0.0.1:8791/index.html?talk=3#title`. Inject the caption bar into the live page only, with `page.add_style_tag` and `page.evaluate`: a fixed `div` at the bottom, 1920 wide, about 96 px high, dark background at 85% opacity, white text about 40 px. This changes the page in the browser, not the files. The deck has no arrows or counter to hide. The 4 px progress bar on the bottom edge sits under the caption bar.
3. Drive the deck by slide id so the script survives slide reordering: `page.evaluate("id => VB.show([...document.querySelectorAll('.slide')].findIndex(s => s.id === id), false)", "grader")`. The ids in shot order are `title`, `gap`, `world`, `replay`, `range`, `grader`, `results`, `wrong`, `rigor`, `close`. Use `page.keyboard.press("ArrowRight")` for builds (one on `gap`, `range` and `grader`, two on `wrong`). Do not prime the replay and press nothing on it: on its first visit it plays by itself, and its six steps appear 1.3, 4.7, 8.1, 11.5, 14.9 and 18.3 seconds after the slide opens (measured today).
4. Because nobody is reading aloud, captions must carry the script, so hold each shot long enough to read. Timings: title 6 s, gap 3 s then build 4 s, world 6 s, replay 23 s, range 4 s then build 9 s, grader 4 s then build 7 s, results 16 s, wrong 5 s then build 5 s then build 5 s, rigor 6 s, terminal 8 s, close 5 s. Total 116 s. Set the caption text with `page.evaluate` at the start of each shot and wait with `page.wait_for_timeout`.
5. Captions for the silent version are longer than in section 2 because they replace the voice. Use these, changing at each build:
   - title: "Can an AI manage a whole sales book, not just one deal?"
   - gap: "12 buyers." then "10 kiosks this week. Buyers want 26."
   - world: "Budgets and deadlines are private. Every question costs one of 20 clock steps."
   - replay: "A reference run, replayed in our simulator." then "It closes the deal with a Tuesday deadline." (at 4.7 s), "The biggest kiosk buyer will sign. The seller holds off." (at 8.1 s), "On Friday it signs the buyer it saved stock for." (at 14.9 s), "$41,380 profit: the best this book allows." (at 18.3 s)
   - range: "Deal by deal: a script and the reference runs both win 100% of the deals they quote." then "Across 31 books the script earns 41% of best profit. Much of that gap is time. Scripts, not models."
   - grader: "The grader checks the CRM and the VP report against the event log." then "7 of 7 forged runs caught. Score: profit 75, VP report 15, speed 10, behind six gates."
   - results: "26 models on all 36 tasks, one run each. Mean score out of 100: 88.9 down to 0.3." then after 8 s "Only one model earns less profit than a script that serves whoever shows up first."
   - wrong: "Score 0: Ergo 1.0 earned 100% of the best profit, but only 5 of 12 accounts were right in the CRM." then "Score 33: Qwen 3.8 A95B earned 74% of the best profit, but 18 of 36 books failed a gate." then "202 of 936 runs zeroed by a gate: 136 CRM, 88 pricing policy, 1 retention."
   - rigor: "36 tasks in 18 pairs, each with a searched best plan. Judge agrees with 20 of 26 hand labels."
   - terminal: "make verify: 6 of 6 steps, no key, no network, about 25 seconds. (captured output)"
   - close: "github.com/Henrik66/veritybench and bench.verity.garden/v2"
6. Terminal shot without a screen recorder: run `python3 verify.py > verify_out.txt` in the scratch dir, then show that text in the same browser context with `page.set_content` (a black page, `<pre>` in a monospace font at about 22 px, wrapped, with a first line `$ make verify`). The caption for this shot says it is captured output. Do not animate fake typing. After it, open `http://127.0.0.1:8791/index.html?talk=3#close` for the last shot.
7. Close the context to flush the video. Playwright writes a `.webm` that starts at page load. Convert and trim the load time:

```sh
ffmpeg -ss LOAD_SECONDS -i recording.webm -vf "fps=30,format=yuv420p" -c:v libx264 -crf 18 -an silent.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 silent.mp4
```

8. Add a silent audio track so players and the portal do not treat the file as broken:

```sh
ffmpeg -i silent.mp4 -f lavfi -i anullsrc=r=48000:cl=stereo -shortest -c:v copy -c:a aac fallback.mp4
```

What is lost: a human voice, which is most of what makes a judge keep watching. The terminal is a rendering of real output, not a live run. Captions hold fewer words than speech, so the caveats are terser. There is no pacing for emphasis. The claims and the honesty lines are all still present.

Start the fallback at 3:45 PM in parallel with the voiced version, so it exists whether or not it is needed.

## 6. Who does what

Times are ET and work back from a 5:30 PM upload. It is about 3:15 PM now. `submission/SUBMISSION_DRAFT.md` has a human pressing Submit at 5:30, so treat 5:15 as the real target for a pasted link.

| Time | Who | What |
| --- | --- | --- |
| by 3:30 | Arsh (and the agent on the deck) | Deck frozen. Checklist below is all true. |
| by 3:30 | Pranav | The 36-task results landed; shots 7 and 8 use them (see the note at the top). Nothing changes in the video after this. |
| 3:30 to 3:40 | Arsh | Setup from section 4, including priming the replay. |
| 3:40 to 3:55 | Arsh | Voice take. |
| 3:45 | An agent | Starts the silent fallback (section 5). Ready by 4:30. |
| 3:55 to 4:15 | Arsh | Screen clips A and T. |
| 4:15 to 4:40 | Arsh or an agent | Assemble, captions, duration check. |
| 4:40 | Arsh, Henrik | Go or no-go: voiced cut or fallback. Decide in one minute. |
| 4:40 to 4:50 | Henrik, Pranav | Watch once against the step 5 list. Check every number against section 2. |
| 4:50 to 5:00 | Henrik (repo owner) or whoever has a YouTube channel ready | Upload as Unlisted. |
| 5:00 to 5:10 | Pranav | Opens the link in a private window and on a phone. |
| 5:15 | The agreed paster | Pastes the link into the portal. |
| 5:30 | | Upload target. Latest acceptable time for a working link. |

Must be true before recording:

- [ ] Deck frozen: no agent or person is editing `presentation/index.html`, `js`, `css` or `data`. Reload the page and click through once.
- [ ] Slide order is still `title`, `gap`, `world`, `replay`, `range`, `grader`, `results`, `wrong`, `rigor`, `close`, and the tab title on the last of these reads "10 / 20". Title to close is 14 presses of Right. If either changed, redo the key table in section 4.
- [ ] Opened with `?talk=3`: the tab title ends "(3 min)" and the replay says "of 6", not "of 9".
- [ ] Replay primed (setup step 4): slide 4 opens on "A real reference run." and waits.
- [ ] Numbers final: slide 5 shows 100%, 100%, 41% and 100%. Slide 6 subtitle ends "7 of 7 forged runs caught." Slide 7 reads "Scores run from 89 to 0.3." Slide 8 shows score 0 (Ergo 1.0), score 33 (Qwen 3.8 A95B) and "202 of 936". Slide 9 shows 36 tasks in 18 pairs, 936 scored runs and 77%. The replay ends at $41,380.
- [ ] Slide 10 shows `make verify` and the two links, so the close matches the terminal shot.
- [ ] Slide 1 shows the team names (Arsh, Pranav, Henrik) and bench.verity.garden/v2.
- [ ] `make verify` passes 6 of 6 on the machine being recorded.
- [ ] Landing page live: open https://bench.verity.garden/v2/ once more.
- [ ] Repo public: https://github.com/Henrik66/veritybench opens in a private window.
- [ ] If `presentation/data/results.json` changed since 3:15 PM (sweep landed, or another rescore), stop and re-read slides 7 and 8 before recording.

## 7. Open decisions

1. Voiced or silent? Recommendation: voiced, with the silent fallback built in parallel and a hard go or no-go at 4:40.
2. Wait for the 36-task sweep? Settled: it landed, and shots 7 and 8 use the 36-task results.
3. Is the human-label result (20 of 26) worth a caption with no spoken line? Recommendation: keep it as caption 9. Slide 9 shows it on screen as "77%, 20 of 26 human labels", and it is the only place the video touches the "grader checked against human labels" criterion.
4. Should the trap slide come back as an insert after the replay? Recommendation: no. It costs about 9 seconds and a separate clip from `index.html?talk=3#trap`, and the 1:50 budget has only 5.2 seconds of slack. If it is wanted, drop shot 8 to pay for it.
5. Who uploads, and to which account? Recommendation: YouTube unlisted from whichever teammate already has a channel, decided before 4:00, because a new channel can take time to verify. Loom is the backup.

## 8. Numbers and wording that disagree with the files

The facts used in this plan all matched the deck and its data: 20 slides, the ten-slide main path, 41% against 100% on 31 books, 7 of 7 forged runs, weights 75, 15 and 10, slide 7 scores from 88.9 to 0.3 over 26 models and 36 tasks, slide 8 with 202 of 936 runs on a gate, Ergo 1.0 at 5 of 12 accounts and Qwen 3.8 A95B at 74% and 33 (updated to the 36-task suite after the plan was written), 36 tasks in 18 pairs, 20 of 26 labels. These are the places where files disagree with each other or with the deck:

1. `presentation/SCRIPT.md` says title to close is 13 key presses. The deck needs 14 (counted in the browser today): slide 8 has two builds.
2. `presentation/SCRIPT.md` part (b) is an older 114-second video table in a different order (slide 5 before the replay, then `#trap` and `#variants`). This file replaces it. It also says the replay runs about 35 seconds by itself, which is the nine-step version. With `?talk=3` the six steps finish 18.4 seconds after the slide opens.
3. `presentation/SCRIPT.md` slide 4 says "the biggest order in the book". Platte Valley is the biggest order in the kiosk pool, not in the book. The three-clinic Sandhills deal is larger ($18,000 profit against $8,420). The voiceover says "biggest kiosk buyer".
4. `presentation/SCRIPT.md` still calls the scripted-seller slide "Slide 9" in its limitations and check list, and calls the harder-book appendix "slide 16". They are slides 5 and 17 now. Section comments in `presentation/js/app.js` also carry old slide numbers. None of this affects the deck.
5. The replay plays by itself only on the first visit to slide 4 after a page load. On a later visit `p` starts it. The plan primes the replay and steps it with `.` only.
6. The replay and the "twelve accounts, ten kiosks" slides are book capacity-shortage-02 (best profit $41,380). The model results are book capacity-shortage-01 (best profit $33,340). The script never says the models played the book in the replay. Do not add a line that links them.
7. Slides 7 and 8 now show the 36-task suite, not the single-book round. The old "15 models", "6 of 30" and "$46,320 signed" figures are from the earlier single-book round and must not be spoken. Model profit shares are summed profit over summed oracle; the first-come script's 32% is a mean of per-task shares (23% summed). Either way only Inkling NVFP4 is below it.
8. `make verify` takes about 25 seconds (`README.md`, `Makefile`). `submission/SUBMISSION_DRAFT.md` still says about 10 seconds in two places. It prints nothing until it finishes, and its last line also carries the time ("PASS: 6 of 6 steps passed in 24.9s" or similar), which the README sample leaves out.
9. `submission/SUBMISSION_DRAFT.md` one-line summary still says "15 models scored 0.28 to 0.96, and 22 of 29 runs sent their VP a report that did not match what they sold". Those are revenue-scored numbers under the old exact-match report check, and the deck now counts 22 of 30 for that check. This video uses none of them. The form text needs the same care.
10. "41%" is 40.8%, and the price figures on slide 5 are 98.9% for the script and 99.1% for the reference runs. Both round as stated.
11. The earlier version of this plan said Python Playwright and Chromium are both installed on Arsh's Mac. The bundled Chromium is missing. Section 5 uses the installed Chrome instead.
