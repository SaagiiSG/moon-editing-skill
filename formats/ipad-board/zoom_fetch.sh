#!/bin/bash
# Download a Zoom cloud recording (share link + passcode) to <dest.mp4>. Never commit the link or passcode.
# usage: ZOOM_PASSCODE='...' bash formats/ipad-board/zoom_fetch.sh '<share-url>' <dest.mp4>
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; URL="$1"; DEST="$2"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
NODE_PATH="$(npm root -g)" node "$HERE/zoom_fetch.js" "$URL" "$W"
mkdir -p "$(dirname "$DEST")"
curl -sS -L -b "$W/cookies.txt" -e 'https://zoom.us/' \
  -A 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36' \
  -o "$DEST" -w 'http %{http_code}, %{size_download} bytes\n' "$(cat "$W/video_url.txt")"
ffprobe -v error -show_entries format=duration:stream=codec_type,width,height,r_frame_rate -of compact "$DEST"
