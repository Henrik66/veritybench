#!/bin/zsh
# One command for the final video: record the deck again, then the opening clip, solo inset, cleaned
# audio and captions. Needs out/work/spliced-take.mov from splice_take.py. Takes about 4 minutes.
set -e
cd "$(dirname "$0")"
EXTRA=$(ls ~/Downloads/Movie\ on\ 12-5-26*.mov | tail -1)
CLIP=${CLIP:-/private/tmp/claude-501/s/575189718106/scratchpad/verity-v2/media/v1.mp4}
python3 build_video.py --take out/work/spliced-take.mov --extra-beats --hflip --hold 1.5 --crop 0:0:1620:720 --pip-width 560 \
  --speed auto --inset-hide 113.00:127.80 --cues out/work/final-cues.json --name veritybench-demo-final-base.mp4 2>&1 | grep -v "^   [ x] " | sed -n '/Recording/,$p' | cut -c1-150
python3 finalize.py --clip "$CLIP" --extra "$EXTRA" 2>&1 | grep -v "^  *[0-9]* " | tail -8
