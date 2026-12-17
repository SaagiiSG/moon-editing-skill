# Quickstart: a walking-and-talking reel (walk mode)

Read this INSTEAD of `motion-graphic-libraries/README.md` (15 KB) and instead of re-deriving the flow. Start from the
`spec.json` skeleton below. Captioned walk-and-talk reels tend to beat card-heavy motion-graphic reels, so walk mode is
the default look.

## Steps (each is one command; times are for a 70 s reel on 4 CPU cores)

0. Env: `MOON_KIT` (default `vendor/herk-edit-kit`), `HYPERFRAMES_NO_TELEMETRY=1`, `HYPERFRAMES_BROWSER_PATH`. In a
   Claude Code cloud session the SessionStart hook sets them (else `CLAUDE_CODE_REMOTE=true .claude/hooks/session-start.sh`).
   Mongolian ASR once per machine/container: `tools/setup_mn_asr.sh` (2 min + 6 GB).
   After a container wipe the git-ignored assets are gone: put the raw back (step 1) and run
   `python3 tools/fetch_photos.py projects/<slug>` (screenshots, Apple emoji); fonts and gsap come back on `build`.
1. Raw: the user's file in `projects/<slug>/raw/<name>.mp4`.
2. `run.py projects/<slug> master --takes projects/<slug>/raw/<file>` (30 fps CFR, SDR tone-map). `run.py` = `python3 motion-graphic-libraries/run.py`.
3. First read for the idea map: 16 kHz mono wav of the raw, `python3 tools/window_asr.py w.wav out.json 14 10` (about 1x real time; two heavy jobs at once slow each other 2x). Idea map -> the user's "go". If they want a storyboard: HTML frames from real footage.
4. `edl-plan.json` (segments + removed + params), then `run.py <proj> edl`. **Outdoors on a quiet day `edl` trims almost nothing (room tone -31 to -41 dB): run `python3 tools/dead_air.py <slug> -31 0.9 0.18 0.22 <start> <end>` first, put its segments into `edl-plan.json`, and look for restarts by hand (repeated word with a pause between).** Outdoors `noise_db -30` (wind floor is -20 to -30 dB); indoors about -34. Choose boundaries in loudness dips with `python3 tools/envelope.py <file> t0 t1`, never at ASR word gaps.
   Edited <-> raw time: `assets/edit-decisions.json` `keeps[]` (edited = raw - sourceStart + start).
5. `run.py <proj> asr` and `run.py <proj> face` (parallel is fine; ASR ~1x real time). **Read the first and last words of the cut in that ASR before trusting the boundaries** (a first cut can clip the first word and drop the last words).
6. Write `script.txt` (reviewed words, one sentence per line, English words in Latin; a word you cannot read: leave it out, or pin it `word@start-end` in edited-timeline seconds taken from the envelope) and `spec.json`.
   What the speaker says they said beats the ASR: it cannot hear English words ("AI" came out as "эй ай").
7. `run.py <proj> align face build lint`, then **`run.py <proj> peek --at t1,t2,...`** at every title / graphic / join / CTA time and Read `snapshots/contact-sheet.jpg` (layout bugs show up here, before a 5 min render).
8. Render in the background: `(nohup python3 -u motion-graphic-libraries/run.py projects/<slug> render encode qa --sync 12 --asr --version N > /tmp/log 2>&1 &)`, then wait with
   `until ! pgrep -f "run.py projects/<slug>" >/dev/null; do sleep 10; done` (in Claude Code a foreground wait over 590 s is moved to the background; `sleep` alone is blocked). About 5-6 min. `--sync` in walk mode runs `tools/qa_walk_sync.py` (picture offsets + audio lag, 22 s).
9. Check the DELIVERED file: frames `ffmpeg -ss t -i renders/<slug>-draft-vN.mp4 -frames:v 1`, `qa.json`, audio hash vs the previous draft when only graphics changed (`ffmpeg -i x -vn -f md5 -`). Write `VERIFY.md` / `DESIGN.md`.
10. `run.py <proj> ship` (copies the share copy to `exports/<slug>/`), then hand it over. Post caption if asked: `projects/<slug>/post-caption.md` (from `script.txt`, flag every assumption, keyword line, credit for any screenshot).
    When the user picks a final draft, keep that one in `exports/` and remove the rest.

## What a tweak costs (do the cheapest row that fits)

| Change | Commands |
| --- | --- |
| title / CTA text, sizes, colour, emoji, gfx / B-roll timing or look | `build --force`, `peek`, then `render encode qa --version N` (no asr, no align, no face; ~6 min) |
| a word or pin in `script.txt` | `align --force build --force lint peek`, then render |
| cut points | `edl --force`, then `asr --force` + `face --force`, `align --force` (pins shift by the cut length; gfx seconds too), then as above; check each join with `tools/join_check.py` (about 20 min in all, ASR 6 min + render 4 min + qa asr 6 min) |
| only a caption/post text | edit the md, no render |

## spec.json skeleton (all keys optional except `mode`)

```json
{ "mode": "walk", "lang": "mn", "title_text": "...", "fonts": {"set": "onest", "accent": "#6FA8FF"},
  "captions": {"max_words": 4, "max_chars": 22, "pause": 0.22, "min_on": 0.4, "glue": ["л"]},
  "anchors": [["file", "файл"], ["folder", "фолдер"], ["ai", "AI"]],
  "title": {"head": "Agentic OS-ийн оронд\n", "accent": "folder", "head_px": 76, "hold": 3.0},
  "emoji": [{"at": "folder", "emoji": "📁"}],
  "photos": {"dir": "assets/photos", "items": [{"img": "x_mark.png", "kind": "mark", "slot": 0, "of": 2, "in": "file", "out": ["folder", 1.2]}]},
  "gfx": [{"kind": "shot", "img": "s.png", "in": "file", "in_off": 0.05, "out": ["folder", 0], "dim": 0.68, "top": 300, "w": 980},
          {"kind": "tree", "in": "file", "in_off": -0.2, "out": ["folder", 2.8], "dim": 0.68, "blue_at": "folder", "top": 250, "w": 740},
          {"kind": "numline", "in": "file", "in_off": -0.2, "out": ["folder", 1.5], "top": 1478, "w": 680}],
  "cta": [{"small": "Comment 💬", "big": "folders", "big_px": 280, "small_at": "ai", "big_at": "ai"}] }
```

- Anchors are script words matched in order (`mgl/anchors.py`); every `in`/`out` is an anchor plus seconds. Captions under the title and under the CTA lockup are dropped (the lockup is the caption: it shows the keyword, so no word timing needed).
- `title` is optional (without it the opening words are captioned from t=0). Several CTA lockups in a row work: `cta` list, first item has `small`/`small_at`, every item `big`/`big_px`/`big_at`.
- Without `"fonts"` the house look is Inter Tight / Roboto Serif. `title` in that look: `{"small": "...", "big": "FOLDER", "big_px": 185}`.
- Big lockup words are NOT auto-fitted: measure them (Playwright, `.acbig` width in `index.html`; `NODE_PATH=$(npm root -g) node ...`) and keep the text at or under 831 px. Cormorant italic is thin: "folders" needed 280 px.
- **B-roll cutaway** (the creator's own footage only): `"broll": {"dir": "assets/broll"}` plus gfx `{"kind": "broll", "clip": "x.mp4", "in": 2.2, "out": [4.0, 0], "shade": 0.3}`; `in`/`out` take an anchor name or plain seconds on the edited timeline, full-bleed, clip muted, voice and captions carry on, hard cut in/out, slow 1.05 push. Clips are listed in `projects/<slug>/broll.json` (`src` file name, `in`, `dur`); put the source clips in `projects/<slug>/work/broll_src/` and cut them with `python3 tools/prep_broll.py projects/<slug>` (applies rotation, tone-maps HLG to SDR, 1080x1920, 30 fps, no audio, into git-ignored `assets/broll/`). Contact-sheet each clip and report what it really shows. Keep each cutaway 2-3 s with face in between (hook: face first, first cutaway after about 2 s).
- **`bar` graphic** (bottom band like `numline`, no dim): `{"kind": "bar", "in": "mil", "in_off": -0.3, "out": ["drop", 2.2], "mark_at": "mark", "frac": 0.4, "label_left": "0", "label_right": "1M", "label_mark": "400K", "top": 1500, "w": 700}`: a track with end ticks; at `mark_at` the first `frac` turns blue (optional `fill_dur`: seconds the blue line takes to travel, a progress line) and the rest fades. Use `label_*` for the texts (a key called `left` is the x position!). `cta` may be left out of the spec (reel ends without a lockup). Emoji need a `photos.json` of Apple emoji urls + `python3 tools/fetch_photos.py projects/<slug>` before `build` passes lint.
- **`icons` graphic** (bottom band, no dim; soft shadow and 7-unit strokes so it reads over busy clothing): `{"kind": "icons", "in": "read", "in_off": -0.5, "out": ["spent2", 1.3], "top": 1500, "w": 700, "vb": "0 0 600 170", "items": [{"icon": "dot", "x": 200, "y": 56, "at": "read", "delay": -0.35}, ...]}`. Each item is one icon from `mgl/lines.py ICONS` (`graph strike bubble magnifier text image code page ring dot coin arrow carrow window wline`), drawn around `x,y` (viewBox units, `s` scales it) when its `at` anchor (or seconds) is said, plus optional `delay`; `arrow` needs `x2,y2`, `carrow` also `cx,cy`, `strike` `w,h`, `window` `w,h`, `wline` `len`, `ring` `r`. Several items = one graphic that lives from `in` to `out`; use one graphic at a time in the slot. Look at `peek` frames over the real footage (thin lines vanish on stripes) before rendering. A crossed-out picture (`strike` over an icon) reads as "X is not Y".
- **`pages` card** (several same-size screenshots flipped inside one card under the dim): gfx `{"kind": "pages", "imgs": [...], "in": 4.5, "out": [8.0, 0], "dim": 0.68, "top": 130, "w": 326, "hold": 0.8}`; the card must end above the captions (about y 1250) because captions are white.
- `gfx` = dim-and-draw (screenshot card, folder tree, 0-to-1 line) because the free band above the speaker's hair is only 150-250 px. Real screenshots come from `photos.json` via `tools/fetch_photos.py` (never generated; credit the source).

## Two-row captions, stack, voice chain

- **Two-row captions**: `captions.row2: [{"at": anchor, "n": words}]` ends the caption at that anchor and puts the last n words alone on a second row in Cormorant italic in the accent colour (`row2_px`, default 124); row 1 = the rest + the emoji. A caption holding only row-2 words joins the one before it. `break_at_stop: true` ends captions at . ? ! :. With an emoji on every row-2 caption set `emoji_chunk_gap: 1, emoji_min_gap: 1.0`. Row-2 punctuation is dropped.
- **`stack` gfx**: cards that land one after another and stay (`items: [{img, at, off, dx, dy, w, h, rot}]`, `from` top|bottom, `sfx` tap per card, optional `dim`).
- **Voice chain**: `"audio": {"chain": "b"}` (`mgl/audio.py CHAINS`). Its afftdn + alimiter delay the voice 29.9 ms; build_mix measures and removes it.
- `encode` picks the bitrate so the share copy is about 47 MB.
- A display rule in the spec beats the shared lexicon: `"display": [[["бизнес"], "бизнес"]]` keeps it Cyrillic.

## After touching `mgl/walk.py`, `lines.py` or `fonts.py`

Rebuild one finished walk-mode project with `build --force` and diff its `index.html` and `assets/plan.json` against the
previous build: an opt-in feature must leave older specs byte-identical.

## Gotchas that already cost a render

- Walk mode has no z-index of its own: stacking is DOM order; `data-track-index` does not stack. `GFX_CSS` sets explicit z-index (dim 1, graphics 2, photos 4, captions and lockups 6).
- Stroke draws use `stroke-dasharray:1 2` (a `1` leaves a round-cap dot at every undrawn line end).
- English-language Whisper on Mongolian audio invents a sentence ("I'm not sure if I can do it on YouTube"): never use it to find words.
- Container restarts kill background jobs and the notification "completed" only means the wrapper shell exited: check `pgrep` and the log. `python3 -u` or the log stays empty until the end.
- No scipy needed (numpy is). Things that enter the frame (a bottle touching a lockup letter) are footage, not graphics: note them in VERIFY.md, do not hunt for a bug.
- The user may redirect copy at any point ("replace AI with folders", "just this time"): do it, record it in VERIFY.md, do not argue; say plainly what you changed and what you did not hear.
