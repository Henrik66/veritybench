# Verity Bench presentation

A static, offline slideshow the team presents from. Nineteen slides (fourteen plus five appendix slides) on a fixed 1920x1080 stage that scales to the window. No build step, no framework, no network requests.

## Open it

```sh
open presentation/index.html                      # straight from the file system
python3 -m http.server 8791 -d presentation       # then visit http://127.0.0.1:8791/index.html
```

Add a slide id to the URL to start there, for example `index.html#replay`.

## Controls

| Key | Action |
| --- | --- |
| Right arrow, down arrow, space, Page Down, click | Next build step, then next slide |
| Left arrow, up arrow, shift + space, Page Up | Back |
| Home, End | First and last slide |
| `f` | Toggle fullscreen |
| `n` | Show or hide the speaker note for the current slide |
| `p` | Play or pause the run replay (slide 4) |
| `.` and `,` | Step the replay forward or back |
| `r` | Restart the replay |

Slides 2, 5, 6, 8, 9 and 12 have one build step: the first press reveals the second half of the slide. Slide 11 has two. The replay starts by itself when its slide is first shown and takes about 40 seconds.

The words to say are in `SCRIPT.md`: the four-minute talk with every key press, the two-minute video script, a 30-second pitch and a question crib.

Speaker notes are in `NOTES.md`, one paragraph per slide. The same text sits in each slide's `<p class="note">` in `index.html`, which is what the `n` key shows. If you edit one, edit the other.

## Refresh everything with one command

```sh
python3 presentation/refresh.py
```

Run it whenever books, the grader or the model results change. It regenerates every file in `presentation/data/` from the current repo and prints what changed. Running it twice in a row changes nothing the second time.

What it reads:

- `scenarios/`: every evaluation book, the baseline script (`scenarios/_baselines/run_baselines.py --json`), the reference trace for the replay, the practice transcripts.
- `agent/simulator/`: replays the reference trace and solves for the best plan in the trap and variant slides.
- `evaluation-fixtures/runs/*/expected.json`: reference and forged runs for the grader slides.
- `grader/grade.py`: the score weights on slide 8 (the `SCORES` table).
- `scenarios/_baselines/gap_report.json`: the deal view against book view on slide 9 and its appendix table (win rate, price capture and share of best profit per scripted seller). Without that file slide 9 falls back to the scripted baselines on the replay book.
- Model results, the first of these that exists: the path given with `--results`, then `submission/results/results.json` (written by `submission/results.py`), then downloaded runs under `run-output/`, which it regrades with `submission/results.py` into a temporary folder outside the repo, then the newest findings export in `presentation/data/source/findings-*.md`, read by `ingest_findings.py`.

What it writes, all in `presentation/data/`:

- `baselines.json`, `replay.json`, `story.json` and `data.js` (the same three as a script, so the page works from `file://`).
- `results.json` and `results.js`: one entry per seller model with each feedback mode it ran (mean score, mean share of best profit, mean revenue attainment, runs, books, valid runs) and the reason minus outcome-only comparison when both modes ran. Every number is copied from the results builder. Nothing is estimated.

The current results come from the last of those: `data/source/findings-2026-12-05.md` is Pranav's export of one book (capacity-shortage-01), 15 models, two practice arms, one run each. `ingest_findings.py` parses its tables, cross-checks the prose against the tables (14 checks, kept in `results.json` under `checks`) and prints a warning for any that disagree. Real run folders in the repo take priority over it as soon as they exist.

If there are no model results at all it keeps the "awaiting runs" state. It never replaces real results with that state by itself. `python3 presentation/refresh.py --awaiting` puts it back by hand.

Counts on the slides come from the data, so they stay true as books are added: the number of accounts and kiosks in the slide 3 headline, the number of other worlds on slide 7, the book count and score range on slide 9, the weights on slide 8. Hand-written text does not update itself, so the command ends with a warning for any book count in `NOTES.md`, `SCRIPT.md` or the notes in `index.html` that no longer matches.

The usual sequence once runs are downloaded:

```sh
python3 submission/results.py run-output/outcome_only run-output/reason --out submission/results
python3 presentation/refresh.py
```

The results slides then fill themselves: slide 10 ranks every model (bar is profit as a share of the best plan, number is the score, grey line is the scripted first-come seller), slide 11 shows the three featured runs and the count of reports that did not reconcile, slide 13 draws one line per matched model pair, and appendix slides 15 and 16 hold the full per-model table and the harder-book check. Slides 11 and 16 need fields only the findings export has. Over HTTP the page reads `data/results.json` on every load. From the file system it reads `data/results.js`.

`build_data.py` is the library behind `refresh.py` and still runs on its own (`--results PATH`, `--results-only`, `--awaiting`).

## What is real and what is a placeholder

Real, generated from the repo: `data/baselines.json`, `data/replay.json` (the slide shows nine of the 33 actions, listed as `STORY` at the top of `js/app.js`) and `data/story.json`.

Typed in by hand, from repo documents: the speaker notes and `SCRIPT.md` (the fuzz count is quoted from `submission/WRITEUP.md`, the judge agreement from `grader/README.md`), the one-word gate names and the short forged-run descriptions.

From the findings export: every model number (`data/results.json`). Placeholder: `data/team.js`, which holds "Team member 1" to "Team member 3". Edit that file by hand.

## Files

```
index.html         slides and speaker notes
NOTES.md           speaker notes, readable
css/style.css      all styles, in stage pixels
js/app.js          stage scaling, navigation, builds, replay, charts
refresh.py         one command to regenerate every data file
ingest_findings.py reads data/source/findings-*.md into data/results.json
build_data.py      the builders refresh.py calls
SCRIPT.md          talk track, video script, pitch, question crib
data/*.json        data, readable
data/data.js       the same data as a script, so the page works from file://
data/results.js    results.json as a script, for the same reason
data/team.js       team names, edit by hand
```

## Fonts

System fonts only. If Elms Sans is installed on the presenting machine it is used, otherwise Avenir Next or the system sans. Nothing is downloaded.
