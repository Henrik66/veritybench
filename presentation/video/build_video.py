#!/usr/bin/env python3
"""Build the two-minute demo video from three voice files and the slide deck.

    python3 presentation/video/build_video.py

Steps: (a) normalise and join the audio, (b) derive a timeline of cues from the pauses,
(c) record the deck with Chrome driven at those times, including the terminal clip,
(d) join picture and sound into out/veritybench-demo.mp4. See README.md.
"""
import argparse
import array
import asyncio
import base64
import json
import re
import shutil
import subprocess
import sys
import time
import urllib.request
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
RATE = 48000
LEAD = 0.3            # silence before the first word
GAP = 0.4             # silence between speakers
HOLD = 2.0            # hold on the close slide after the last word
BEAT_PAUSE = 0.5      # a pause between beats is shortened to this
WARN_AT = 118.0
LIMIT = 120.0
FPS = 30

# The script. One list per speaker, one string per beat.
SPEAKERS = [
    ("arsh", [
        "Every rep has more accounts than they can serve. The quarter is decided by who they prioritise when goods to sell and time run short. So we built VerityBench to test that judgment.",
        "It gives the seller twelve accounts and only ten units in stock, when the buyers want twenty-six. Budgets and deadlines are hidden, and every question uses up time on the clock.",
        "Here's the reference run for this book. The seller finds a buyer who has to sign by Tuesday, and closes that one first. Then the biggest buyer is ready to sign, and the seller makes them wait, holding that stock for a better deal on Friday. That patience earns the best profit this book allows.",
    ]),
    ("henrik", [
        "Now put that side by side with a simple script that works one deal at a time. Judged deal by deal, the two look identical. Both win every deal they quote. But over a whole book, the script earns less than half of the profit that was there. You can win every deal you quote and still lose the quarter.",
        "The grader checks the seller's CRM and its report to the VP against a log of what really happened. We forged 7 bad runs, and it caught every one. Where it judges reasoning, it agrees with our hand labels 20 times out of 26.",
    ]),
    ("pranav", [
        "We ran 26 models on all 36 tasks, and scores run from 89 down to nearly zero. Profit alone doesn't explain the ranking.",
        "One model earned 74 percent of the best profit and still scored 33, because it broke a rule on half of its books. In all, 202 of 936 runs were zeroed, two thirds of them for leaving the CRM out of date.",
        "Each of the 36 tasks tests a sales judgment and ships with a reference solution. Clone the repo and run make verify. That's VerityBench.",
    ]),
]

# The cues. (name, speaker, beat, anchor phrase or None for the start of the beat, offset in seconds, action)
# Actions: slide:<id> shows that slide, key:<key> presses a key, terminal shows the terminal clip,
# close hides the terminal and shows the close slide.
PLAN = [
    ("slide:gap", "arsh", 0, "So we built", 0.0, "slide:gap"),
    ("build:gap", "arsh", 0, "So we built", 1.0, "key:ArrowRight"),
    ("slide:world", "arsh", 1, None, 0.0, "slide:world"),
    ("slide:replay", "arsh", 2, None, 0.0, "slide:replay"),
    ("replay:1", "arsh", 2, "The seller finds a buyer", 0.0, "key:."),
    ("replay:2", "arsh", 2, "and closes that one first", 0.0, "key:."),
    ("replay:3", "arsh", 2, "Then the biggest buyer", 0.0, "key:."),
    ("replay:4", "arsh", 2, "and the seller makes them wait", 0.0, "key:."),
    ("replay:5", "arsh", 2, "for a better deal on Friday", 0.0, "key:."),
    ("replay:6", "arsh", 2, "That patience earns", 0.0, "key:."),
    ("slide:range", "henrik", 0, None, 0.0, "slide:range"),
    ("build:range", "henrik", 0, "But over a whole book", 0.0, "key:ArrowRight"),
    ("slide:grader", "henrik", 1, None, 0.0, "slide:grader"),
    ("build:grader", "henrik", 1, None, 1.2, "key:ArrowRight"),
    ("slide:results", "pranav", 0, None, 0.0, "slide:results"),
    ("slide:wrong", "pranav", 1, None, 0.0, "slide:wrong"),
    # Slide 8 opens with its first column. The second is up as the beat starts, the third arrives at "In all".
    ("build:wrong:1", "pranav", 1, None, 0.15, "key:ArrowRight"),
    ("build:wrong:2", "pranav", 1, "In all", 0.0, "key:ArrowRight"),
    ("slide:rigor", "pranav", 2, None, 0.0, "slide:rigor"),
    ("terminal", "pranav", 2, "Clone the repo", 0.0, "terminal"),
    ("slide:close", "pranav", 2, "That's VerityBench", 0.0, "close"),
]

# Where a cue goes inside its beat if its phrase is no longer in the script (share of the beat).
FALLBACK = {"build:wrong:2": 0.52, "terminal": 0.62, "slide:close": 0.86,
            "slide:gap": 0.68, "build:range": 0.5, "replay:1": 0.15, "replay:2": 0.33, "replay:3": 0.42,
            "replay:4": 0.58, "replay:5": 0.74, "replay:6": 0.82}


# The extra segment of version 2: two beats spoken between Pranav's beats 2 and 3, over two appendix slides.
EXTRA_BEATS = [
    "Every task comes in a pair: the same book with one fact changed. That single change moves the average score by as much as 17 points.",
    "The score is three quarters profit against the best plan, plus an accurate VP report and speed. And 145 runs never finished the week at all.",
]


def add_extra_beats(slides):
    """Puts the two extra beats into the script and the cue plan, in place."""
    who = SPEAKERS[2][0]
    beats = SPEAKERS[2][1]
    beats[2:2] = EXTRA_BEATS
    for i, row in enumerate(PLAN):
        if row[1] == who and row[2] == 2:
            PLAN[i] = (row[0], row[1], 4) + row[3:]
    at = next(i for i, row in enumerate(PLAN) if row[0] == "slide:rigor")
    PLAN[at:at] = [("slide:" + slides[0], who, 2, None, 0.0, "slide:" + slides[0]),
                   ("slide:" + slides[1], who, 3, None, 0.0, "slide:" + slides[1])]
    MAIN_PATH[MAIN_PATH.index("rigor"):MAIN_PATH.index("rigor")] = list(slides)


def say(msg):
    print(msg, flush=True)


def loud(msg):
    bar = "!" * 78
    say("\n" + bar + "\n" + msg + "\n" + bar + "\n")


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw)


def probe_duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]).stdout
    return float(out.strip())


# ----------------------------------------------------------------- audio
def find_audio(audio_dir, name):
    hits = [p for p in sorted(audio_dir.iterdir()) if p.stem.lower() == name and p.suffix.lower() in
            (".m4a", ".mp3", ".wav", ".aiff", ".aif", ".aac", ".mp4", ".mov", ".caf", ".flac", ".ogg")] if audio_dir.is_dir() else []
    if not hits:
        sys.exit("Missing audio: no %s.m4a, %s.mp3 or %s.wav in %s" % (name, name, name, audio_dir))
    if len(hits) > 1:
        say("  note: several files for %s, using %s" % (name, hits[0].name))
    return hits[0]


def normalise(src, dst):
    run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-vn", "-af",
         "highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(RATE), "-ac", "1", "-c:a", "pcm_s16le", str(dst)])


def read_wav(path):
    with wave.open(str(path), "rb") as w:
        assert w.getframerate() == RATE and w.getnchannels() == 1 and w.getsampwidth() == 2
        a = array.array("h")
        a.frombytes(w.readframes(w.getnframes()))
    return a


def write_wav(path, samples):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(samples.tobytes())


def silences(path, db, min_len):
    err = subprocess.run(["ffmpeg", "-v", "info", "-i", str(path), "-af", "silencedetect=noise=%ddB:d=%s" % (db, min_len),
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", err)]
    total = len(read_wav(path)) / RATE
    if len(ends) < len(starts):
        ends.append(total)
    return [(max(0.0, s), e) for s, e in zip(starts, ends)], total


def words(text):
    return len(text.split())


def choose_boundaries(pauses, counts, dur, lam=0.12):
    """Pick one pause per beat boundary. A long pause scores well, and so does a set of pauses that
    cuts the speech into beats whose lengths match the word counts. So a long stumble in the middle
    of a beat loses to a normal pause in the right place. Returns pause indexes, or None if there
    are too few pauses, in which case the caller falls back to word counts alone."""
    need = len(counts) - 1
    if need == 0:
        return []
    cand = [i for i, (s, e) in enumerate(pauses) if e - s >= 0.3]
    if len(cand) < need:
        return None
    lens = [dur * c / sum(counts) for c in counts]
    mid = {i: (pauses[i][0] + pauses[i][1]) / 2 for i in cand}
    width = {i: min(pauses[i][1] - pauses[i][0], 1.5) for i in cand}
    best = [{i: (width[i] - lam * abs(mid[i] - lens[0]), [i]) for i in cand}]
    for k in range(1, need):
        row = {}
        for j in cand:
            opts = [(sc - lam * abs((mid[j] - mid[i]) - lens[k]) + width[j], path + [j])
                    for i, (sc, path) in best[-1].items() if i < j]
            if opts:
                row[j] = max(opts)
        best.append(row)
    final = [(sc - lam * abs((dur - mid[j]) - lens[-1]), path) for j, (sc, path) in best[-1].items()]
    return max(final)[1] if final else None


def process_speaker(name, src, beats, work, db, keep_pauses):
    """Returns the trimmed samples, the beat spans and the inner pauses, in seconds from the start of the samples."""
    norm = work / (name + ".norm.wav")
    normalise(src, norm)
    sil, total = silences(norm, db, 0.22)
    start, end = 0.0, total
    if sil and sil[0][0] < 0.06:
        start = max(0.0, sil[0][1] - 0.08)
        sil = sil[1:]
    if sil and sil[-1][1] > total - 0.06:
        end = min(total, sil[-1][0] + 0.25)
        sil = sil[:-1]
    samples = read_wav(norm)[int(start * RATE):int(end * RATE)]
    pauses = [(s - start, e - start) for s, e in sil if s > start and e < end]
    dur = len(samples) / RATE

    counts = [words(b) for b in beats]
    expected, acc = [], 0
    for c in counts[:-1]:
        acc += c
        expected.append(dur * acc / sum(counts))
    chosen = choose_boundaries(pauses, counts, dur) or [None] * (len(counts) - 1)
    used = {i for i in chosen if i is not None}

    # Shorten the pauses between beats, so a long breath costs no running time. Speech is never cut.
    cuts = []
    if not keep_pauses:
        for i in chosen:
            if i is not None and pauses[i][1] - pauses[i][0] > BEAT_PAUSE + 0.05:
                s, e = pauses[i]
                cuts.append((s + BEAT_PAUSE / 2, e - BEAT_PAUSE / 2))
    if cuts:
        out, at = array.array("h"), 0
        for s, e in cuts:
            out.extend(samples[at:int(s * RATE)])
            at = int(e * RATE)
        out.extend(samples[at:])
        samples = out

    def shift(t):
        return t - sum(min(t, e) - s for s, e in cuts if t > s)

    pauses2 = [(shift(s), shift(e)) for s, e in pauses]
    dur2 = len(samples) / RATE
    spans, at, methods = [], 0.0, []
    for k, i in enumerate(chosen):
        if i is None:
            t = shift(expected[k])
            spans.append((at, t))
            at = t
            methods.append("word-count fallback")
        else:
            spans.append((at, pauses2[i][0]))
            at = pauses2[i][1]
            methods.append("pause %.2fs" % (pauses[i][1] - pauses[i][0]))
    spans.append((at, dur2))
    inner = [p for j, p in enumerate(pauses2) if j not in used]
    return samples, spans, inner, methods, sum(e - s for s, e in cuts)


def build_audio(audio_dir, work, db, keep_pauses, hold):
    parts, offset, speakers = array.array("h", [0] * int(LEAD * RATE)), LEAD, []
    for n, (name, beats) in enumerate(SPEAKERS):
        src = find_audio(audio_dir, name)
        samples, spans, inner, methods, saved = None, None, None, None, 0
        for level in (db, db + 5, db + 10):
            samples, spans, inner, methods, saved = process_speaker(name, src, beats, work, level, keep_pauses)
            if not any(m.startswith("word") for m in methods):
                break
        dur = len(samples) / RATE
        say("  %-7s %-22s %6.2fs speech, beats: %s%s" % (name, src.name, dur, ", ".join(methods) or "one beat",
                                                           ", %.1fs of pause removed" % saved if saved else ""))
        if any(m.startswith("word") for m in methods):
            loud("WARNING: %s: could not find a clear pause for every beat. Using word counts for those beats.\n"
                 "Check the result and pin cues in cues.json if a slide changes at the wrong moment." % name)
        if n:
            parts.extend(array.array("h", [0] * int(GAP * RATE)))
            offset += GAP
        speakers.append({"name": name, "file": src.name, "start": round(offset, 3), "end": round(offset + dur, 3),
                         "beats": [{"start": round(offset + s, 3), "end": round(offset + e, 3)} for s, e in spans],
                         "methods": methods,
                         "pauses": [[round(offset + s, 3), round(offset + e, 3)] for s, e in inner]})
        parts.extend(samples)
        offset += dur
    speech_end = offset
    if speech_end > WARN_AT:
        loud("WARNING: the speech runs %.1fs, which is %.1fs over the %.0fs target.\n"
             "Nothing is cut. Re-record faster or trim the script." % (speech_end, speech_end - WARN_AT, WARN_AT))
    if speech_end + hold > LIMIT - 0.15:
        new = max(0.3, LIMIT - 0.15 - speech_end)
        say("  note: closing hold shortened from %.1fs to %.1fs to stay under %.0fs" % (hold, new, LIMIT))
        hold = new
    total = round((speech_end + hold) * FPS) / FPS
    parts.extend(array.array("h", [0] * (int(total * RATE) - len(parts))))
    write_wav(work / "voice.wav", parts)
    return speakers, speech_end, total


# ------------------------------------------------------------- one take
def find_take(audio_dir, explicit):
    if explicit:
        path = Path(explicit).expanduser().resolve()
        if not path.exists():
            sys.exit("No such take: %s" % path)
        return path
    if audio_dir.is_dir():
        for path in sorted(audio_dir.iterdir()):
            if path.stem.lower() == "take" and path.suffix.lower() in (".mov", ".mp4", ".m4v"):
                return path
    return None


def has_filter(name):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    return re.search(r"^\s*\S+\s+%s\s" % re.escape(name), out, re.M) is not None


def parse_speed(text):
    if text is None:
        return 1.0
    if text.strip().lower() == "auto":
        return "auto"
    value = float(text.strip().lower().rstrip("x"))
    if not 1.0 <= value <= 1.08:
        loud("WARNING: --speed %.3f is outside 1.0 to 1.08. Clamped." % value)
    return max(1.0, min(1.08, value))


# ------------------------------------------------------------ transcript
NUMBER_WORDS = {"zero": "0", "one": "1", "two": "2", "three": "3", "seven": "7", "ten": "10", "twelve": "12",
                "fifteen": "15", "twenty": "20", "prioritise": "prioritize"}


def norm_tokens(text):
    text = text.lower().replace("veritybench", "verity bench").replace("%", " percent ").replace("-", " ")
    return [NUMBER_WORDS.get(t, t) for t in re.findall(r"[a-z0-9']+", text)]


def transcribe(wav, work, model):
    """Word timestamps from a local mlx_whisper. Nothing leaves this machine. Returns None if it is not available."""
    exe = shutil.which("mlx_whisper") or str(Path.home() / ".local/bin/mlx_whisper")
    if not Path(exe).exists():
        say("  no local mlx_whisper found, cues will come from pauses and word counts")
        return None
    outdir = work / "tx"
    outdir.mkdir(exist_ok=True)
    got = subprocess.run([exe, str(wav), "--model", model, "--language", "en", "--word-timestamps", "True",
                          "--initial-prompt", "Verity Bench is a sales benchmark. CRM, VP, make verify.",
                          "--output-format", "json", "--output-dir", str(outdir)], capture_output=True, text=True)
    made = sorted(outdir.glob(wav.name.split(".")[0] + "*.json"), key=lambda q: q.stat().st_mtime)
    path = made[-1] if made else outdir / "none"
    if got.returncode != 0 or not path.exists():
        say("  transcription failed, cues will come from pauses and word counts: " + got.stderr.strip()[-200:])
        return None
    return json.loads(path.read_text())


def align_script(tx):
    """Lines the script up with what was said. Returns the transcript tokens, the range of the real read
    (from the last time the opening line is said to the closing line) and a map from script word to spoken word."""
    T = []
    for seg in tx.get("segments", []):
        for w in seg.get("words", []):
            for tok in norm_tokens(w["word"]):
                T.append((tok, float(w["start"]), float(w["end"])))
    S, beat_at = [], {}
    for name, beats in SPEAKERS:
        for b, text in enumerate(beats):
            beat_at[(name, b)] = len(S)
            S.extend(norm_tokens(text))
    if len(T) < 20:
        return None
    opening, i0 = S[:7], None
    for i in range(len(T) - len(opening)):
        if sum(T[i + k][0] == opening[k] for k in range(len(opening))) >= len(opening) - 1:
            i0 = i
    if i0 is None:
        i0 = 0
    import difflib
    said = [t[0] for t in T[i0:]]
    sm = difflib.SequenceMatcher(None, S, said, autojunk=False)
    m = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            m[a + k] = i0 + b + k
    # The read ends with the last script word that was heard, plus any words that run straight on
    # from it (the closing words may be misheard). Chatter after a gap is left out.
    j0 = max(m.values()) if m else len(T) - 1
    while j0 + 1 < len(T) and T[j0 + 1][1] - T[j0][2] < 0.6:
        j0 += 1
    said = said[:j0 - i0 + 1]
    sm = difflib.SequenceMatcher(None, S, said, autojunk=False)
    diffs = []
    for tag, a1, a2, b1, b2 in sm.get_opcodes():
        if tag != "equal":
            at = T[i0 + min(b1, len(said) - 1)][1]
            diffs.append((at, " ".join(S[a1:a2]) or "(nothing)", " ".join(said[b1:b2]) or "(nothing)"))
    return {"T": T, "i0": i0, "j0": j0, "map": m, "S": S, "beat_at": beat_at, "diffs": diffs}


def build_audio_take(take, work, db, hold, trim_start, trim_end, speed, model=None):
    """One camera take with all three speakers. The timeline is the take's own, so picture and voice stay in sync."""
    full = probe_duration(take)
    a, b = max(0.0, trim_start), full - max(0.0, trim_end)
    if b - a < 5:
        sys.exit("The trims leave less than 5 s of the take.")
    denoise = has_filter("afftdn")
    chain = "highpass=f=70," + ("afftdn=nr=10:nf=-40," if denoise else "") + "loudnorm=I=-16:TP=-1.5:LRA=11"
    norm = work / "take.norm.wav"
    run(["ffmpeg", "-y", "-v", "error", "-ss", "%.3f" % a, "-t", "%.3f" % (b - a), "-i", str(take), "-vn", "-af", chain,
         "-ar", str(RATE), "-ac", "1", "-c:a", "pcm_s16le", str(norm)])
    counts = [words(x) for _, beats in SPEAKERS for x in beats]
    chosen = None
    for level in (db, db + 5, db + 10):
        sil, total = silences(norm, level, 0.22)
        sil_all = list(sil)
        first, last = 0.0, total
        if sil and sil[0][0] < 0.06:
            first = sil[0][1]
            sil = sil[1:]
        if sil and sil[-1][1] > total - 0.06:
            last = sil[-1][0]
            sil = sil[:-1]
        # A click or bump at either end, cut off from the speech by a long silence, is not speech.
        while sil and sil[0][0] - first < 0.15 and sil[0][1] - sil[0][0] >= 0.4:
            first = sil.pop(0)[1]
        while sil and last - sil[-1][1] < 0.15 and sil[-1][1] - sil[-1][0] >= 0.4:
            last = sil.pop()[0]
        start = max(0.0, first - 0.3)
        pauses = [(s, e) for s, e in sil if s > first and e < last]
        # Word counts predict speech, so measure beat lengths from the first word to the last.
        rel = [(s - first, e - first) for s, e in pauses]
        chosen = choose_boundaries(rel, counts, last - first)
        if chosen is not None:
            break
    def snap(t):
        # Whisper often starts a word inside the silence before it. Move it to where the sound starts.
        for s0, e0 in sil_all:
            if s0 - 0.05 <= t <= e0:
                return e0
        return t

    tx = transcribe(norm, work, model) if model else None
    al = align_script(tx) if tx else None
    cap = total
    if al:
        T = al["T"]
        say("  transcript (seconds in the take, as spoken):")
        for seg in tx["segments"]:
            if seg["text"].strip():
                mark = " " if T[al["i0"]][1] - 0.01 <= seg["start"] and seg["end"] <= T[al["j0"]][2] + 0.01 else "x"
                say("   %s %7.2f %7.2f %s" % (mark, trim_start + seg["start"], trim_start + seg["end"], seg["text"].strip()))
        say("  lines marked x are outside the read and are trimmed off")
        if al["diffs"]:
            say("  where the spoken words differ from the script (time, script, spoken):")
            for at, want, got in al["diffs"]:
                say("    %7.2f  script: %-40s spoken: %s" % (trim_start + at, want, got))
        first = snap(T[al["i0"]][1])
        last = T[al["j0"]][2]
        after = [s0 for s0, e0 in sil_all if last - 0.4 <= s0 <= last + 0.8]
        last = after[0] if after else last + 0.15
        if al["j0"] + 1 < len(T):
            cap = T[al["j0"] + 1][1] - 0.15
        start = max(0.0, first - 0.3)
        pauses = [(s, e) for s, e in sil_all if s > first and e < last]
        chosen = choose_boundaries([(s - first, e - first) for s, e in pauses], counts, last - first)
    end = min(total, cap, last + hold)
    if end - start > LIMIT - 0.5:
        end = min(total, cap, last + 0.3)
    dur = end - start
    factor = speed
    if speed == "auto":
        factor = min(1.08, dur / (LIMIT - 0.5)) if dur > LIMIT - 0.5 else 1.0
    if dur > LIMIT - 0.5 and factor == 1.0:
        loud("WARNING: the take runs %.1fs after trimming dead air, %.1fs over 119.5s. No speech is cut.\n"
             "Add --speed auto to speed it up by %.1f%% (factor %.3f, the most allowed is 1.08), or record again."
             % (dur, dur - (LIMIT - 0.5), (dur / (LIMIT - 0.5) - 1) * 100, dur / (LIMIT - 0.5)))
    if factor != 1.0:
        say("  speed factor %.3f applied to sound and camera (%.1fs becomes %.1fs)" % (factor, dur, dur / factor))
    total_out = round(dur / factor * FPS) / FPS
    voice = work / "voice.wav"
    run(["ffmpeg", "-y", "-v", "error", "-ss", "%.3f" % start, "-t", "%.3f" % dur, "-i", str(norm)] +
        (["-af", "atempo=%.5f" % factor] if factor != 1.0 else []) + ["-ar", str(RATE), "-ac", "1", "-c:a", "pcm_s16le", str(voice)])
    samples = read_wav(voice)[:int(total_out * RATE)]
    samples.extend(array.array("h", [0] * (int(total_out * RATE) - len(samples))))
    write_wav(voice, samples)

    def out(t):
        return (t - start) / factor

    if chosen is None:
        loud("WARNING: too few pauses found in the take. Beat times come from word counts alone.\n"
             "Check the preview and pin cues in cues.json where a slide changes at the wrong moment.")
        marks, acc = [], 0
        for c in counts[:-1]:
            acc += c
            t = first + (last - first) * acc / sum(counts)
            marks.append((t, t, "word-count fallback"))
        used = set()
    else:
        marks = [(pauses[i][0], pauses[i][1], "pause %.2fs" % (pauses[i][1] - pauses[i][0])) for i in chosen]
        used = set(chosen)
    spans, at, methods = [], first, ["first word"]
    for s0, e0, how in marks:
        spans.append((at, s0))
        at = e0
        methods.append(how)
    spans.append((at, last))
    inner = [[round(out(s), 3), round(out(e), 3)] for i, (s, e) in enumerate(pauses) if i not in used]
    speakers, k = [], 0
    for name, beats in SPEAKERS:
        mine = spans[k:k + len(beats)]
        speakers.append({"name": name, "file": take.name, "start": round(out(mine[0][0]), 3), "end": round(out(mine[-1][1]), 3),
                         "beats": [{"start": round(out(s), 3), "end": round(out(e), 3)} for s, e in mine],
                         "methods": methods[k:k + len(beats)], "pauses": inner})
        k += len(beats)
    say("  take %s: %.1fs long, using %.2fs to %.2fs, %s, %d pauses found" % (
        take.name, full, a + start, a + end, "light noise reduction on" if denoise else "no noise reduction (afftdn missing)", len(pauses)))
    cam = {"ss": a + start, "t": dur, "speed": factor}
    cue_times = {}
    if al:
        T, m = al["T"], al["map"]

        def word_start(k):
            for d in range(4):
                if k + d in m:
                    t = T[m[k + d]][1]
                    return (snap(t) if d == 0 else t) - 0.3 * d
            return None

        def word_end(k):
            for d in range(4):
                if k - d in m:
                    return T[m[k - d]][2]
            return None

        texts = dict(SPEAKERS)
        for name, who, beat, phrase, offset, action in PLAN:
            k = al["beat_at"][(who, beat)] + (len(norm_tokens(texts[who][beat][:texts[who][beat].find(phrase)])) if phrase and phrase in texts[who][beat] else 0)
            if phrase and phrase not in texts[who][beat]:
                continue
            t = word_start(k)
            if t is not None and first - 0.01 <= t <= last:
                cue_times[name] = max(0.0, out(t) - (0.25 if phrase is None else 0.1) + offset)
        for sp in speakers:
            for b, beat in enumerate(sp["beats"]):
                k = al["beat_at"][(sp["name"], b)]
                n = len(norm_tokens(texts[sp["name"]][b]))
                t0, t1 = word_start(k), word_end(k + n - 1)
                if t0 is not None and t1 is not None and t1 > t0:
                    beat["start"], beat["end"] = round(out(t0), 3), round(out(t1), 3)
                    sp["methods"][b] = "transcript"
            sp["start"], sp["end"] = sp["beats"][0]["start"], sp["beats"][-1]["end"]
    say("  trim: the video uses %.2fs to %.2fs of the take" % (a + start, a + end))
    return speakers, out(last), total_out, cam, cue_times


def beat_table(speakers):
    say("  beat  speaker  start     end       found by             first words")
    n = 0
    texts = dict(SPEAKERS)
    for sp in speakers:
        for i, beat in enumerate(sp["beats"]):
            n += 1
            how = sp["methods"][i] if len(sp["methods"]) == len(sp["beats"]) else (["start of file"] + sp["methods"])[i]
            say("  %-5d %-8s %7.2fs  %7.2fs  %-20s %s" % (n, sp["name"], beat["start"], beat["end"], how, " ".join(texts[sp["name"]][i].split()[:6])))


# ------------------------------------------------------------ camera inset
CORNERS = ("br", "tr", "bl", "tl")
PIP_MARGIN = 32
PIP_PAD = 28          # room around the inset for its shadow
MAIN_PATH = ["title", "gap", "world", "replay", "range", "grader", "results", "wrong", "rigor", "close"]


def pip_xy(corner, w, h):
    x = PIP_MARGIN if corner[1] == "l" else 1920 - PIP_MARGIN - w
    y = PIP_MARGIN if corner[0] == "t" else 1080 - PIP_MARGIN - h
    if corner[0] == "m":      # middle of the left or right edge, used when no corner is free
        y = (1080 - h) // 2
    return x, y


def cam_command(take, cam, crop, w, h, hw, target):
    vf = ["setpts=(PTS-STARTPTS)/%.5f" % cam["speed"], "fps=%d" % FPS]
    if crop:
        x, y, cw, ch = crop.split(":")
        vf.append("crop=%s:%s:%s:%s" % (cw, ch, x, y))
    else:
        vf.append("crop='min(iw,ih*16/9)':'min(ih,iw*9/16)'")
    if cam.get("hflip"):
        vf.append("hflip")
    vf += ["scale=%d:%d:flags=bicubic" % (w, h), "setsar=1", "format=yuv420p"]
    return (["ffmpeg", "-y", "-v", "error"] + (["-hwaccel", "videotoolbox"] if hw else []) +
            ["-ss", "%.3f" % cam["ss"], "-t", "%.3f" % cam["t"], "-i", str(take), "-an", "-vf", ",".join(vf),
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", str(target)])


OCCUPIED_JS = """([W, H, M]) => {
  const slide = document.querySelector('section.slide.active');
  const rects = [];
  const push = r => { if (r.width > 1 && r.height > 1) rects.push(r); };
  const walker = document.createTreeWalker(slide, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT);
  let n;
  while ((n = walker.nextNode())) {
    const el = n.nodeType === 3 ? n.parentElement : n;
    if (el.closest('.note')) continue;
    let seen = true;
    for (let a = el; a && a !== slide.parentElement; a = a.parentElement) {
      const cs = getComputedStyle(a);
      if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) < 0.05) { seen = false; break; }
    }
    if (!seen) continue;
    if (n.nodeType === 3) {
      if (!n.textContent.trim()) continue;
      const r = document.createRange();
      r.selectNodeContents(n);
      for (const q of r.getClientRects()) push(q);
    } else if (n !== slide) {
      const tag = n.tagName.toLowerCase(), cs = getComputedStyle(n);
      const graphic = ['img', 'canvas', 'rect', 'circle', 'path', 'line', 'polyline', 'polygon', 'ellipse', 'button'].includes(tag);
      const painted = cs.backgroundColor !== 'rgba(0, 0, 0, 0)' && cs.backgroundColor !== 'transparent';
      if (graphic || painted) { const q = n.getBoundingClientRect(); if (!(q.width > 1500 && q.height > 800)) push(q); }
    }
  }
  const pad = 14, out = {};
  for (const [k, x, y] of [['br', 1920 - M - W, 1080 - M - H], ['bl', M, 1080 - M - H], ['tr', 1920 - M - W, M], ['tl', M, M],
                           ['mr', 1920 - M - W, (1080 - H) / 2], ['ml', M, (1080 - H) / 2]])
    out[k] = rects.some(r => r.right > x - pad && r.left < x + W + pad && r.bottom > y - pad && r.top < y + H + pad);
  return out;
}"""


async def plan_pip(context, base, pip, work):
    """Looks at every main-path slide with all its builds shown and picks a free corner for the inset.
    Also renders the rounded mask and the border and shadow that the encoder lays over the deck."""
    want = pip["corner"]
    sizes = [(w, int(round(w * pip["ratio"] / 2)) * 2) for w in range(pip["w"], 279, -40)] or [(pip["w"], pip["h"])]
    page = await context.new_page()
    await page.goto(base + "/index.html?talk=3#title")
    await page.evaluate("document.fonts.ready")
    await page.evaluate("if (window.VB && VB.replay) VB.replay.started = true")
    seen = {}
    for sid in MAIN_PATH:
        await page.evaluate("""(id) => { const l = [...document.querySelectorAll('section.slide')]; VB.show(0, false);
            VB.show(l.findIndex(s => s.id === id), true); if (id === 'replay') VB.replay.seek(99); }""" if sid != "title" else
                            "(id) => VB.show(0, true)", sid)
        await page.wait_for_timeout(1300)
        seen[sid] = [await page.evaluate(OCCUPIED_JS, [sw, sh, PIP_MARGIN]) for sw, sh in sizes]
    await page.close()
    # The largest size at which every slide has a free corner.
    pick = next((i for i in range(len(sizes)) if all(not all(seen[sid][i].values()) for sid in MAIN_PATH)), len(sizes) - 1)
    w, h = sizes[pick]
    for i in range(pick):
        say("  at %dx%d there is no free corner on: %s" % (sizes[i] + (", ".join(x for x in MAIN_PATH if all(seen[x][i].values())),)))
    if (w, h) != sizes[0]:
        say("  inset shrunk from %dx%d to %dx%d so that every slide has a free corner" % (sizes[0] + (w, h)))
    pip["w"], pip["h"] = w, h
    corners = {}
    say("  camera inset %dx%d, preferred corner %s. Content under each corner, per slide:" % (w, h, want))
    for sid in MAIN_PATH:
        busy = seen[sid][pick]
        order = [want] + [c for c in CORNERS + ("mr", "ml") if c != want]
        free = [c for c in order if not busy[c]]
        corners[sid] = free[0] if free else want
        note = "" if corners[sid] == want else "  -> inset moved to %s for this slide" % corners[sid]
        if not free:
            note = "  -> NO free corner, inset stays at %s and covers content" % want
        say("    %-11s busy: %-17s%s" % (sid, ",".join(c for c in CORNERS + ("mr", "ml") if busy[c]) or "none", note))

    art = await context.new_page()
    await art.set_content("<body style='margin:0;background:#000'><div style='width:%dpx;height:%dpx;border-radius:18px;background:#fff'></div>" % (w, h))
    await art.screenshot(path=str(work / "pip-mask.png"), clip={"x": 0, "y": 0, "width": w, "height": h})
    fw, fh = w + 2 * PIP_PAD, h + 2 * PIP_PAD
    await art.set_content("<body style='margin:0;background:transparent'><div style='position:absolute;left:%dpx;top:%dpx;width:%dpx;height:%dpx;"
                          "border-radius:18px;background:#000;box-shadow:0 0 0 2px rgba(255,255,255,.85),0 8px 22px rgba(0,0,0,.55)'></div>"
                          % (PIP_PAD, PIP_PAD, w, h))
    await art.screenshot(path=str(work / "pip-frame.png"), omit_background=True, clip={"x": 0, "y": 0, "width": fw, "height": fh})
    await art.close()
    return corners


def pip_ranges(cues, corners, total, default):
    """[(start, end, corner)] over the video, following the slide on screen."""
    out, at, now = [], 0.0, corners.get("title", default)
    for c in cues:
        kind, _, arg = c["action"].partition(":")
        nxt = None
        if kind == "slide":
            nxt = corners.get(arg, default)
        elif kind == "close":
            nxt = corners.get("close", default)
        elif kind == "terminal":
            nxt = default if default[0] == "b" else "br"    # the terminal text sits in the top half
        if nxt is not None:
            out.append((at, c["t"], now))
            at, now = c["t"], nxt
    out.append((at, total + 1, now))
    return [r for r in out if r[1] > r[0]]


def position_expr(ranges, w, h, axis, pad):
    base = pip_xy(ranges[-1][2], w, h)[axis] - pad
    expr = str(base)
    for a, b, corner in ranges[:-1]:
        v = pip_xy(corner, w, h)[axis] - pad
        if v != base:
            expr = "if(between(t\\,%.3f\\,%.3f)\\,%d\\,%s)" % (a, b - 0.001, v, expr)
    return expr


# -------------------------------------------------------------- timeline
def build_timeline(speakers, speech_end, total, cues_file, cue_times=None):
    by = {s["name"]: s for s in speakers}
    texts = dict(SPEAKERS)
    cues, taken = [], set()
    for name, who, beat, phrase, offset, action in PLAN:
        span, text = by[who]["beats"][beat], texts[who][beat]
        if phrase is None:
            t = span["start"] - 0.25
        else:
            at = text.find(phrase)
            if at < 0:
                loud("WARNING: the phrase %r is not in the script any more.\nCue %s is placed %d%% of the way through its beat. "
                     "Fix PLAN in build_video.py or pin it in cues.json." % (phrase, name, FALLBACK.get(name, 0.5) * 100))
                at, frac = 0, FALLBACK.get(name, 0.5)
            else:
                frac = words(text[:at]) / words(text)
            t = span["start"] + (span["end"] - span["start"]) * frac
            # A cue at the start of a sentence snaps to the nearest pause, so it lands on the breath.
            if (text[:at].rstrip()[-1:] in ".?!" or at == 0) and offset == 0:
                # Nearest pause wins, but a longer pause may win from a little further away.
                near = [(abs(e - t) - 1.5 * min(e - s, 0.6), i, e) for i, (s, e) in enumerate(by[who]["pauses"])
                        if span["start"] < s and e < span["end"] and abs(e - t) < 1.5 and e not in taken]
                if near:
                    _, i, e = min(near)
                    taken.add(e)
                    t = e - 0.12
        cues.append({"name": name, "t": max(0.0, t + offset), "action": action, "source": "auto"})
        if cue_times and name in cue_times:
            cues[-1]["t"], cues[-1]["source"] = cue_times[name], "transcript"
    if cues[0]["name"] == "slide:gap" and cues[1]["name"] == "build:gap":
        cues[1]["t"] = cues[0]["t"] + 1.0
    for a, b in zip(cues, cues[1:]):
        b["t"] = max(b["t"], a["t"] + 0.15)

    overrides = {}
    if cues_file.exists():
        overrides = {k: v for k, v in json.loads(cues_file.read_text()).items() if not k.startswith("_")}
    known = {c["name"] for c in cues}
    for k, v in overrides.items():
        if k not in known:
            sys.exit("cues.json: unknown cue %r. Known cues: %s" % (k, ", ".join(c["name"] for c in cues)))
    for c in cues:
        if c["name"] in overrides:
            v = overrides[c["name"]]
            if isinstance(v, str) and v[:1] in "+-":
                c["t"] += float(v)
                c["source"] = "cues.json nudge " + v
            else:
                c["t"] = float(v)
                c["source"] = "cues.json pinned"
    for a, b in zip(cues, cues[1:]):
        if b["t"] < a["t"] + 0.05:
            loud("WARNING: cue %s (%.2fs) is not after %s (%.2fs). Moved to keep the order." % (b["name"], b["t"], a["name"], a["t"]))
            b["t"] = a["t"] + 0.15
    for c in cues:
        c["t"] = round(min(c["t"], total - 0.1), 3)
    return {"total": total, "speech_end": round(speech_end, 3), "lead": LEAD, "gap": GAP, "fps": FPS,
            "script": [[n, list(b)] for n, b in SPEAKERS],
            "speakers": speakers, "cues": cues}


# ---------------------------------------------------------------- record
def ensure_server(base):
    try:
        urllib.request.urlopen(base + "/index.html", timeout=2).read(64)
        return None
    except Exception:
        port = base.rsplit(":", 1)[1].strip("/")
        say("  deck not responding at %s, starting a server for this run" % base)
        proc = subprocess.Popen([sys.executable, "-m", "http.server", port, "--bind", "127.0.0.1"], cwd=str(HERE.parent),
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(40):
            time.sleep(0.15)
            try:
                urllib.request.urlopen(base + "/index.html", timeout=1).read(64)
                return proc
            except Exception:
                pass
        proc.terminate()
        sys.exit("Could not start the deck server on port " + port)


SETUP_JS = """() => {
  const st = document.createElement('style');
  st.textContent = '*{cursor:none!important}';
  document.head.appendChild(st);
  if (window.VB && VB.replay) VB.replay.started = true;   // the recording steps the replay itself
  const f = document.createElement('iframe');
  f.id = 'vbTerm';
  f.src = 'video/terminal.html';
  f.style.cssText = 'position:fixed;left:0;top:0;width:100vw;height:100vh;border:0;z-index:99999;visibility:hidden;background:#0d1117';
  document.body.appendChild(f);
  const box = document.getElementById('notes');
  return { notes: box ? !box.hidden : false, vb: !!window.VB, replay: !!(window.VB && VB.replay) };
}"""

SLIDE_JS = """(id) => {
  const list = [...document.querySelectorAll('section.slide')];
  const i = list.findIndex(s => s.id === id);
  if (i < 0) throw new Error('no slide ' + id);
  VB.show(i, false);
}"""


# Build steps not yet shown on the slide that is up. A build key is only pressed while this is above
# zero, so a slide that lost a build cannot be skipped past by accident.
LEFT_JS = """() => {
  const s = document.querySelector('section.slide.active');
  let max = parseInt(s.getAttribute('data-builds') || '0', 10), shown = 0;
  s.querySelectorAll('[data-b]').forEach(n => { const b = parseInt(n.getAttribute('data-b'), 10); max = Math.max(max, b);
    if (n.classList.contains('shown')) shown = Math.max(shown, b); });
  window.__vbPressed = window.__vbPressed || {};
  const used = Math.max(shown, window.__vbPressed[s.id] || 0);
  if (used < max) window.__vbPressed[s.id] = used + 1;
  return max - used;
}"""


async def record(timeline, base, frames_dir, pip=None, preview=False):
    from playwright.async_api import async_playwright
    total, cues = timeline["total"], timeline["cues"]
    frames, log, skipped = [], [], []
    async with async_playwright() as p:
        try:
            browser = await p.chromium.launch(channel="chrome", args=["--force-device-scale-factor=1", "--hide-scrollbars", "--window-size=1920,1080"])
        except Exception as exc:
            sys.exit("Could not launch Google Chrome through Playwright: %s" % exc)
        context = await browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        corners = await plan_pip(context, base, pip, frames_dir.parent) if pip else None
        page = await context.new_page()
        await page.goto(base + "/index.html?talk=3#title")
        await page.evaluate("document.fonts.ready")
        state = await page.evaluate(SETUP_JS)
        if not state["vb"] or not state["replay"]:
            sys.exit("The deck did not load fully (window.VB or the replay is missing).")
        if state["notes"]:
            await page.keyboard.press("n")
        await page.wait_for_function("!!document.getElementById('vbTerm').contentWindow.run")
        await page.wait_for_timeout(1200)

        if preview:
            # Draft: one still per cue, taken as fast as the deck settles. No animation, real cue times.
            async def still(t):
                path = frames_dir / ("f%06d.jpg" % len(frames))
                await page.screenshot(path=str(path), type="jpeg", quality=80)
                frames.append((t, path))
            await still(0.0)
            for i, cue in enumerate(cues):
                kind, _, arg = cue["action"].partition(":")
                if kind == "slide":
                    await page.evaluate(SLIDE_JS, arg)
                elif kind == "key":
                    if arg != "ArrowRight" or await page.evaluate(LEFT_JS) > 0:
                        await page.keyboard.press(arg)
                    else:
                        skipped.append(cue["name"])
                elif kind == "terminal":
                    await page.evaluate("() => { const f = document.getElementById('vbTerm'); f.style.visibility = 'visible'; f.contentWindow.run(1.2); }")
                    await page.wait_for_timeout(800)
                elif kind == "close":
                    await page.evaluate(SLIDE_JS, "close")
                    await page.evaluate("document.getElementById('vbTerm').style.visibility = 'hidden'")
                await page.wait_for_timeout(750)
                await still(cue["t"])
                log.append({"name": cue["name"], "planned": cue["t"], "fired": cue["t"], "done": cue["t"]})
            final = await page.evaluate("""() => ({ hash: location.hash, profit: document.getElementById('rpProfit').textContent,
                pos: document.getElementById('rpPos').textContent, title: document.title })""")
            final["skipped"] = skipped
            await browser.close()
            return 0.0, frames, log, final, corners

        cdp = await context.new_cdp_session(page)
        offset_fix, shape = [], set()

        def on_frame(ev):
            asyncio.ensure_future(cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]}))
            now = time.time()
            meta = ev.get("metadata", {})
            shape.add((meta.get("deviceWidth"), meta.get("deviceHeight")))
            ts = meta.get("timestamp") or now
            if not offset_fix:
                offset_fix.append(0.0 if abs(ts - now) < 2 else now - ts)
            path = frames_dir / ("f%06d.jpg" % len(frames))
            path.write_bytes(base64.b64decode(ev["data"]))
            frames.append((ts + offset_fix[0], path))

        cdp.on("Page.screencastFrame", on_frame)
        await cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 93, "maxWidth": 1920, "maxHeight": 1080, "everyNthFrame": 1})
        while not frames:
            await asyncio.sleep(0.02)
        await asyncio.sleep(0.3)
        t0 = time.time()
        say("  recording %.1fs in real time" % total)
        for i, cue in enumerate(cues):
            wait = t0 + cue["t"] - time.time()
            if wait > 0:
                await asyncio.sleep(wait)
            fired = time.time() - t0
            kind, _, arg = cue["action"].partition(":")
            if kind == "slide":
                await page.evaluate(SLIDE_JS, arg)
            elif kind == "key":
                if arg != "ArrowRight" or await page.evaluate(LEFT_JS) > 0:
                    await page.keyboard.press(arg)
                else:
                    skipped.append(cue["name"])
            elif kind == "terminal":
                length = max(1.2, cues[i + 1]["t"] - cue["t"] - 0.15) if i + 1 < len(cues) else 3.0
                await page.evaluate("(d) => { const f = document.getElementById('vbTerm'); f.style.visibility = 'visible'; f.contentWindow.run(d); }", length)
            elif kind == "close":
                await page.evaluate(SLIDE_JS, "close")
                await page.evaluate("document.getElementById('vbTerm').style.visibility = 'hidden'")
            log.append({"name": cue["name"], "planned": cue["t"], "fired": round(fired, 3), "done": round(time.time() - t0, 3)})
        await asyncio.sleep(max(0, t0 + total - time.time()) + 0.3)
        await cdp.send("Page.stopScreencast")
        if shape != {(1920, 1080)}:
            sys.exit("FAIL: Chrome captured frames of size %s, not 1920x1080. The picture would be stretched." % sorted(shape))
        final = await page.evaluate("""() => ({ hash: location.hash, profit: document.getElementById('rpProfit').textContent,
            pos: document.getElementById('rpPos').textContent, title: document.title })""")
        final["skipped"] = skipped
        await browser.close()
    return t0, frames, log, final, corners


def write_concat(frames, t0, total, path):
    """Each frame is shown from its timestamp until the next one. ffmpeg then resamples to a constant 30 fps."""
    frames = sorted(frames, key=lambda f: f[0])
    before = [f for f in frames if f[0] <= t0]
    rest = [f for f in frames if t0 < f[0] < t0 + total]
    seq = ([(t0, before[-1][1])] if before else []) + rest
    lines = ["ffconcat version 1.0"]
    for (ts, p), nxt in zip(seq, seq[1:] + [(t0 + total, None)]):
        lines.append("file '%s'" % p.as_posix())
        lines.append("duration %.6f" % max(0.001, nxt[0] - ts))
    lines.append("file '%s'" % seq[-1][1].as_posix())
    path.write_text("\n".join(lines) + "\n")
    gaps = sorted(b[0] - a[0] for a, b in zip(rest, rest[1:]))
    return len(seq), gaps


def main():
    ap = argparse.ArgumentParser(description="Build the Verity Bench demo video.")
    ap.add_argument("--audio-dir", default=str(HERE / "audio"), help="folder with arsh.*, henrik.*, pranav.* (default: audio/)")
    ap.add_argument("--out", default=str(HERE / "out"), help="output folder (default: out/)")
    ap.add_argument("--name", help="output file name (default veritybench-demo.mp4, or veritybench-preview.mp4 with --preview)")
    ap.add_argument("--url", default="http://127.0.0.1:8791", help="where the deck is served")
    ap.add_argument("--cues", default=str(HERE / "cues.json"), help="hand override file")
    ap.add_argument("--silence-db", type=int, default=-32, help="silence threshold in dB after normalising (default -32)")
    ap.add_argument("--keep-pauses", action="store_true", help="do not shorten the pauses between beats")
    ap.add_argument("--hold", type=float, default=HOLD, help="seconds to hold the close slide (default 2.0)")
    ap.add_argument("--take", help="one camera take of all three speakers (default: audio/take.mov, .mp4 or .m4v if present)")
    ap.add_argument("--trim-start", type=float, default=0.0, help="seconds to cut from the start of the take")
    ap.add_argument("--trim-end", type=float, default=0.0, help="seconds to cut from the end of the take")
    ap.add_argument("--crop", help="x:y:w:h region of the take to show in the inset, in pixels after rotation")
    ap.add_argument("--pip-corner", choices=CORNERS, default="br", help="preferred corner for the camera inset (default br)")
    ap.add_argument("--pip-width", type=int, default=400, help="inset width in pixels (default 400)")
    ap.add_argument("--extra-beats", action="store_true", help="version 2: the take has the extra segment spliced in (see splice_take.py)")
    ap.add_argument("--extra-slides", default="pairs,score-parts", help="slide ids for the two extra beats")
    ap.add_argument("--inset-hide", help="A:B in seconds of the take, hide the camera inset there (audio-only insert)")
    ap.add_argument("--hflip", action="store_true", help="flip the camera picture left to right (Photo Booth mirrors it)")
    ap.add_argument("--no-transcript", action="store_true", help="do not transcribe, place cues from pauses and word counts only")
    ap.add_argument("--whisper-model", default="mlx-community/whisper-large-v3-turbo", help="model for the local mlx_whisper")
    ap.add_argument("--speed", help="auto, or a factor from 1.0 to 1.08 (1.05x also works), to fit a long take under 119.5 s")
    ap.add_argument("--preview", action="store_true", help="fast 960x540, 15 fps draft with one still per cue, to check timing")
    ap.add_argument("--timeline-only", action="store_true", help="stop after writing timeline.json")
    ap.add_argument("--force", action="store_true", help="build even if the result will be over 120 s")
    args = ap.parse_args()

    if args.extra_beats:
        add_extra_beats(args.extra_slides.split(","))
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            sys.exit(tool + " is not on PATH")
    out = Path(args.out).resolve()
    work = out / "work"
    frames_dir = work / "frames"
    if frames_dir.exists():
        shutil.rmtree(frames_dir)
    frames_dir.mkdir(parents=True)

    take = find_take(Path(args.audio_dir).resolve(), args.take)
    cam = pip = cue_times = None
    if take:
        say("1. Audio from the camera take %s" % take)
        speakers, speech_end, total, cam, cue_times = build_audio_take(
            take, work, args.silence_db, args.hold, args.trim_start, args.trim_end, parse_speed(args.speed),
            None if args.no_transcript else args.whisper_model)
        cam["hflip"] = args.hflip
        ratio = 9 / 16
        if args.crop:
            cx, cy, cw, ch = [float(v) for v in args.crop.split(":")]
            ratio = ch / cw      # the inset takes the shape of the crop
        pip = {"w": args.pip_width, "h": int(round(args.pip_width * ratio / 2)) * 2, "ratio": ratio, "corner": args.pip_corner}
    else:
        say("1. Audio from three voice files in %s" % args.audio_dir)
        speakers, speech_end, total = build_audio(Path(args.audio_dir).resolve(), work, args.silence_db, args.keep_pauses, args.hold)
    say("  speech ends at %.2fs, video length %.2fs" % (speech_end, total))
    beat_table(speakers)

    say("2. Timeline")
    timeline = build_timeline(speakers, speech_end, total, Path(args.cues), cue_times)
    (out / "timeline.json").write_text(json.dumps(timeline, indent=2) + "\n")
    for c in timeline["cues"]:
        say("  %7.2fs  %-14s %-16s %s" % (c["t"], c["name"], c["action"], "(pauses and word counts)" if c["source"] == "auto" else "(" + c["source"] + ")"))
    say("  wrote %s" % (out / "timeline.json"))
    if total > LIMIT and not args.force:
        sys.exit("FAIL: the video would be %.2fs, which is %.2fs over the %.1fs limit. Shorten the audio. Nothing was recorded." % (total, total - LIMIT, LIMIT))
    if args.timeline_only:
        return

    say("3. Recording the deck" + (" (preview stills)" if args.preview else ""))
    server = ensure_server(args.url.rstrip("/"))
    timeline["take_start"] = cam["ss"] if cam else 0.0
    timeline["speed"] = cam["speed"] if cam else 1.0
    (out / "timeline.json").write_text(json.dumps(timeline, indent=2) + "\n")
    cam_file, cam_proc = work / "camera-inset.mp4", None
    try:
        t0, frames, log, final, corners = asyncio.run(record(timeline, args.url.rstrip("/"), frames_dir, pip, args.preview))
    finally:
        if server:
            server.terminate()
    if take:
        cam_proc = subprocess.run(cam_command(take, cam, args.crop, pip["w"], pip["h"], True, cam_file), capture_output=True, text=True)
        err = cam_proc.stderr
        if cam_proc.returncode != 0 or not cam_file.exists():
            say("  camera conversion with hardware decoding failed, trying again without it")
            try:
                run(cam_command(take, cam, args.crop, pip["w"], pip["h"], False, cam_file))
            except subprocess.CalledProcessError as exc:
                sys.exit("Could not read the picture from the take:\n%s\n%s" % (err, exc.stderr))
    late = max(row["fired"] - row["planned"] for row in log)
    slow = max(row["done"] - row["fired"] for row in log)
    count, gaps = write_concat(frames, t0, total, work / "frames.txt")
    median = gaps[len(gaps) // 2] if gaps else 0
    say("  %d frames captured, median gap between changing frames %.0f ms" % (count, median * 1000))
    say("  cues fired at most %.0f ms late, slowest action took %.0f ms" % (late * 1000, slow * 1000))
    (out / "record-log.json").write_text(json.dumps({"cues": log, "final": final, "frames": count}, indent=2) + "\n")
    problems = []
    if not args.preview and (late > 0.1 or slow > 0.25):
        problems.append("a cue landed more than 0.1 s late or an action took over 0.25 s (see record-log.json)")
    if final.get("skipped"):
        problems.append("these build cues were not pressed because the slide had no build left: " + ", ".join(final["skipped"]))
    if final["hash"] != "#close":
        problems.append("the deck ended on %s, not #close" % final["hash"])
    if "6 of 6" not in final["pos"]:
        problems.append("the replay ended at %r, not step 6 of 6" % final["pos"])

    say("4. Encoding")
    name = args.name or ("veritybench-preview.mp4" if args.preview else "veritybench-demo.mp4")
    target = out / name
    fps, size = (15, (960, 540)) if args.preview else (FPS, (1920, 1080))
    graph = "[0:v]fps=%d,scale=1920:1080:flags=lanczos:in_range=full:out_range=tv,format=yuv420p[deck]" % FPS
    inputs = ["-f", "concat", "-safe", "0", "-i", str(work / "frames.txt"), "-i", str(work / "voice.wav")]
    last = "deck"
    if take:
        ranges = pip_ranges(timeline["cues"], corners, total, pip["corner"])
        timeline["inset"] = [{"start": round(a, 3), "end": round(min(b, total), 3), "corner": c} for a, b, c in ranges]
        (out / "timeline.json").write_text(json.dumps(timeline, indent=2) + "\n")
        inputs += ["-i", str(cam_file), "-loop", "1", "-i", str(work / "pip-mask.png"), "-loop", "1", "-i", str(work / "pip-frame.png")]
        hide = ""
        if args.inset_hide:
            # Given in seconds of the take; no camera picture exists there (an audio-only insert).
            h0, h1 = [(float(v) - cam["ss"]) / cam["speed"] for v in args.inset_hide.split(":")]
            hide = ":enable='lt(t,%.3f)+gt(t,%.3f)'" % (h0, h1)
            timeline["inset_hidden"] = [round(h0, 3), round(h1, 3)]
        graph += ((";[2:v]format=rgba[c];[3:v]format=gray[m];[c][m]alphamerge[cam]"
                  ";[deck][4:v]overlay=x=%s:y=%s:eval=frame" + hide + "[d1];[d1][cam]overlay=x=%s:y=%s:eval=frame:eof_action=repeat" + hide + "[pic]") % (
                      position_expr(ranges, pip["w"], pip["h"], 0, PIP_PAD), position_expr(ranges, pip["w"], pip["h"], 1, PIP_PAD),
                      position_expr(ranges, pip["w"], pip["h"], 0, 0), position_expr(ranges, pip["w"], pip["h"], 1, 0)))
        last = "pic"
    graph += ";[%s]fps=%d,scale=%d:%d:flags=bicubic,format=yuv420p[v]" % (last, fps, size[0], size[1])
    run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", graph, "-map", "[v]", "-map", "1:a",
         "-c:v", "libx264", "-preset", "ultrafast" if args.preview else "medium", "-crf", "26" if args.preview else "18",
         "-r", str(fps), "-color_range", "tv", "-c:a", "aac", "-b:a", "192k", "-ar", str(RATE), "-ac", "2",
         "-t", "%.3f" % total, "-movflags", "+faststart", str(target)])
    shutil.rmtree(frames_dir)

    info = json.loads(run(["ffprobe", "-v", "error", "-show_entries",
                           "format=duration,size:stream=codec_type,codec_name,width,height,pix_fmt,r_frame_rate,duration,sample_rate,channels",
                           "-of", "json", str(target)]).stdout)
    duration = float(info["format"]["duration"])
    say("\n%s" % target)
    say("  duration %.2fs, size %.1f MB, replay ended on %s (%s)" % (duration, int(info["format"]["size"]) / 1e6, final["profit"], final["pos"]))
    for s in info["streams"]:
        if s["codec_type"] == "video":
            say("  video: %s %sx%s %s %s fps, %.2fs" % (s["codec_name"], s["width"], s["height"], s["pix_fmt"], s["r_frame_rate"], float(s["duration"])))
            if abs(float(s["duration"]) - total) > 0.2:
                problems.append("picture is %.2fs but the audio plan is %.2fs" % (float(s["duration"]), total))
            if (s["width"], s["height"], s["pix_fmt"], s["r_frame_rate"]) != (size[0], size[1], "yuv420p", "%d/1" % fps):
                problems.append("unexpected video format")
        else:
            say("  audio: %s %s Hz, %s channels, %.2fs" % (s["codec_name"], s["sample_rate"], s["channels"], float(s["duration"])))
            if abs(float(s["duration"]) - total) > 0.2:
                problems.append("sound is %.2fs but the plan is %.2fs" % (float(s["duration"]), total))
    for prob in problems:
        loud("CHECK: " + prob)
    if duration > LIMIT:
        sys.exit("FAIL: the video is %.2fs, over the %.1fs limit by %.2fs." % (duration, LIMIT, duration - LIMIT))
    say("OK: under the %.0fs limit by %.2fs." % (LIMIT, LIMIT - duration) if not problems else "Built, with the checks above to look at.")


if __name__ == "__main__":
    main()
