#!/usr/bin/env python3
"""Make stand-in voice files with the macOS `say` command, to test the pipeline without the speakers.

    python3 presentation/video/make_placeholder_audio.py
    python3 presentation/video/build_video.py --audio-dir presentation/video/out/placeholder-audio --name placeholder-demo.mp4

It writes to out/placeholder-audio/ and never touches audio/.
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_video import SPEAKERS  # noqa: E402

VOICES = {"arsh": "Daniel", "henrik": "Reed (English (US))", "pranav": "Karen"}
RATE = "185"   # words per minute

out = Path(__file__).resolve().parent / "out" / "placeholder-audio"
out.mkdir(parents=True, exist_ok=True)
for name, beats in SPEAKERS:
    text = " [[slnc 1000]] ".join(beats)
    aiff = out / (name + ".aiff")
    subprocess.run(["say", "-v", VOICES[name], "-r", RATE, "-o", str(aiff), "[[slnc 600]] " + text + " [[slnc 500]]"], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(aiff), str(out / (name + ".wav"))], check=True)
    aiff.unlink()
    print("wrote", out / (name + ".wav"))

# One synthetic camera take: the three voices in one file with dead air at both ends, over a moving
# test pattern at 60 fps. Stands in for the phone video.
take_dir = out.parent / "placeholder-take"
take_dir.mkdir(parents=True, exist_ok=True)
take = take_dir / "take.mov"
subprocess.run([
    "ffmpeg", "-y", "-v", "error",
    "-i", str(out / "arsh.wav"), "-i", str(out / "henrik.wav"), "-i", str(out / "pranav.wav"),
    "-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=60",
    "-filter_complex",
    "[0:a]aresample=48000,adelay=2000:all=1,apad=pad_dur=0.7[a0];[1:a]aresample=48000,apad=pad_dur=0.7[a1];"
    "[2:a]aresample=48000,apad=pad_dur=2.5[a2];[a0][a1][a2]concat=n=3:v=0:a=1[a]",
    "-map", "3:v", "-map", "[a]", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "160k", "-shortest", str(take)], check=True)
print("wrote", take)
