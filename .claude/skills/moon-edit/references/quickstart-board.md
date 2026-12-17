# Quickstart: an iPad board reel (board mode)

The creator draws on the iPad (e.g. Freeform) and talks to the camera. Layout: board on top, captions on the white band,
face at the bottom. Tools and a recording guide for the creator: `formats/ipad-board/`. The pipeline is walk mode
(`quickstart-walk.md`): the layout is pre-composed into a 1080x1920 video that walk mode shows full-bleed, and the spec
sets `"theme": "light"`. Read `quickstart-walk.md` for anything not below.

## Steps (times measured on an 8.3 min Zoom source that became a 113 s reel)

1. **Source.** Zoom share link + passcode from the user: `ZOOM_PASSCODE='...' bash formats/ipad-board/zoom_fetch.sh '<url>' projects/<slug>/raw/source.mp4` (the link and passcode never go into any file).
   A local file: put it in `projects/<slug>/raw/`. Two files (iPad screen recording + camera, synced on a clap) are what `RECORDING.md` asks for; that input is NOT built yet (see `formats/ipad-board/README.md`).
2. **Look before you plan.** Contact sheet (`fps=1/10,scale=480:-1,tile=5x10`), one full frame, the webcam box crop over time (it can move; in a default Zoom layout it sits at x 1600-1920, y 0-180 with a name tag at the bottom). Note the Zoom-menu stretch (cut it).
3. **First read:** 16 kHz wav, `tools/window_asr.py` (about 4x real time on a 4-core CPU: 35 min for 8.3 min; say so up front). Idea map -> the user's yes and the target length.
4. **Layout pick:** `python3 formats/ipad-board/mockups.py <frame.png> <out>` and show the PNGs. Do not suggest a layout that makes a Zoom thumbnail face big without saying it will be soft (3.4x upscale).
5. **Compose:** `bash formats/ipad-board/compose_board.sh <source.mp4> projects/<slug>/raw/composed.mov` (override `BOARD`, `FACE`, `BOARD_Y`, `FACE_Y`, `PAGE` for another setup; check one composed frame: webcam box must not show inside the board crop, no name tag sliver at the face band's bottom edge). Then `run.py projects/<slug> master --takes projects/<slug>/raw/composed.mov`.
6. **Cut plan.** Zoom gates pauses to about -88 dB, so speech bursts are exact: `python3 formats/ipad-board/speech_bursts.py projects/<slug>/work/source.16k.wav <asr.json> <from> <to>`. Segment boundaries at burst edges; inside a burst only at a `tools/envelope.py` dip. `edl-plan.json` with `noise_db -50` (build_edl then shortens the drawing pauses inside each segment). Run `tools/build_edl.py <proj>` (no `--render`) to see the length before rendering; slow speech with fillers runs long (a ~90 s plan of 8 beats came out at 113 s).
7. `run.py <proj> edl`, then `asr` and `face` (face only feeds the unused chin track; captions are fixed). **Read every segment's words in the cut ASR** (map words to `edit-decisions.json` keeps): this is how a dangling word or a clipped last word is found. Fix with envelope dips, `edl --force`, `asr --force`.
8. Unclear words: `tools/join_check.py projects/<slug>/assets/source.mov tests.json` (source times). A tie stays a guess: caption one, list it in VERIFY.md and the delivery message. Leave a number out of the captions if the audio does not support it and put the user's stated fact in the post caption.
9. `script.txt` + `spec.json`: `"theme": "light"`, `"fonts": {"set": "onest", "accent": "#005DEB"}`, `captions.fixed_from_bottom 0.505` (row 1 at y 918, row 2 below, clear of the face band at 1180), two-row captions on the key term of each line (`row2`), Apple emoji on row-2 captions, CTA lockup `top 890`. `photos.json` for the emoji (`-fe0f` in the URL for ✍️ 🗺️ 🗓️, not in the file name).
10. `align build lint`, `peek --at ...` at every beat; look for a row-2 word split from its pair by a pause (e.g. "AI | OS": pin the first word up to the second, `AI@19.10-20.30`).
11. `render encode qa --sync 12 --version N` in the background (~6 min render for 113 s). **The QA picture-sync line reads low (e.g. 7/12) in this layout**: its crop is the near-static board, where 0/±1 tie. Re-check on the face band (crop y 1180-1660); expect 0 or 0/+1 ties (25 fps source made 30 fps).
12. Look at the delivered frames (first 2.5 s, end card), `ship`, VERIFY.md, post-caption.md if asked, then hand the file to the user.
