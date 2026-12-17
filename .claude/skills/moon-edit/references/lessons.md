# Lessons (each one cost time; follow them)

Add to this file whenever the user gives a note on a draft or a step goes wrong. Format: rule, then why.

## Walk-mode reels (read this first, the rest is older)

Commands and spec template: `quickstart-walk.md`. These are the rules that cost renders or the user's trust.

- **Look:** captioned walk-and-talk reels performed far better than card-heavy motion-graphic reels. Default to walk mode (full-bleed face, house captions, small real logos, Apple emoji, dim-and-draw graphics only when the idea needs a picture). Card mode is the older look.
- **Storyboard first, then the user's "proceed" is the go.** If they approve without answering each question, build with the picks you stated and say which picks you used in the delivery message and in VERIFY.md.
- **Cut boundaries:** choose them in loudness dips (`tools/envelope.py`), then run the ASR on the cut and read the first and last words (a first cut can clip the first word and lose the last words). A requested cut length may be wrong by physics: a "cut 1 sec" became 0.83 s because 1.00 s would clip the previous sound; say so plainly.
- **Dead air survives `edl` when the room tone sits above `noise_db`** (room tone -36 to -42 dB vs `noise_db -38` kept 1.0-2.8 s gaps while VERIFY.md wrongly said pauses were trimmed). After `edl`, list the speech bursts and gaps of `assets/aroll.mov` (loudness > -31 dB, gaps > 0.6 s) and cut gaps over 1 s by splitting the segments, leaving about 0.3 s.
- **"Cut the speech mistakes" with no list:** a false start shows as a short isolated burst (0.1-0.5 s) beside a 0.7 s+ gap, or as a repeated word in the captions. Never trust the ASR text around a restart: it invented "сургалтын" and dropped a soft "ерөөсөө". Decide each cut point with `tools/join_check.py` (likelihood of the words after the cut with and without the suspect word), build, re-run `asr`, read the joins, and list every cut with its old timestamp in the delivery message so the user can undo one.
- **ASR word times are stretched across pauses** ("сонортой[7.18-11.56]": one word spanning a 4 s gap), so never take a gap or a cut point from them; take it from the loudness (`tools/dead_air.py`). Two ASR runs of the same clip often disagree on a word: score both on the same slice with `join_check.py` and use the winner, or leave the word out and flag it (the likelihood only ranks your guesses; it cannot invent a word the model does not know).
- **A spec key that is also a layout key breaks silently:** `gfx` `left` is the x position, so `"left": "эхнээс"` produced `left:эхнээсpx` and a bar glued to the screen edge; found only by looking at the peek. Label keys are `label_left|right|mark`.
- **A script that skips a stumbled word makes `align` match the next words to the stumble** (captions 0.6 s early). Pin the following words with `word@start-end` from the envelope/ASR.
- **Numeric gfx / B-roll times do not follow a recut:** remap them old edited -> raw -> new edited through `edit-decisions.json` `keeps[]` (or anchor them to words), and shift the `word@start-end` pins in `script.txt` the same way.
- **Outdoor audio:** wind floor is -20 to -30 dB: `noise_db -30`, measure first. The -34 / -38 dB silencedetect advice is for quiet rooms only. Expect the wind floor to step a few dB at a join.
- **Words the ASR cannot read:** leave them out of `script.txt` or pin them `word@start-end` (edited-timeline seconds read from the envelope). Word timings inside garbled stretches are unreliable. Pins shift when the cut changes.
- **ASR cannot hear English words** ("files and folder" -> "эя"/"файзен фолтер"). What the speaker says they said wins; show keywords as lockups so no word timing is needed. Never state "they do not say X" from the ASR alone.
- **Stock Whisper large-v3 in English on Mongolian audio hallucinates** ("I'm not sure if I can do it on YouTube"). Never use it to find words.
- **Lockup keyword = the user's comment keyword and may differ from the speech** (e.g. "folders" over a different spoken phrase, on the user's explicit call). Do it, note it in VERIFY.md and the post caption, do not argue.
- **Measure every big lockup word** in the browser (limit 831 px; a 9-letter caps word can reach 875 px). Thin italic Cormorant needs big sizes (280 px) and is the least legible element.
- **Dim-and-draw:** walk mode has no z-index (stacking = DOM order; `data-track-index` does nothing). `GFX_CSS` sets dim 1, graphics 2, photos 4, captions/lockups 6. Strokes use `stroke-dasharray:1 2` (a `1` leaves a round-cap dot). Free band above the speaker's hair is only 150-250 px, hence the dim.
- **Always `peek` before a render and look at frames of the DELIVERED file after.** Layout bugs (dim over captions, dots, an orphan "л") were found only by looking.
- **`run.py qa --sync N` works in walk mode** (`tools/qa_walk_sync.py`). After touching `mgl/walk.py`, `lines.py` or `fonts.py`, rebuild a finished walk-mode project and check it comes out identical.
- **Container:** a restart kills background jobs; a "completed" notice may only mean the wrapper shell exited (check `pgrep` and the log); foreground waits over 590 s go to the background; use `python3 -u` for logs; no scipy, use numpy; Playwright is Node-only (`NODE_PATH=$(npm root -g) node`); the first Edit/Write of a file needs a Read.
- **When the user picks a draft** ("save the 4th, drop the rest"): keep only that mp4 in `exports/<slug>/` and remove the others.
- **Post caption:** write it from the reviewed `script.txt`, in the speaker's language, English words Latin, keyword line, screenshot credit (source + licence), and a list of your assumptions at the bottom.
- **Photos/screenshots:** fetch as served (licence MIT/CC noted in `photos.json`), never generate; credit in the caption; a screenshot that could state something the speaker did not say is not allowed (ask the user for their own screenshot instead).
- **Report with exact numbers and what is unverified** (loudness, true peak, sync samples, uncaptioned seconds). When you find your own error mid-session (a wrong claim, "11" vs "13" sync samples), correct it in VERIFY.md and tell the user.

## Board-mode reels (iPad drawing; commands in `quickstart-board.md`)

- **Layout: board on top, captions on white, face at the bottom.** Even when the Zoom face is a soft 3.4x upscale: say the softness once, then build it if the user still wants it.
- **Same font pair on white:** keep the onest set on every reel. On white, `#6FA8FF` is 2.3:1; use a darker blue of the same hue, not a dark band: `#005DEB` (5.3:1), `"theme": "light"` (dark text, no glow).
- **Unexplained terms can be on purpose** (a hook to get people to a lesson or a call). Ask once; do not flag them again, and do not explain them in the post caption.
- **Give honest time estimates for Mongolian ASR on a CPU** (~4x real time: 35 min for 8.3 min). Calling it 20 min and running 35 costs trust.
- **A plan's length estimate from word times is optimistic** for slow, filler-heavy speech: run `build_edl.py` without `--render` and give the user the measured length before the render (90 s plan + payoff = 113 s).
- **ASR word times drift up to ~1.5 s across drawing pauses**, so a dip chosen from word times can land between the wrong words. Read each segment's words in the cut ASR before writing the script.
- **QA picture sync is misleading here** (static board in its crop); check on the face band.
- **Zoom fetch:** yt-dlp's Zoom extractor failed; the headless-Chromium passcode flow works (`formats/ipad-board/zoom_fetch.sh`). The signed video URL expires; refetch from the share link.

## Footage

- **iPhone clips are HLG HDR (10-bit, bt2020, arib-std-b67).** Tone-map before anything else, or the reel
  comes out washed out. `make_master.py` uses zscale + `tonemap=mobius:param=0.3`, which looks natural on
  skin. A plain transfer conversion blows out faces.
- iPhone video is very slightly VFR (29.998). Force `fps=30` and trim to whole frames so take offsets are exact.
- Rotation comes from the display matrix (rotation=90). ffmpeg auto-rotates on decode, giving 1080x1920.
- Screen recordings from a Retina Mac are 2940x1912 @ 60 fps. Crop in source pixels at panel ratio
  (1080x880 → 1.2273). The macOS menu bar takes the top ~66 px at times; crop it out.
- Fast scrolls through a section can last < 0.5 s. Don't slow them past ~0.6x (60 fps source starts to
  judder). Play the real scroll at 0.6x, then hold the frame where the section fills the panel, with a
  push-in. Mark `heldFrame` in the footage ledger.
- Check every second of a screen recording for personal data (names, phones, emails in forms), file
  pickers, desktop sidebars, and unrelated sections (an FAQ sliding in at the end of a shot).

## Transcription and cutting

- Local transcription works well **for English**: faster-whisper large-v3, int8, CPU. (Mongolian: see below.) About 2–3 min for a minute of audio on 4 cores.
  The model (~3 GB) comes from Hugging Face on first use.
- The PyAV version installed alongside faster-whisper breaks `decode_audio` (`metadata_errors` TypeError).
  `tools/transcribe.py` reads 16 kHz WAV with `wave` and passes a numpy array instead.
- **Whisper word timestamps absorb pauses** (one word can span 2.5 s). Never pick cut points from word
  gaps. Use silencedetect (−38 dB in a quiet room, ≥0.18 s; outdoors measure the floor first, see the walk-mode section) and loudness envelopes (`tools/envelope.py`).
- silencedetect reports silence_end ~60 ms after the real onset. Leave more of the kept pause before the
  next word (`pre_share` 0.45), or plosive onsets get tight.
- Trimmed pauses keep 0.18 s (0.26 s after a ≥0.9 s pause). Tails like a fading "s" can still sit at −48 dB
  past the detected silence start; extend the segment end there.
- **Always re-transcribe the rendered cut.** The first pass smoothed over "and the AI does this math… and
  AI does its magic" and a repeated "of their car". Only the re-ASR of the cut showed them.
- Quiet speech gives run-to-run ASR differences ("want the same" → "want to sing"). If there's no cut within
  ~1 s, it's ASR, not damage. Captions come from the reviewed `script.txt`, never raw ASR.
- Render the cut in **one ffmpeg pass** with frame-exact trims (`trim=start_frame/end_frame`). Never
  encode segments separately and concatenate; that drifts lip sync.
- A useful habit for the speaker: say **"cut"** out loud to mark a retake. Search the raw ASR for "cut" and treat each
  one as the end of an abandoned take; keep the take after the last "cut" for that line.
- Two silences split by a 20 ms blip can each fall under `min_pause` and leave a 0.5 s gap untrimmed
  ("I … gave myself"). Look for adjacent sub-threshold silences and split the segment by hand.
- `tools/align_words.py` clamps each word into the keep holding its midpoint. A short word right after a
  join can land in the keep *before* the cut ("the" before "video you're watching"), and a short word before
  a join can collapse to 40 ms. Check the words on both sides of every join and re-anchor them from the
  loudness envelope (pin them `word@start-end` in `script.txt`).
- Whisper's first pass on a fresh model download prints nothing for minutes (download, then the first 30 s
  window). It isn't stuck; check CPU time before restarting it.

## HyperFrames composition

- Browser: in a cloud session the hook exports `HYPERFRAMES_BROWSER_PATH`. The layout differs by image:
  `/opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell` or the
  older `.../chrome-linux/headless_shell`. A 1 s 1080x1920 test composition rendered 30 frames in 3.2 s.
- Keep `data-start="0"` on the root composition. The kit's `scripts/preflight.mjs` calls that a blocker when
  videos have data-start, but HyperFrames 0.7.109 lint exempts the root and renders play fine (verified).
- Videos must sit in **non-timed** wrappers. Animate the wrapper (push-ins, layout moves), never the video.
- Captions: each chunk starts 2 frames before its first word, **but never before the previous chunk's last
  word ends**. Otherwise same-track clips overlap and lint fails.
- A strike-through bar: put it inside the word's span with `left/right` insets. A `:not(#id)` rule outranked
  the id rule and gave two strikes zero width.
- One long speaker `<video>` plus GSAP `tl.set` layout changes at cut times (split / face / punch-in) keeps
  lip sync exact. Measured offset 0 frames at 8 points.
- A 60 s 1080x1920 reel renders in ~4.5 min at standard quality (138 MB). Deliver a 2-pass share copy
  with the audio copied (`encode` sizes it to about 47 MB).
- A `<video>` clip whose `data-duration` ends exactly on a cut still shows on the cut frame. End inset
  (picture-in-picture) clips one frame early, or the old clip flashes over the next scene for a frame.
- Two `tl.set` calls meant for "the same" frame can run in the wrong order when one time is rounded
  (24.833) and the other isn't (24.833333): the hide lands after the show and the element never appears.
  Put the show at `max(start + 0.02, t)` or use one rounding everywhere.
- `tl.fromTo` / `tl.from` render their start state immediately at build time. For anything visible on
  frame 0 with a CSS initial state (e.g. a dim timer), pass `immediateRender:false`.
- Live text (countdowns, counters, scrambles) works with a proxy tween + `onUpdate` writing `textContent`,
  seeded by frame index for scrambles. Deterministic and renders correctly (verified frame by frame).
- `tools/qa_checks.py` lip sync compares unscaled frames, so a push-in on face shots reports a false ±1.
  Either keep face shots static or check with the layout transform modelled (split shift, push scale);
  that check gave offset 0 everywhere.
- Use `run.py <proj> peek --at t1,t2,…` (HyperFrames snapshot) for a quick look at graphics before a full render
  (~1 min for 30 frames vs ~6 min to render).

## Sound

- Voice chain: highpass 80 Hz, light compression, two-pass loudnorm to −16 LUFS / −1.5 dBTP. Measure on the
  delivered file.
- SFX only on visible actions (slider sweep, photo drop, UI clicks, strikes, nodes landing), peaks −20 to
  −26 dBFS, with varied sounds. No whoosh on every cut.
- Music: only tracks the user supplies or approves and has rights to. Music files inside other kit projects belong to those projects.

## Mongolian speech, fonts and environment

- **Stock Whisper large-v3 is not usable for Mongolian.** Language detection was right (mn, 92-95 % in every 30 s
  window) but the text was largely garbled. Use `tools/setup_mn_asr.sh`: `bayartsogt/whisper-large-v2-mn-13`
  converted to CT2 int8 (self-reported Common Voice 11 WER 20 %, CER 6.6 %, unverified; casual speech is worse).
  That output was readable and let us follow the argument. It is still not a transcript to trust blindly.
- **Do not run the Mongolian model through the transformers fp32 pipeline.** 20+ min on 2.5 min of audio, no progress
  output, 9.8 GB RAM. Convert to CT2 instead (about 15 s).
- **Use `temperature=0.0` (no fallback) for the Mongolian model.** With the default fallback list a 12 s clip ran 5+
  min without finishing; with temperature 0 the same clip took about a minute and gave 36 timed words. `tools/transcribe.py`
  sets it for `ASR_LANG=mn`. A 120-token cap truncated a window mid-word: don't cap.
- The model hallucinates over trailing silence ("аааа..."), and a segment that ends on a 30 s window boundary can end
  mid-word or mid-character. Re-transcribe only the kept cut for captions.
- ASR renders English words in Cyrillic (AI -> "эя", "эй ай"; page -> "пэйж"; comment -> "коммент"). Captions restore
  English words in Latin script. **House rule: English words are English, all of them: hype, peak, skill, career,
  business as well as AI, page, comment, usage** (`mgl/lexicon.json`). "Keep the ASR as it is" means the *words* are
  right, not that the Cyrillic spelling should go on screen. Mongolian words stay Cyrillic. Genuinely borderline
  loanwords (процесс, пост): leave them and list them in the delivery message so the user can flip them.
- Numbers and dates differ between models (the stock pass heard "2020", the Mongolian fine-tune "хорин долоон он" = 2027).
  Don't put a number or money claim on screen that you could not read clearly; ask.
- **Fonts for Mongolian:** Space Grotesk has no Cyrillic. Inter's Google Fonts `cyrillic` subset lacks Ө ө Ү ү; those
  are in `cyrillic-ext` (verified with fontTools). Load `cyrillic`, `cyrillic-ext` and `latin` woff2 with unicode-range.
  Instrument Serif has no Cyrillic at all (0 of 70 Mongolian letters).
- Kit install: `npm install --ignore-scripts`. The default install can fail at onnxruntime-node's postinstall (its binary
  download was blocked by the cloud proxy). The render path doesn't need it (verified).
- Two heavy jobs at once (ASR + master encode) on 4 cores roughly doubled both. Run them one at a time.
- Foreground `sleep` is blocked in Claude Code; wait with `until <check>; do sleep 5; done` and `run_in_background: true`.
- **Re-listen in short windows where the transcript is garbled.** The kept-cut-only pass (100 s, four 30 s windows) read far
  better than the full-file pass. It still dropped the key sentence of the video (about 8 s inside one window), and a
  14.5 s clip around it recovered it. Word times near a window edge drift (one word got 10 s), so use them for the idea map,
  not for cuts; align again before building. `tools/window_asr.py` does overlapping short windows for this.
- Storyboard before build: render the look as HTML frames (Playwright) and show them as a board page. White text
  in an SVG tag wider than its rect disappears on a white card: size tags and labels from the text length.
- Check the delivered file, not only the composition: pull frames from the share copy, run ebur128 for loudness and true
  peak, and say plainly which checks were not re-run after a small change.
- **Pick fonts by what the files contain, not by looks.** Mongolian needs Ө ө Ү ү. Read the glyph coverage from the font file (fontTools,
  plus brotli for woff2) before putting a font in a pairing: Playfair Display and Unbounded failed it, Fraunces and DM Sans have no
  Cyrillic at all. `python3 -m mgl.fonts report` shows the table. Fonts are fetched from Google Fonts on demand and never committed.
- **A reel build with more than four cards needs track indexes above the fixed layers.** Cards 5+ collided with captions (7), CTA (8),
  gradient (9) and the selection frame (12) and failed lint. Cards 1-4 keep `3+i` so older reels stay byte-identical; later cards use `20+i`.
- **Look at real frames of a full reel, not only the gallery.** The gallery showed the checklist fine; the reel build showed ticked rows with
  no text, because the hard-kill regex treated `opacity:0.45` as `opacity:0`. Contact-sheet a stress reel after touching `build.py`.
