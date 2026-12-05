# Demo video pipeline

One command turns a recording of the three of you reading the script into the final video: the animated deck full frame, your camera as a small inset, your voices as the sound.

```
python3 presentation/video/build_video.py --preview    # 1 minute draft, check timing
python3 presentation/video/build_video.py              # full render, about 4 minutes
```

Output: `presentation/video/out/veritybench-demo.mp4` (1920x1080, 30 fps, H.264, AAC, faststart). The draft is `out/veritybench-preview.mp4` (960x540, 15 fps, one still per cue, no animation).

The script fails if the result is longer than 120.0 s and warns loudly well before that. It never cuts speech.

## 1. Record (primary: one camera take)

- Phone on a tripod or propped against something solid. Landscape. All three of you in frame.
- Quiet room, phone within about a metre and a half of everyone. Close the door, no fans.
- One continuous take, in order: Arsh, Henrik, Pranav. Do not stop between speakers.
- Pause one full second between beats (the blank lines in the script) and at each handover. Do not pause that long inside a beat. The pauses are how the slides find their places.
- Do not rush. Aim for 1:45 to 1:50 of speech. No clap is needed at the start. Dead air at the start and end is trimmed for you.
- If someone stumbles badly, start the whole take again. It is two minutes.
- From a phone: AirDrop the video to the Mac and save it as `presentation/video/audio/take.mov` (`take.mp4` or `take.m4v` also work).
- From Photo Booth on this Mac: switch to video mode, record, then drag the clip out of the strip to the Desktop (or right click, Export). Leave it where it is and pass the path:

```
python3 presentation/video/build_video.py --take ~/Desktop/"Movie on 12-5-26 at 4.50 PM.mov" --hflip --preview
python3 presentation/video/build_video.py --take ~/Desktop/"Movie on 12-5-26 at 4.50 PM.mov" --hflip
```

The final video was built with:

```
python3 presentation/video/build_video.py --take "/Users/arsh/Downloads/final recording.mov" --hflip --hold 1.5 --crop 0:170:1620:720 --pip-width 560
```

`--take` accepts any path on disk and wins over a file in `audio/`. A mirrored webcam picture is fine. 720p or 1080p webcam footage, and iPhone footage in HEVC, 4K, 60 fps or with rotation metadata, all work. Everything is converted to a constant 30 fps.

## 2. Build

The deck must be served at http://127.0.0.1:8791. If it is not, the script starts a server itself for the run.

1. Run the `--preview` command. Read the beat table it prints: eight beats, each with a start time and its first words. Play the draft and check that each slide arrives when its beat starts.
2. If a slide or build is early or late, nudge it in `cues.json` (below) and run the preview again.
3. Run the full command. It records the deck in real time, so it takes the length of the video plus about a minute.

Useful options:

| Option | What it does |
| --- | --- |
| `--take PATH` | use this file as the camera take |
| `--trim-start S`, `--trim-end S` | cut S seconds of the take before anything else (false starts, chatter) |
| `--speed auto` | if the take runs past 119.5 s, speed sound and camera up just enough (at most 1.08). `--speed 1.04x` sets it by hand. The factor is printed |
| `--crop x:y:w:h` | part of the camera picture to show in the inset, in pixels, for framing three people. The inset takes the shape of the crop. Without it the centre is cropped to 16:9 |
| `--hflip` | flip the camera picture left to right (Photo Booth mirrors it) |
| `--no-transcript` | skip the local transcript and place cues from pauses and word counts only |
| `--pip-corner br\|bl\|tr\|tl` | preferred corner for the inset (default bottom right) |
| `--pip-width N` | largest inset width in pixels (default 400). It is shrunk in steps of 40 until every slide has a free corner |
| `--silence-db N` | pause threshold, default -32. Try -26 in a noisy room if beats fall back to word counts |
| `--hold S` | seconds kept after the last word (default 2.0, shortened if the limit is near) |

The inset is a rounded 16:9 box with a thin border and shadow, 32 px from the edges. Before recording, the script looks at every main-path slide with all its builds shown and, where the preferred corner has content under it, moves the inset to a free corner for that slide. It prints which slides it moved. With the deck as of this writing and the default corner: slide 2 goes bottom left, slides 5, 6 and 7 go top right, everything else stays bottom right. This is rechecked on every run, so it follows any change to the slides.

## 3. Nudge a cue with cues.json

The script writes `out/timeline.json` every run: the beat times it found and one line per cue. To move a cue, create `presentation/video/cues.json` next to this file:

```
{
  "build:range": "+0.6",
  "slide:close": 104.2,
  "replay:6": "-0.4"
}
```

A number pins the cue to that second of the video. A string starting with + or - moves it relative to the automatic time. Cue names are the ones printed in the timeline: `slide:gap`, `build:gap`, `slide:world`, `slide:replay`, `replay:1` to `replay:6`, `slide:range`, `build:range`, `slide:grader`, `build:grader`, `slide:results`, `slide:wrong`, `build:wrong:1`, `build:wrong:2`, `slide:rigor`, `terminal`, `slide:close`. Cues must stay in that order. Delete the file to go back to automatic.

## 4. How the timing works

- Sound: taken from the take, lightly loudness-normalised, with mild noise reduction. No gaps are added, so the inset and the voice stay in sync.
- Transcript first: if `mlx_whisper` is installed, the take is transcribed on this Mac (nothing is uploaded) with word timestamps. The read is taken to start at the last time the opening line is said and to end at the closing line, so false starts and chatter are trimmed. The script is matched to the spoken words loosely, and every cue is set from the time its phrase was spoken. The transcript, the differences from the script and the cue table are printed. Any cue whose phrase is not found falls back to the pause method below.
- Beats without a transcript: ffmpeg `silencedetect` lists every pause. The script picks seven of them as beat boundaries, favouring long pauses that also cut the speech into beats whose lengths match the word counts of the script. A stumble in the middle of a beat does not win over a normal pause in the right place. If there are too few pauses it falls back to word counts alone and says so loudly.
- Inside a beat, cues are placed by word position and then snapped to the nearest pause when they start a sentence.
- If the wording of the script changes, edit `SPEAKERS` at the top of `build_video.py` to match, so the word counts are right. If a cue's phrase disappears the script warns and places that cue by a stored share of the beat.
- The terminal clip is `terminal.html`, a fixed animation that types `make verify` and shows the real output saved in `verify_output.txt` (captured from a real run, 25 s). It shows a "wait cut" caption because the wait is skipped.

## 5. Check the result

- Play `out/veritybench-demo.mp4` from start to end with sound.
- The script prints duration, size and the stream formats. Duration must be under 120 s.
- It also prints how late any cue fired (should be a few ms) and warns if the deck did not end on the close slide or the replay did not reach step 6 of 6 ($41,380).
- Things to look at: each slide arrives with its beat, the replay ends on the final profit, the inset never covers text, the last frames are the close slide, lips match sound.

## 5b. Captions (optional)

```
python3 presentation/video/captions.py --offset 27.97
```

Writes `out/veritybench-demo-captioned.mp4` and `out/veritybench-demo.srt` and leaves `out/veritybench-demo.mp4` alone. `--offset` is the second of the take where the video starts (the build prints it on its "trim:" line). The caption text is the `CAPTIONS` list at the top of `captions.py`; the timing comes from the transcript the build left in `out/work/tx/`. Captions over slides 5 and 7 are kept to one line because those slides have content near the bottom.

## 6. Upload

- YouTube: Create, Upload video, pick the mp4, "No, it's not made for kids", Visibility: Unlisted, Save. Copy the link.
- Or Google Drive: upload the mp4, Share, General access: Anyone with the link, Viewer. Copy the link. Wait until Drive finishes processing so it plays in the browser.
- Open the link in a private window (not signed in) and confirm it plays with sound before pasting it into the submission form.

## Fallback: three audio files, no camera

If the camera take fails, record one audio file per speaker (QuickTime Player, File, New Audio Recording, or Voice Memos then share to a file). Quiet room, one second of pause between beats, do not rush. Save them as `presentation/video/audio/arsh.m4a`, `henrik.m4a`, `pranav.m4a` (mp3 or wav also work) and make sure there is no `take.*` file in that folder. The same command then builds a video with no inset. In this mode the pauses between beats are shortened to 0.5 s and a 0.4 s gap is put between speakers.

## Testing without the humans

```
python3 presentation/video/make_placeholder_audio.py
python3 presentation/video/build_video.py --take presentation/video/out/placeholder-take/take.mov --name placeholder-take-demo.mp4
python3 presentation/video/build_video.py --audio-dir presentation/video/out/placeholder-audio --name placeholder-demo.mp4
```

The first line makes three `say` voices and one synthetic camera take (test pattern picture). Nothing in `audio/` is touched.

## Files

- `build_video.py`: the pipeline.
- `terminal.html`, `verify_output.txt`: the terminal clip.
- `make_placeholder_audio.py`: stand-in voices and take for testing.
- `cues.json`: optional, yours.
- `audio/`: your recordings (not committed). `out/`: everything the script writes (not committed).
