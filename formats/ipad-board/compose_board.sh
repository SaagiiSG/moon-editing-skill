#!/bin/bash
# Board-mode layout: iPad board on top, white band for captions, the speaker's webcam at the bottom, 1080x1920.
# Input today: ONE Zoom recording of the iPad screen share with the webcam as a small box (top-right).
# Every crop is in SOURCE pixels and can be overridden from the environment; the defaults fit a 1920x1334, 25 fps Zoom file.
#   BOARD=w:h:x:y   board crop (default 1700:1050:0:190: left of the Freeform palette at ~1718, below the webcam box + toolbar, above the zoom label)
#   FACE=w:h:x:y    webcam crop (default 320:142:1600:0: stops above the Zoom name tag)
#   PAGE=0xFDFDFD   page colour = the Freeform paper, so the board edges vanish
#   BOARD_Y=200 FACE_Y=1180   where they sit (board 0.635x -> 1080x667; face ~3.4x -> 1080x480, soft). Captions go between (spec fixed_from_bottom 0.505).
# Find the crops on a frame first: ffmpeg -ss 300 -i src.mp4 -frames:v 1 f.png, then look (palette, toolbar, webcam box, name tag move between setups).
# usage: bash formats/ipad-board/compose_board.sh <source.mp4> <out.mov>
set -euo pipefail
SRC="$1"; OUT="$2"
BOARD="${BOARD:-1700:1050:0:190}"; FACE="${FACE:-320:142:1600:0}"; PAGE="${PAGE:-0xFDFDFD}"; BOARD_Y="${BOARD_Y:-200}"; FACE_Y="${FACE_Y:-1180}"
IFS=: read -r BW BH _ _ <<< "$BOARD"; IFS=: read -r FW FH _ _ <<< "$FACE"
BOARD_H=$(( 1080 * BH / BW )); FACE_H=$(( (1080 * FH / FW + 1) / 2 * 2 ))   # 667 and 480 for the defaults
FPS=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$SRC")
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$SRC")
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
python3 - "$W" "$PAGE" <<'PY'
import sys
from PIL import Image
c = int(sys.argv[2], 16); rgb = ((c >> 16) & 255, (c >> 8) & 255, c & 255)
for name, h, rev in (("fade_top", 36, True), ("fade_bot", 90, False)):   # soft top/bottom edge on the board
    im = Image.new("RGBA", (1080, h))
    for y in range(h):
        a = int(255 * (y / (h - 1)) ** 1.4); a = 255 - a if rev else a
        for x in range(1080): im.putpixel((x, y), rgb + (a,))
    im.save(f"{sys.argv[1]}/{name}.png")
PY
mkdir -p "$(dirname "$OUT")"
ffmpeg -v error -y -i "$SRC" -loop 1 -i "$W/fade_top.png" -loop 1 -i "$W/fade_bot.png" -filter_complex "
color=c=${PAGE}:s=1080x1920:r=${FPS}[bg];
[0:v]split=2[a][b];
[a]crop=${BOARD},scale=1080:${BOARD_H}:flags=lanczos[board];
[b]crop=${FACE},scale=1080:${FACE_H}:flags=lanczos,unsharp=5:5:0.6:5:5:0[face];
[bg][board]overlay=0:${BOARD_Y}:shortest=1[x1];[x1][1:v]overlay=0:${BOARD_Y}:shortest=1[x2];[x2][2:v]overlay=0:$(( BOARD_Y + BOARD_H - 90 )):shortest=1[x3];[x3][face]overlay=0:${FACE_Y}:shortest=1,format=yuv420p[v]" \
  -map "[v]" -map 0:a -c:v libx264 -crf 14 -preset medium -c:a pcm_s16le -t "$DUR" "$OUT"
echo "wrote $OUT (board 1080x$BOARD_H at y $BOARD_Y, face 1080x$FACE_H at y $FACE_Y); next: run.py <proj> master --takes $OUT"
