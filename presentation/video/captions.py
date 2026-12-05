#!/usr/bin/env python3
"""Burn captions into the finished video and write an .srt file.

    python3 presentation/video/captions.py --offset 27.97

It reads out/veritybench-demo.mp4 (left untouched), the word timestamps that build_video.py left in
out/work/tx/, and out/timeline.json. It writes out/veritybench-demo-captioned.mp4 and
out/veritybench-demo.srt. --offset is the second of the take where the video starts (build_video.py
prints it as "trim: the video uses A to B"). The picture is encoded once more, the sound is copied.

This ffmpeg has no drawtext or subtitles filter, so each caption is drawn by Chrome as a
transparent PNG and laid over the video with the overlay filter.
"""
import argparse
import difflib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_video import norm_tokens, SPEAKERS  # noqa: E402

# The words as spoken. "|" is a line break. Captions over slides 5 and 7 are one line, because
# those slides have content near the bottom edge.
CAPTIONS = [
    "Every rep has more accounts|than they can serve.",
    "The quarter is decided|by who they prioritise",
    "when remaining goods to sell|and time are running short.",
    "So we built Verity Bench|to test that judgment.",
    "It gives the seller twelve accounts|and only ten units in stock,",
    "when buyers want twenty-six.",
    "The budgets and deadlines are hidden,",
    "and every question uses up|time on the clock.",
    "Here's a reference run for this book.",
    "The seller finds a buyer|who has to sign by Tuesday,",
    "and closes that one first.",
    "Then the biggest buyer is ready to sign,",
    "and the seller makes them wait,",
    "holding that stock|for a better deal on Friday.",
    "That patience earns the best profit|this book allows.",
    "Now put that side by side",
    "with a simple script",
    "that works one deal at a time.",
    "Judged deal by deal, the two look identical.",
    "Both win every deal they quote.",
    "But over a whole book, the script earns",
    "less than half the profit that was there.",
    "You can win every deal you quote",
    "and still lose the quarter.",
    "The grader checks the seller's CRM|and its report to the VP",
    "against a log of what really happened.",
    "We also forged seven bad runs,|and it caught every single one of them.",
    "Where it judges reasoning, it agrees",
    "with our hand labels 20 times out of 26.",
    "We ran 26 models on all 36 tasks,",
    "and scores run from 89 down to nearly zero.",
    "Profit alone doesn't explain the ranking.",
    "One model earned 74 percent|of the best profit",
    "and still scored 33,|because it broke a rule on half its books.",
    "In all, 202 of 936 runs were zeroed,",
    "two thirds of them for leaving|the CRM out of date.",
    "Each of the 36 tasks|tests a sales judgment",
    "and ships with a reference solution.",
    "Clone the repo and run make verify.",
    "That's Verity Bench.",
]
# Version 2: the inserted segment, as spoken. These go in before "Each of the 36 tasks".
EXTRA_CAPTIONS = [
    "Every task comes in a pair:",                    # one line each over #pairs: only a thin strip is free there
    "the same book with one fact changed.",
    "That single change moves the average score",
    "by as much as 17 points.",
    "The score is three quarters profit|against the best plan",
    "plus an accurate VP report and speed.",
    "And 145 runs never finished the week at all.",
]
# Per slide: how far to lift the caption band and how far to move it sideways, in pixels, where the
# bottom centre of a slide is not free. The replay slide has its "step n of 6" label at the bottom
# left; the terminal clip has its "wait cut" label at the bottom centre.
LIFT = {"replay": 76, "terminal": 84}
SHIFT_X = {}
BOTTOM = 1056         # bottom edge of the caption band


def stamp(t):
    ms = int(round(t * 1000))
    return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offset", type=float, help="second of the take where the video starts (default: from timeline.json)")
    ap.add_argument("--speed", type=float, help="speed factor used for the video (default: from timeline.json)")
    ap.add_argument("--extra", action="store_true", help="version 2: add the captions of the inserted segment")
    ap.add_argument("--video", default=str(HERE / "out" / "veritybench-demo.mp4"))
    ap.add_argument("--out", default=str(HERE / "out" / "veritybench-demo-captioned.mp4"))
    ap.add_argument("--srt", default=str(HERE / "out" / "veritybench-demo.srt"))
    args = ap.parse_args()
    out_dir = HERE / "out"
    work = out_dir / "work" / "captions"
    work.mkdir(parents=True, exist_ok=True)
    tx_file = out_dir / "work" / "tx" / "take.json"
    if not tx_file.exists():
        sys.exit("No transcript in out/work/tx. Run build_video.py on the take first.")
    tx = json.loads(tx_file.read_text())
    timeline = json.loads((out_dir / "timeline.json").read_text())
    if args.offset is None:
        args.offset = timeline["take_start"]
    if args.speed is None:
        args.speed = timeline.get("speed", 1.0)
    if args.extra:
        at = next(i for i, c in enumerate(CAPTIONS) if c.startswith("Each of the 36"))
        CAPTIONS[at:at] = EXTRA_CAPTIONS
    total = timeline["total"]
    cue = {c["name"]: c["t"] for c in timeline["cues"]}

    # Spoken words, from the last time the opening line is said.
    T = []
    for seg in tx["segments"]:
        for w in seg.get("words", []):
            for tok in norm_tokens(w["word"]):
                T.append((tok, (w["start"] - args.offset) / args.speed, (w["end"] - args.offset) / args.speed))
    opening = norm_tokens(SPEAKERS[0][1][0])[:7]
    i0 = 0
    for i in range(len(T) - len(opening)):
        if sum(T[i + k][0] == opening[k] for k in range(len(opening))) >= len(opening) - 1:
            i0 = i
    T = T[i0:]

    C, owner = [], []
    for n, text in enumerate(CAPTIONS):
        toks = norm_tokens(text.replace("|", " "))
        C.extend(toks)
        owner.extend([n] * len(toks))
    first, last = {}, {}
    for a, b, size in difflib.SequenceMatcher(None, C, [t[0] for t in T], autojunk=False).get_matching_blocks():
        for k in range(size):
            n = owner[a + k]
            first.setdefault(n, T[b + k][1])
            last[n] = T[b + k][2]
    caps = []
    for n, text in enumerate(CAPTIONS):
        if n not in first:
            sys.exit("Caption %d was not found in the transcript: %s" % (n + 1, text))
        caps.append([max(0.0, first[n] - 0.05), last[n] + 0.3, text.rstrip(",")])   # no trailing comma on a caption
    for i, c in enumerate(caps):
        nxt = caps[i + 1][0] if i + 1 < len(caps) else total
        c[1] = min(max(c[1], c[0] + 1.0), nxt - 0.04) if i + 1 < len(caps) else min(max(c[1], c[0] + 1.4), total)
        if c[1] - c[0] < 1.0 and i + 1 < len(caps):
            # Too short: borrow time from the next caption if it has more than it needs.
            give = min(1.0 - (c[1] - c[0]), max(0.0, (caps[i + 1][1] - caps[i + 1][0]) - 1.0))
            c[1] += give
            caps[i + 1][0] += give

    # No flicker: a gap shorter than a quarter second between two captions is closed.
    for c, nxt in zip(caps, caps[1:]):
        if nxt[0] - c[1] < 0.25:
            c[1] = nxt[0]

    # Draw each caption as a transparent PNG.
    from playwright.sync_api import sync_playwright
    sizes = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", args=["--force-device-scale-factor=1", "--window-size=1920,1080"])
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.set_content("""<body style="margin:0;background:transparent">
          <div id="c" style="position:absolute;left:40px;top:40px;display:inline-block;padding:13px 30px;border-radius:16px;
            background:rgba(11,12,15,.72);color:#f5f6f8;font:500 38px/48px 'Elms Sans','Avenir Next',Avenir,-apple-system,
            BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif;font-variant-numeric:tabular-nums;-webkit-font-smoothing:antialiased;
            text-align:center;white-space:pre"></div></body>""")
        for n, (a, b, text) in enumerate(caps):
            page.evaluate("(t) => { document.getElementById('c').textContent = t; }", text.replace("|", "\n"))
            box = page.locator("#c").bounding_box()
            clip = {"x": box["x"], "y": box["y"], "width": round(box["width"]), "height": round(box["height"])}
            page.screenshot(path=str(work / ("c%02d.png" % n)), omit_background=True, clip=clip)
            sizes.append((clip["width"], clip["height"]))
        browser.close()

    term = (cue.get("terminal", 1e9), cue.get("slide:close", 1e9))
    inputs, graph, prev = ["-i", args.video], [], "0:v"
    print("  #   start     end     size      text")
    for n, (a, b, text) in enumerate(caps):
        w, h = sizes[n]
        on = "title"
        for c in timeline["cues"]:
            kind, _, arg = c["action"].partition(":")
            if c["t"] - 0.5 <= a and kind in ("slide", "terminal", "close"):
                on = arg if kind == "slide" else kind
        y = BOTTOM - h - LIFT.get(on, 0)
        x = (1920 - w) // 2 + SHIFT_X.get(on, 0)
        inputs += ["-i", str(work / ("c%02d.png" % n))]
        graph.append("[%s][%d:v]overlay=x=%d:y=%d:enable='gte(t,%.3f)*lt(t,%.3f)'[v%d]" % (prev, n + 1, x, y, a, b, n))
        prev = "v%d" % n
        print("  %2d %7.2f %7.2f  %4dx%-3d  %s" % (n + 1, a, b, w, h, text.replace("|", " / ")))
    with open(args.srt, "w") as f:
        for n, (a, b, text) in enumerate(caps):
            f.write("%d\n%s --> %s\n%s\n\n" % (n + 1, stamp(a), stamp(b), text.replace("|", "\n")))
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(graph), "-map", "[%s]" % prev, "-map", "0:a",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "copy",
                    "-movflags", "+faststart", args.out], check=True)
    info = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_type,codec_name,duration",
                           "-of", "compact", args.out], capture_output=True, text=True).stdout
    print(info.strip())
    print("wrote", args.out)
    print("wrote", args.srt)
    print("widest caption %d px (the inset starts at x=1408 when it is bottom right; captions end at x=%d)" % (
        max(s[0] for s in sizes), 960 + max(s[0] for s in sizes) // 2))


if __name__ == "__main__":
    main()
