# motion-graphic-libraries

The reusable part of a reel. A reel is **`projects/<slug>/spec.json`** (which cards, which spoken word each card hangs on,
the text on them) plus the aligned words; the library turns that into `index.html`, the sound mix and `plan.json`.
The point: the next edit costs a spec and a few commands, not a 440-line build script.

```
motion-graphic-libraries/
  run.py                 one command for the whole pipeline (see below)
  mgl/                   the library (Python)
    build.py             spec.json + words + face track -> index.html, mix.wav, plan.json
    theme.py             CSS, palette, selection handles, cursor, card frame, label boxes
    captions.py          1-3 word chunks, violet pill on the key word
    anchors.py           spoken phrase -> seconds on the edited timeline
    face.py              face-follow crop; audio.py voice chain + quiet UI sounds
    lexicon.json         English words stay English (hype, peak, skill, career, business, comment)
    looks.py             the look system: 9 colour palettes x 9 font pairings (contrast ratios computed, Mongolian coverage read from the font files)
    fonts.py             fetches pairing fonts from Google Fonts on demand (not committed), installs the ones a reel uses
    kit.py               shared helpers for the themed cards: icons, typing/counting JS, the TL timeline writer
    components/          the original four (hype_chart, terminal, page_card, compare_bars) + 15 themed cards (see below)
  assets/                gsap.min.js, Inter woff2 (cyrillic, cyrillic-ext, latin): copied into each project on build
                         fonts/g-*  fetched Google Fonts for the pairings: gitignored, rebuilt by `python3 -m mgl.fonts` (needs network)
  gallery/build_gallery.py   builds the component gallery page (every component playing live, with its params)
```

Look at the components: `python3 motion-graphic-libraries/gallery/build_gallery.py`, then open `gallery/site/index.html`.

## The pipeline

```bash
python3 motion-graphic-libraries/run.py projects/<slug> prep      # edl + asr: cut, Mongolian ASR -> transcript-draft.md
# HUMAN/AGENT STEP: idea map checkpoint, write script.txt (fix the ASR text) and spec.json
python3 motion-graphic-libraries/run.py projects/<slug> make      # align face build lint render encode qa  -> a QA table
python3 motion-graphic-libraries/run.py projects/<slug> peek --at 1,10,30,50,70   # contact sheet of the composition
python3 motion-graphic-libraries/run.py projects/<slug> ship      # copy the share copy to exports/<slug>/
```

A change to wording or timing: edit `spec.json` or `script.txt`, then `build lint render encode qa` (about 6 minutes, 4.5 of them the
render). A stage is skipped when its output is newer than its inputs; `--force` redoes it. `--sync N` adds an N-sample picture-sync check
(framed reels: slow, about 30 s per sample; **walk mode: `tools/qa_walk_sync.py`, about 22 s for all samples, also measures audio lag and
puts `audio_lag_10ms` / `audio_corr` in `qa.json`**), `--asr` re-transcribes the delivered audio and prints a word-match percentage. Each stage prints one line.
Fast path for a walking reel: `.claude/skills/moon-edit/references/quickstart-walk.md`.

## spec.json

```json
{
  "title": "my-reel", "lang": "mn",
  "hook": {"line1": "Одоо AI", "pill": "hype-ийн peak дээр", "end": 3.1},
  "anchors": [["peak", "хамгийн пик"], ["y2027", "хорин долоон оны"], "..."],
  "captions": {"display": [[["хорин", "долоон", "оны"], "2027-ын"]], "pill": ["peak", "hype", "skill"], "strong_break": 0.22},
  "components": [
    {"type": "hype_chart",   "id": "c-chart", "enter": 0},
    {"type": "terminal",     "id": "c-term",  "enter": {"anchor": "ny", "offset": -0.05}, "params": {"old": "..."}},
    {"type": "page_card",    "id": "c-page",  "enter": {"anchor": "where", "offset": -0.1}},
    {"type": "compare_bars", "id": "c-cta",   "enter": {"anchor": "bars", "offset": -0.1}}
  ],
  "closing": {"after": "ai_end", "delay": 0.7, "min_tail": 2.2, "line": "comment", "pill": "AI"}
}
```

- **anchors**: `[name, phrase]` pairs, scanned in order in `assets/transcript.json` (the words of `script.txt`, spelled as in the script,
  Cyrillic for ASR-spelled words). A card's timeline hangs on named anchors. A missing anchor stops the build and names the component.
- **components**: an ordered stack. Each card enters on its anchor and overlaps the previous one by 0.6 s; the first sits under the hook
  title. `params` override the component's defaults (texts on the card). Each component lists the anchors it needs
  (`Component.needs`) and the gallery shows them.
- **captions.display**: number and phrase rewrites; English words come from `mgl/lexicon.json` (house rule: English words are English).
  **captions.pill**: tokens that get the violet pill (use the display spelling).
- **closing**: after anchor `after` (+`delay`), the speaker frame expands to full-bleed and the lockup appears.

## Walk mode (`"mode": "walk"`): full-bleed face + the house caption preset

For a light edit with no cards: the speaker fills the frame and only text is added, in the preset from
`styles/captions-house-preset.md` (with legibility and Mongolian-glyph fixes). Code: `mgl/walk.py`
(`build()` hands over to it when `spec["mode"] == "walk"`; the card mode is untouched).

```json
{ "mode": "walk", "title_text": "...", "captions": {"max_words": 4, "max_chars": 22, "pause": 0.22, "min_on": 0.4},
  "anchors": [["fold", "фолдер гэдэг"], ["cta", "сонирхох юм бол"], ["kw1", "folder"]],
  "title": {"small": "Agentic AI-ийн оронд", "small_px": 82, "big": "FOLDER", "big_px": 185, "hold": 3.0},
  "emoji": [{"at": "fold", "emoji": "📁"}],
  "photos": {"dir": "assets/photos", "top": 212, "max_h": 280, "mark_px": 210, "mark_gap": 70,
             "items": [{"img": "openai_mark.png", "kind": "mark", "slot": 0, "of": 2, "in": "openai", "out": ["cgpt1", 1.3]}]},
  "cta":   [{"small": "Comment 💬", "big": "FOLDER", "big_px": 180, "small_at": "cta", "big_at": "kw1"}] }
```

- Captions are chunked at pauses (1 to 4 words, 22 characters, one line), hard cut, placed below the chin from `assets/face-track.json`
  but kept inside 17 to 75% of the height. Words under the title and under the CTA lockups get no running caption.
- `emoji` is an explicit list (checked: no 😂🔥💯 and similar, at least 3 s and one caption apart); each pops at its word, moved
  earlier if needed so it stays on screen 0.4 s, with a quiet `pop`. Emoji are **Apple (iOS) pictures**, not a font: `projects/<slug>/photos.json` lists
  `emoji_<codepoints>.png` items fetched from `emoji-datasource-apple` (64 px, jsDelivr; package MIT, artwork is Apple's, so they live only inside the video).
  The CTA small line takes the same picture for any emoji written in its text.
- `photos` shows real images next to the captions, in the free band above the speaker's head (default top 212 px, max height 280 px), one `items` entry
  per image: `{"img", "kind": "mark"|"logo"|"shot", "slot", "of", "in": anchor, "out": [anchor, seconds]}`. `mark` is a transparent cut-out
  (no card, no text; fixed box `mark_px`, default 210, `mark_gap` 70 apart, soft drop shadow, small rise + back-ease in); `logo` (white card) and `shot`
  (screenshot card) are the older looks. Images in the same moment share a row (`of` slots). Marks pop in 0.24 s and out in 0.15 s; no sound. The images come from
  `projects/<slug>/photos.json` via `tools/fetch_photos.py` (downloaded or screenshotted as served, cropped or rasterised to a transparent PNG at most, with source and sha256
  recorded; never generated). The build prints a note when an image would reach the estimated top of the hair and records `roomAboveHair` per image in `plan.json`.
- Optional extras, off by default (keep text light): `tree` (a typed folder listing top-left with a quiet key tick) and `note` (a small descriptor line
  under a CTA keyword).
- The big lockup words are not auto-fitted: measure them (text width must stay at or under 831 px, the middle 77%) and set `big_px`/`small_px`.
- Words you cannot read in the ASR stay out of `script.txt`; they simply get no caption (`align_words.py` would otherwise spread them over the garbled span).
  If you know a word that is there but the ASR cannot place it, pin it in `script.txt` as `word@start-end` (seconds on the edited timeline, e.g. `n8n@2.72-3.56`): `tools/align_words.py` leaves pinned words out of the ASR matching and uses those times. Pick the times from several short-window ASR runs (the garbled stretch usually keeps its rhythm even when the letters are wrong), and say so to the user: it is still a guess.
- A caption whose word is still being said when the title lockup has faded (title end + 0.25 s) is held back until then instead of dropped; one that ends before that is dropped, as before.
- **`"fonts"`** (the house font pair): `"fonts": "onest"` or `{"set": "onest", "accent": "#6FA8FF"}` swaps the type to Onest (captions 700, heading 800), Cormorant Garamond bold italic in the accent
  colour for ONE accent word per heading (1.12em, 12 % bigger than the words around it), and Source Code Pro for small labels (`FONT_SETS` in `walk.py`). Title becomes
  `{"head": "Agentic OS-ийн оронд\n", "accent": "folder", "head_px": 76, "hold": 3.0}` (a `\n` in `head` is a line break); the CTA takes `{"small": "Comment 💬", "big": "AI", "big_px": 230, ...}` with the big word in the accent face.
  Without `"fonts"` nothing changes (older specs rebuild identical).
- **`"gfx"`** (dim and draw): items `{"kind": "shot"|"tree"|"numline", "in": anchor, "in_off": s, "out": [anchor, s], "dim": 0.68, "img": "x.png", "w": px, "top": px, "left": px, "blue_at": anchor}`.
  The footage dims (black overlay, 0.3 s fade) and a screenshot card (`shot`, image from `photos.dir`) or a line graphic from `mgl/lines.py` draws full size: `tree` = folder tree that draws itself, blue cross-links at `blue_at`;
  `numline` = a 0-to-1 line with a sliding blue dot (no dim by default, place it under the captions). Layering is explicit z-index (dim 1, graphics 2, photos 4, captions and lockups 6): walk mode has no z-index of its own and
  `data-track-index` does not stack anything. Strokes use `stroke-dasharray:1 2` (not `1`) so undrawn lines leave no round-cap dot. `photos` may then hold only `{"dir": ...}` with no `items`.
- **`captions.glue`** (opt-in, e.g. `["л"]`): particles that stay on the same caption as the word before them instead of opening the next one.

## The cards

The original four (`hype_chart`, `terminal`, `page_card`, `compare_bars`) are fixed to the Studio look. The fifteen themed cards below wear
whatever `look` the spec sets, and each can override it per card with `params.look`.

| Group | Cards |
| --- | --- |
| Numbers | `big_number` (count-up + delta + growth bars), `gauge` (speedometer), `roadmap` (milestones on a line), `calendar` (streak grid) |
| Money and proof | `receipt` (prints, total counts, PAID stamp), `notifications` (banners stack up), `chat` (typing dots, then the bubble), `search` (typed query, result), `checklist` (boxes tick, items strike), `code_diff` (old line struck, new lines typed) |
| Ideas | `flow` (nodes + connectors, a pulse runs through), `slot_words` (a word-reel lands on one), `quote` (words land, highlighter swipes) |
| Looks | `font_pair` (Aa, headline, spec of each role, Mongolian badge; cycles pairings), `palette_story` (swatches, contrast chips, a mini UI; cycles palettes) |

Themed cards time themselves from their own entry (`max(start + .35, hook_end)`), so they start only after the hook has finished. To hang a
beat on a spoken word add `params.at = {"<beat>": "<anchor>"}` (a missing anchor stops the build); `params.pace` below 1 plays a card faster.
If a card cannot finish inside its slot the build prints `plays fully in X s but its slot is Y s`: give it more room or lower `pace`.
Text is not auto-fitted: very long strings in `params` can overflow a card. The gallery sweep used the default text only.

## Looks

`spec.json` can carry `"look": {"palette": "trigger", "pairing": "house"}`. Palettes: studio, midnight, sunset, forest, paper, lime, trigger
(sampled from official Edgerunners 2 frames), bubblegum, mono. Pairings: studio, house (the caption preset: Roboto Serif condensed black
caps + Instrument Serif italic + Inter Tight), editorial, poster, geometric, terminal, warm, hand, luxe. A look recolours the cards, the hook
pill, the caption pill, the selection frame and the closing lockup; with a pairing the hook and closing follow its display font.

- **Mongolian:** `python3 -m mgl.fonts report` prints, per font, whether it has Ө ө Ү ү (read from the files). `warm` is Latin-only (Fraunces
  and DM Sans have no Cyrillic), so it is not for Mongolian captions. Playfair Display and Unbounded were dropped: both lack Ө Ү.
- **The badge checks the display and body fonts only, not the accent font.** The accent font sets the small kicker line ("do this", "the kicker line").
  `house` uses Instrument Serif Italic for it, which has no Cyrillic at all (0 of 70 Mongolian letters, measured with fontTools),
  and `warm` uses Fraunces, also Latin only. Keep kickers in English (the usual case) or pick a pairing whose accent font passes `python3 -m mgl.fonts report`.
- **Fonts are fetched, not committed** (repo rule). A fresh session needs `fonts.googleapis.com` / `fonts.gstatic.com`; `fonts.install()` copies
  just the files a reel uses into `projects/<slug>/assets/fonts` at build time.
- Without `look`, the build output is unchanged: older card-mode specs still rebuild byte-identical.

## Adding a component

1. `mgl/components/<name>.py`: subclass `Themed` (looks-aware; or `Component` for a fixed look): `type`, `description`, `defaults`, `beats`,
   `min_dur`, `body()` (inner HTML, colours and fonts only through the `--` look variables), `timeline(ctx)` (GSAP lines via `TL()`),
   `sfx(ctx)`. Old-style cards also set `needs`, `demo`, `scenes(ctx)`, optional `js()` and `prepare(ctx)`.
2. Register it in `components/__init__.py`.
3. `python3 motion-graphic-libraries/gallery/build_gallery.py` and look at it before using it in a reel.

Rules every component keeps (HyperFrames lint will enforce most): no layout-property tweens (use transforms or clip-path), every
fade-out gets a hard-kill (the builder adds it), one thing moving at a time, words on screen come from the spec, never invented numbers.
Two traps found the hard way: (1) never put a CSS `transform:` on an element GSAP also animates; use `fromTo` so GSAP owns the start state.
(2) The builder hard-kills any `tl.to(..., {opacity:0 ...})`; a dim to 0.45 is not a fade-out, and the build now tells them apart.

## Regression test

After changing `build.py`, rebuild a finished card-mode project and compare: `index.html` and `plan.json` must come out byte-identical
and `mix.wav` sample-identical. The library was checked this way against the hand-written build it replaced, and again after the
look system and the fifteen cards were added.
