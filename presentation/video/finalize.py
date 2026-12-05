#!/usr/bin/env python3
"""Final pass over the picture that build_video.py made, without recording the deck again.

    python3 presentation/video/finalize.py --clip SITE_CLIP.mp4 --extra EXTRA.mov

It takes out/veritybench-demo-final-base.mp4 (built with --inset-hide over the inserted segment) and
1. lays the site clip over the opening, up to the cut to slide 3, with a 0.3 s fade into the deck,
   the camera inset on top and a small label so nobody takes it for the reference run;
2. puts a narrower inset of the one speaker over the inserted segment;
3. cleans the voice track with DeepFilterNet on this Mac (85% cleaned, 15% original) and muxes it.
Then captions.py adds the captions. Outputs: out/veritybench-demo-final.mp4 and -final-captioned.mp4.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
WORK = OUT / "work"
MARGIN, PAD = 32, 28
LABEL = "Verity Bench: a model working one sales book"


def run(cmd):
    subprocess.run(cmd, check=True)


def size_of(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True).stdout.strip().split(",")
    return int(out[0]), int(out[1])


def clean_audio(voice, target, total):
    """DeepFilterNet, mixed 85 to 15 with the original so the room does not vanish, then level and limit.
    The limiter looks 5 ms ahead, so 5 ms is trimmed to keep the sound where it was."""
    exe = HERE / ".venv" / "bin" / "deepFilter"
    v3 = WORK / "v3"
    v3.mkdir(exist_ok=True)
    if not exe.exists():
        print("  no DeepFilterNet in .venv, keeping the voice track as it is")
        run(["ffmpeg", "-y", "-v", "error", "-i", str(voice), "-c:a", "pcm_s16le", str(target)])
        return
    subprocess.run([str(exe), str(voice), "-o", str(v3 / "dfout")], check=True, capture_output=True)
    df = v3 / "dfout" / (voice.stem + "_DeepFilterNet3.wav")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(df), "-i", str(voice), "-filter_complex",
         "[0]volume=0.85[a];[1]volume=0.15[b];[a][b]amix=inputs=2:normalize=0,volume=1.4dB,"
         "alimiter=limit=0.84:level=false:attack=5:release=50,atrim=start=0.005,asetpts=N/SR/TB,apad=whole_dur=%.6f" % total,
         "-t", "%.6f" % total, "-c:a", "pcm_s16le", str(target)])


def draw_assets(url, w, h):
    """The solo inset's mask and border, and the label, drawn by Chrome. The label is drawn on the deck
    page so it uses the deck's own font."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", args=["--force-device-scale-factor=1", "--window-size=1920,1080"])
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.set_content("<body style='margin:0;background:#000'><div style='width:%dpx;height:%dpx;border-radius:18px;background:#fff'></div>" % (w, h))
        page.screenshot(path=str(WORK / "solo-mask.png"), clip={"x": 0, "y": 0, "width": w, "height": h})
        page.set_content("<body style='margin:0;background:transparent'><div style='position:absolute;left:%dpx;top:%dpx;width:%dpx;height:%dpx;"
                         "border-radius:18px;background:#000;box-shadow:0 0 0 2px rgba(255,255,255,.85),0 8px 22px rgba(0,0,0,.55)'></div>" % (PAD, PAD, w, h))
        page.screenshot(path=str(WORK / "solo-frame.png"), omit_background=True, clip={"x": 0, "y": 0, "width": w + 2 * PAD, "height": h + 2 * PAD})
        page.goto(url + "/index.html?talk=3#title")
        page.evaluate("document.fonts.ready")
        page.evaluate("""(text) => { const d = document.createElement('div'); d.id = 'vbLabel'; d.textContent = text;
            d.style.cssText = 'position:fixed;left:40px;top:40px;z-index:99999;padding:9px 18px;border-radius:10px;background:#0b0c0f;' +
              'color:#f5f6f8;font:500 26px/34px var(--font);white-space:nowrap;border:1px solid #343844';
            document.body.appendChild(d); }""", LABEL)
        page.wait_for_timeout(300)
        page.locator("#vbLabel").screenshot(path=str(WORK / "clip-label.png"))
        browser.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=str(OUT / "veritybench-demo-final-base.mp4"))
    ap.add_argument("--clip", help="site clip for the opening; leave out to skip it")
    ap.add_argument("--clip-start", type=float, default=1.0, help="second of the clip to start from")
    ap.add_argument("--extra", help="the extra recording, for the solo inset; leave out to skip it")
    ap.add_argument("--solo-crop", default="550:250:640:480", help="x:y:w:h around the one face in the extra recording")
    ap.add_argument("--solo-width", type=int, default=288)
    ap.add_argument("--no-clean", action="store_true", help="keep the voice track as it is")
    ap.add_argument("--url", default="http://127.0.0.1:8791")
    ap.add_argument("--name", default="veritybench-demo-final")
    args = ap.parse_args()

    tl = json.loads((OUT / "timeline.json").read_text())
    cue = {c["name"]: c["t"] for c in tl["cues"]}
    total, start, speed = tl["total"], tl["take_start"], tl.get("speed", 1.0)
    fps = "fps=30"

    audio = WORK / "final-voice.wav"
    if args.no_clean:
        run(["ffmpeg", "-y", "-v", "error", "-i", str(WORK / "voice.wav"), "-c:a", "pcm_s16le", str(audio)])
    else:
        clean_audio(WORK / "voice.wav", audio, total)

    cx, cy, cw, ch = [int(v) for v in args.solo_crop.split(":")]
    sw = args.solo_width
    sh = int(round(sw * ch / cw / 2)) * 2
    draw_assets(args.url.rstrip("/"), sw, sh)

    inputs, graph, last = ["-i", args.base], [], "0:v"

    def add(*more):
        inputs.extend(more)
        return (len([x for x in inputs if x == "-i"]) - 1)

    if args.clip:
        T = cue["slide:world"] + 0.3          # the clip fades out over the first 0.3 s of slide 3
        w, h = size_of(WORK / "pip-mask.png")
        first = tl["inset"][0]["corner"] if tl.get("inset") else "br"
        x = MARGIN if first[1] == "l" else 1920 - MARGIN - w
        y = MARGIN if first[0] == "t" else 1080 - MARGIN - h
        i_clip = add("-ss", "%.3f" % args.clip_start, "-t", "%.3f" % T, "-i", args.clip)
        i_cam = add("-i", str(WORK / "camera-inset.mp4"))
        i_mask = add("-loop", "1", "-i", str(WORK / "pip-mask.png"))
        i_frame = add("-loop", "1", "-i", str(WORK / "pip-frame.png"))
        i_label = add("-loop", "1", "-i", str(WORK / "clip-label.png"))
        lw, lh = size_of(WORK / "clip-label.png")
        graph += [
            "[%d:v]%s,scale=1920:1080,format=yuva420p,fade=t=out:st=%.3f:d=0.3:alpha=1[clip]" % (i_clip, fps, T - 0.3),
            "[%s][clip]overlay=enable='lt(t,%.3f)':eof_action=pass[f1]" % (last, T),
            "[%d:v]format=rgba[c];[%d:v]format=gray[m];[c][m]alphamerge[cam]" % (i_cam, i_mask),
            "[f1][%d:v]overlay=x=%d:y=%d:enable='lt(t,%.3f)'[f2]" % (i_frame, x - PAD, y - PAD, T),
            "[f2][cam]overlay=x=%d:y=%d:enable='lt(t,%.3f)':eof_action=pass[f3]" % (x, y, T),
            "[f3][%d:v]overlay=x=%d:y=%d:enable='lt(t,%.3f)'[f4]" % (i_label, MARGIN, 1080 - MARGIN - lh, T - 0.3),
        ]
        last = "f4"
        print("  opening clip: %.2fs to %.2fs of the clip over 0.00 to %.2fs, inset at %s, label bottom left" % (
            args.clip_start, args.clip_start + T, T, first))

    if args.extra:
        splice = json.loads((WORK / "splice.json").read_text())
        a = splice["extra_used"][0]
        t0, t1 = (splice["insert_start"] - start) / speed, (splice["insert_end"] - start) / speed
        x, y = 1920 - MARGIN - sw, 1080 - MARGIN - sh
        i_solo = add("-itsoffset", "%.3f" % t0, "-ss", "%.3f" % a, "-t", "%.3f" % (splice["insert_end"] - splice["insert_start"]), "-i", args.extra)
        i_smask = add("-loop", "1", "-i", str(WORK / "solo-mask.png"))
        i_sframe = add("-loop", "1", "-i", str(WORK / "solo-frame.png"))
        graph += [
            "[%d:v]%s,setpts=PTS/%.5f,crop=%d:%d:%d:%d,hflip,scale=%d:%d,format=rgba[s]" % (i_solo, fps, speed, cw, ch, cx, cy, sw, sh),
            "[%d:v]format=gray[sm];[s][sm]alphamerge[solo]" % i_smask,
            "[%s][%d:v]overlay=x=%d:y=%d:enable='between(t,%.3f,%.3f)'[g1]" % (last, i_sframe, x - PAD, y - PAD, t0, t1),
            "[g1][solo]overlay=x=%d:y=%d:enable='between(t,%.3f,%.3f)':eof_action=pass[g2]" % (x, y, t0, t1),
        ]
        last = "g2"
        print("  solo inset %dx%d bottom right over %.2f to %.2fs" % (sw, sh, t0, t1))

    i_audio = add("-i", str(audio))
    target = OUT / (args.name + ".mp4")
    if graph:
        graph.append("[%s]format=yuv420p[v]" % last)
        video = ["-filter_complex", ";".join(graph), "-map", "[v]", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-r", "30"]
    else:
        video = ["-map", "0:v", "-c:v", "copy"]
    run(["ffmpeg", "-y", "-v", "error"] + inputs + video + ["-map", "%d:a" % i_audio, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                                                              "-t", "%.6f" % total, "-movflags", "+faststart", str(target)])
    print("  wrote", target)
    run([sys.executable, str(HERE / "captions.py"), "--extra", "--video", str(target), "--out", str(OUT / (args.name + "-captioned.mp4")),
         "--srt", str(OUT / (args.name + ".srt"))])


if __name__ == "__main__":
    main()
