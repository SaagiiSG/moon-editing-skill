# Format: iPad board reels ("board mode")

The creator draws on the iPad (e.g. Apple Freeform) and explains while talking to the camera. Reel layout: **board on top, captions on the white band in the middle, face at the bottom**, 1080x1920.

| File | What |
| --- | --- |
| `RECORDING.md` | For the creator: how to record one so it is sharp and quick to cut |
| `zoom_fetch.sh` + `zoom_fetch.js` | Download a Zoom cloud recording from a share link + passcode the user gives you (headless Chromium; yt-dlp failed) |
| `compose_board.sh` | Builds the vertical layout video from the Zoom recording (crops overridable; defaults fit a 1920x1334 Zoom file). Its output is the `--takes` input of `run.py master` |
| `speech_bursts.py` | Map of speech bursts with the ASR words inside each: where to put segment boundaries |
| `mockups.py` | Layout mockups on a real frame (A centred / B follow-the-pen / C split, C flipped) to show the creator before building |

The editing steps (commands, spec, checks): `.claude/skills/moon-edit/references/quickstart-board.md`. The rules learned: `lessons.md`, section "Board-mode reels".

## Not built yet

- **Two-file input** (iPad screen recording + a separate camera file, synced on a clap): what `RECORDING.md` recommends. `compose_board.sh` takes one Zoom file today; for two files it needs a second input, an audio cross-correlation offset, and a face crop from the camera file. Check the sync with `tools/qa_walk_sync.py`-style frame matching on the face band.
- **Follow-the-pen zoom** (layout B): a 1:1 window that pans to the newest strokes (frame-difference of the board).
