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
| `3` | Switch the three-minute talk on or off (same as opening `index.html?talk=3`) |

The deck has 20 slides. The first 10 are the talk: 1 the question, 2 one deal against a book, 3 the book, 4 the run replay, 5 deal view against book view, 6 the grader, 7 model scores, 8 selling against finishing, 9 rigor, 10 close. Slides 11 to 20 are appendix, for questions: the trap, variants, other worlds, the feedback experiment (two slides), every model, the harder book, every scripted seller, every book, forged runs. Any slide opens by its address, for example `index.html#trap`.

Slides 2, 5, 6, 11, 12 and 14 have one build step: the first press reveals the second half of the slide. Slide 8 has two. The replay starts by itself when its slide is first shown and takes about 40 seconds.

Three-minute talk: open `index.html?talk=3`, or press `3`. The replay then plays six steps in about 20 seconds (`STORY_SHORT` at the top of `js/app.js`). The browser tab title shows the slide number and "(3 min)" when the mode is on. There are no arrows or counter on screen: a thin progress bar sits on the bottom edge of the window.

`refresh.py` also stamps the script and stylesheet tags in `index.html` with `?v=<hash of the file>`, so a browser never shows a cached copy of old data. After editing `js/app.js` or `css/style.css` by hand, run it once to update the stamps.

Model names carry the maker's mark, shown in the colours of the SVG files in `img/logos/` (listed in `data/logos.js` by `refresh.py`; a mark that is officially black is stored white). The model to maker map is `MAKERS` in `js/app.js`, keyed on the model id prefix. A maker with no file in `img/logos/` gets a letter tile: drop `<maker>.svg` into that folder and run `refresh.py` to replace it.

The words to say are in `SCRIPT.md`: the three-minute talk and the extended talk with every key press, the two-minute video script, a 30-second pitch and a question crib.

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
- `tools/round_two_score.py`: the score weights on slide 6 (the `WEIGHTS` table). `evaluation-fixtures/judge_agreement.json`: the judge agreement on slide 9.
- `scenarios/_baselines/gap_report.json`: the deal view against book view on slide 5 and its appendix table (win rate, price capture and share of best profit per scripted seller). Without that file slide 5 falls back to the scripted baselines on the replay book.
- Model results, the first of these that exists: the path given with `--results`, then `submission/results/results.json` (written by `submission/results.py`), then downloaded runs under `run-output/`, which it regrades with `submission/results.py` into a temporary folder outside the repo, then the newest findings export in `presentation/data/source/findings-*.md`, read by `ingest_findings.py`.

What it writes, all in `presentation/data/`:

- `baselines.json`, `replay.json`, `story.json` and `data.js` (the same three as a script, so the page works from `file://`).
- `results.json` and `results.js`: one entry per seller model with each feedback mode it ran (mean score, mean share of best profit, mean revenue attainment, runs, books, valid runs) and the reason minus outcome-only comparison when both modes ran. Every number is copied from the results builder. Nothing is estimated.

The current results come from `charts/round-1-rescored.json`, which `refresh.py` prefers over everything above when it is in the repo (in this checkout, or on `origin/main` through a read-only `git show`): the Round 1 runs on one book (capacity-shortage-01), 15 models, two practice arms, one run each, rescored with the profit rubric (75% gross profit, 15% VP report with partial credit, 10% speed, zero if a gate fails). `ingest_findings.py` reads `charts/findings.md` for what the rescore file does not hold (matched settings, the rationale audit, the harder book, the earlier revenue-weighted scores), cross-checks its prose against its tables, then replaces every score with the rescored one and keeps the earlier one beside it as `previous_score`. The saved export in `data/source/` is only a fallback. Anything still from the earlier round is labelled revenue-scored on the slide or in its note.

If there are no model results at all it keeps the "awaiting runs" state. It never replaces real results with that state by itself. `python3 presentation/refresh.py --awaiting` puts it back by hand.

Counts on the slides come from the data, so they stay true as books are added: the number of accounts and kiosks in the slide 3 headline, the number of other worlds on slide 13, the book and variant counts on slide 9, the weights and gates on slide 6. Hand-written text does not update itself, so the command ends with a warning for any book count in `NOTES.md`, `SCRIPT.md` or the notes in `index.html` that no longer matches.

The usual sequence once runs are downloaded:

```sh
python3 submission/results.py run-output/outcome_only run-output/reason --out submission/results
python3 presentation/refresh.py
```

The results slides then fill themselves: slide 7 ranks every model by Round 1 gross profit as a share of the best plan, mean of its runs, with the first-come script as a grey row (the bar is the percentage printed at its end, 100% is the full width; when full-suite results exist it switches to mean score), slide 8 shows three featured runs and the count of runs that failed a gate, slide 15 draws one line per matched model pair, and appendix slides 16 and 17 hold the full per-model table and the harder-book check. Slides 8 and 17 need fields only the rescore and findings files have. Over HTTP the page reads `data/results.json` on every load. From the file system it reads `data/results.js`.

`build_data.py` is the library behind `refresh.py` and still runs on its own (`--results PATH`, `--results-only`, `--awaiting`).

## The full-suite sweep

The benchmark is `revenue-hackathon/seller-benchmark-v1@5`: 36 tasks in 18 pairs. `tools/report_suite.py` writes its results to `run-output/veritybench-v1/results.json`, a folder that is not committed. `refresh.py` looks for that file, then for a committed copy at `charts/veritybench-v1.json`, `charts/suite-results.json` or `charts/results.json` (in this checkout or on `origin/main`), or takes one with `python3 presentation/refresh.py --suite PATH`. With none of those it uses the committed aggregate `data/source/suite-results-2026-12-05.json` (the newest `suite-results-*.json`): per-model and per-task scores, profit shares, gate counts, baselines and counts only, no episode logs. Its prose summary, with a provenance header, is `data/source/suite-findings-2026-12-05.md`. With suite results in place, slide 7 shows the mean score out of 100 for every complete model in two ranked columns (scripts have no score, so the first-come script's profit share is in the footnote), slide 8 shows one zeroed run, one high-profit low-score model and the gate counts, slide 9 shows the scored-run count, slide 5's small print adds the 36-task baselines, and the Round 1 appendix slides are labelled as the earlier single-book round.

## Check the bars

`python3 presentation/check_bars.py` opens the deck at 1920x1080 and 1280x720, shows every slide fully built, and measures each bar against the number printed beside it (rendered width divided by track width, on one linear scale from zero per chart). It fails if any bar is off by more than 0.5% of its track. It needs Playwright for Python. Run it after `refresh.py`.

## What is real and what is a placeholder

Real, generated from the repo: `data/baselines.json`, `data/replay.json` (the slide shows nine of the 33 actions, listed as `STORY` at the top of `js/app.js`) and `data/story.json`.

Typed in by hand, from repo documents: the speaker notes and `SCRIPT.md` (the fuzz count is quoted from `submission/WRITEUP.md`, the judge agreement from `grader/README.md`), the one-word gate names and the short forged-run descriptions.

From `charts/round-1-rescored.json` and `charts/findings.md`: every model number (`data/results.json`). `data/team.js` holds the team's names and is edited by hand: `refresh.py` never writes it.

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
