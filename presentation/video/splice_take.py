#!/usr/bin/env python3
"""Version 2: put an extra recording into the main take, then build as usual.

    python3 presentation/video/splice_take.py --main MAIN.mov --extra EXTRA.mov
    (then run the build_video.py command it prints)

The extra recording is transcribed on this Mac, trimmed to its last complete read, loudness matched
and inserted into the main take at --cut (a pause, in seconds of the main take). Both pictures are
cropped to the same shape so one inset fits both. If the extra file has no picture, the inset is
hidden while it plays. The originals are only read. Output: out/work/spliced-take.mov.
"""
import argparse
import difflib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_video import EXTRA_BEATS, norm_tokens, probe_duration, transcribe  # noqa: E402

W, H = 1620, 720      # shape of the camera picture handed to build_video.py


def has_video(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=codec_type",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout
    return "video" in out


def find_read(extra, work, model):
    """Start and end of the last complete read in the extra file, and the words heard."""
    wav = work / "extra16k.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(extra), "-vn", "-ac", "1", "-ar", "16000", str(wav)], check=True)
    tx = transcribe(wav, work, model)
    if not tx:
        return None
    T = [(tok, float(w["start"]), float(w["end"])) for seg in tx["segments"] for w in seg.get("words", []) for tok in norm_tokens(w["word"])]
    print("  extra recording, as spoken:")
    for seg in tx["segments"]:
        if seg["text"].strip():
            print("   %7.2f %7.2f %s" % (seg["start"], seg["end"], seg["text"].strip()))
    S = norm_tokens(" ".join(EXTRA_BEATS))
    opening, i0 = S[:6], 0
    for i in range(max(0, len(T) - len(opening)) + 1):
        if sum(i + k < len(T) and T[i + k][0] == opening[k] for k in range(len(opening))) >= len(opening) - 1:
            i0 = i
    blocks = difflib.SequenceMatcher(None, S, [t[0] for t in T[i0:]], autojunk=False).get_matching_blocks()
    hits = [i0 + b + k for a, b, n in blocks for k in range(n)]
    j0 = max(hits) if hits else len(T) - 1
    while j0 + 1 < len(T) and T[j0 + 1][1] - T[j0][2] < 0.6:
        j0 += 1
    return T[i0][1], T[j0][2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--main", required=True)
    ap.add_argument("--extra", required=True)
    ap.add_argument("--cut", type=float, default=113.0, help="second of the main take where the extra goes in (a pause)")
    ap.add_argument("--main-crop", default="0:170:1620:720", help="x:y:w:h of the main picture")
    ap.add_argument("--extra-crop", help="x:y:w:h of the extra picture (default: centre, same shape)")
    ap.add_argument("--extra-start", type=float, help="override: second of the extra file where the read starts")
    ap.add_argument("--extra-end", type=float, help="override: second of the extra file where the read ends")
    ap.add_argument("--whisper-model", default="mlx-community/whisper-large-v3-turbo")
    ap.add_argument("--out", default=str(HERE / "out" / "work" / "spliced-take.mov"))
    args = ap.parse_args()
    main_take, extra = Path(args.main).expanduser(), Path(args.extra).expanduser()
    work = Path(args.out).parent
    work.mkdir(parents=True, exist_ok=True)

    full = probe_duration(extra)
    found = find_read(extra, work, args.whisper_model)
    a, b = (max(0.0, found[0] - 0.3), min(full, found[1] + 0.4)) if found else (0.0, full)
    if args.extra_start is not None:
        a = args.extra_start
    if args.extra_end is not None:
        b = args.extra_end
    length = b - a
    video = has_video(extra)
    print("  extra: using %.2fs to %.2fs of %s (%.2fs), %s" % (a, b, extra.name, length, "with picture" if video else "sound only, inset hidden"))

    mx, my, mw, mh = args.main_crop.split(":")
    shape = "scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,setsar=1,fps=30,format=yuv420p" % (W, H, W, H)
    vmain = "crop=%s:%s:%s:%s,%s" % (mw, mh, mx, my, shape)
    if args.extra_crop:
        ex, ey, ew, eh = args.extra_crop.split(":")
        vextra = "crop=%s:%s:%s:%s,%s" % (ew, eh, ex, ey, shape)
    else:
        vextra = shape
    loud = "aresample=48000,aformat=channel_layouts=mono,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000"
    fade = 0.06
    graph = [
        "[0:v]split=2[m1][m2]", "[0:a]%s,asplit=2[a1][a2]" % loud,
        "[m1]trim=0:%.3f,setpts=PTS-STARTPTS,%s[v0]" % (args.cut, vmain),
        "[m2]trim=start=%.3f,setpts=PTS-STARTPTS,%s[v2]" % (args.cut, vmain),
        "[a1]atrim=0:%.3f,asetpts=PTS-STARTPTS,afade=t=out:st=%.3f:d=%.2f[s0]" % (args.cut, args.cut - fade, fade),
        "[a2]atrim=start=%.3f,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=%.2f[s2]" % (args.cut, fade),
        "[1:a]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,%s,afade=t=in:st=0:d=%.2f,afade=t=out:st=%.3f:d=%.2f,apad=whole_dur=%.3f,atrim=0:%.3f[s1]" % (
            a, b, loud, fade, length - fade, fade, length, length),
    ]
    inputs = ["-i", str(main_take), "-i", str(extra)]
    if video:
        graph.append("[1:v]trim=%.3f:%.3f,setpts=PTS-STARTPTS,%s[v1]" % (a, b, vextra))
    else:
        inputs += ["-f", "lavfi", "-t", "%.3f" % length, "-i", "color=c=black:s=%dx%d:r=30" % (W, H)]
        graph.append("[2:v]format=yuv420p,setsar=1[v1]")
    graph.append("[v0][s0][v1][s1][v2][s2]concat=n=3:v=1:a=1[v][a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(graph), "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-r", "30", "-c:a", "pcm_s16le", args.out], check=True)
    total = probe_duration(args.out)
    info = {"cut": args.cut, "insert_start": args.cut, "insert_end": args.cut + length, "audio_only": not video,
            "extra_used": [a, b], "duration": total}
    (work / "splice.json").write_text(json.dumps(info, indent=2) + "\n")
    print("  wrote %s (%.2fs, insert at %.2fs to %.2fs)" % (args.out, total, args.cut, args.cut + length))
    hide = "" if video else " --inset-hide %.2f:%.2f" % (args.cut, args.cut + length)
    print("\nNext:\n  python3 presentation/video/build_video.py --take %s --extra-beats --hflip --hold 1.5 --crop 0:0:%d:%d --pip-width 560 --speed auto%s --name veritybench-demo-v2.mp4" % (
        args.out, W, H, hide))


if __name__ == "__main__":
    main()
