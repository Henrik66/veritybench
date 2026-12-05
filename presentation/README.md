# Verity Bench presentation

A static, offline slideshow the team presents from. Fourteen slides (twelve plus two appendix slides) on a fixed 1920x1080 stage that scales to the window. No build step, no framework, no network requests.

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

Slides 2, 5, 6, 9 and 10 have one build step: the first press reveals the second half of the slide. The replay starts by itself when its slide is first shown and takes about 40 seconds.

Speaker notes are in `NOTES.md`, one paragraph per slide. The same text sits in each slide's `<p class="note">` in `index.html`, which is what the `n` key shows. If you edit one, edit the other.

## What is real and what is a placeholder

Real, generated from the repo by `build_data.py`:

- `data/baselines.json`: best achievable profit (oracle) and the scripted baselines for every evaluation book, from `scenarios/_baselines/run_baselines.py --json`.
- `data/replay.json`: `scenarios/capacity-shortage-02/reference_trace.json` replayed through the simulator. Buyer answers, outcomes, stock and profit are the simulator's output. The slide shows nine of the 33 actions (the list is `STORY` at the top of `js/app.js`).
- `data/story.json`: the greedy trap and the paired variants (computed from the scenario files and the oracle), the three other worlds, the practice transcript lines, and the grader fixtures from `evaluation-fixtures/runs/*/expected.json`.

Typed in by hand, from repo documents:

- The speaker notes. The differential fuzz counts in the grader note are quoted from the grader entry in `LEDGER.md`.
- The one-word gate names and the short forged-run descriptions, which follow `grader/README.md`.

Placeholder:

- `data/results.json` holds no model results. Slide 11 says "awaiting runs" until it does.
- `data/team.js` holds "Team member 1" to "Team member 3". Edit the file by hand.

## Refresh the data

```sh
python3 presentation/build_data.py
```

This reruns the baseline script, replays the reference trace and rewrites the files in `presentation/data/`. Run it again after any scenario changes. It writes nowhere else.

## Drop in real results

```sh
python3 submission/results.py run-output/outcome_only run-output/reason --out submission/results
python3 presentation/build_data.py --results submission/results/results.json
```

That copies the file to `presentation/data/results.json`, marks it final and rebuilds `data/results.js`. Slide 11 then shows one bar per condition (mean share of best profit) beside the first-come baseline and the best plan, the headline becomes the reason minus outcome-only difference, and the speaker note lists runs, valid runs, the interval and the sign test.

If you edit `data/results.json` by hand, run `python3 presentation/build_data.py --results-only` so the copy used from the file system stays in step. Over HTTP the page reads `results.json` directly on every load. To go back to the awaiting state, set `"status": "awaiting_runs"` and run the `--results-only` command.

## Files

```
index.html         slides and speaker notes
NOTES.md           speaker notes, readable
css/style.css      all styles, in stage pixels
js/app.js          stage scaling, navigation, builds, replay, charts
build_data.py      regenerates the data files
data/*.json        data, readable
data/data.js       the same data as a script, so the page works from file://
data/results.js    results.json as a script, for the same reason
data/team.js       team names, edit by hand
```

## Fonts

System fonts only. If Elms Sans is installed on the presenting machine it is used, otherwise Avenir Next or the system sans. Nothing is downloaded.
