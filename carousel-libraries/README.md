# carousel-libraries

Swipe carousels for Instagram (1080 x 1350, 4:5), in the same spirit as `motion-graphic-libraries`: a post is a small
**spec** (JSON) and a **look**; the library turns it into one PNG per slide. Five looks ship, all Edgerunners-inspired.

| Look | Idea |
| --- | --- |
| `night_city` | Season-1 energy: black, hazard yellow, magenta + cyan, cut-corner panels, split-colour headlines, scanlines |
| `camcorder` | The sequel's found-footage feel: a viewfinder frame on bone paper, grain, REC dot, colour fringe |
| `trigger_flat` | Studio-poster energy: flat orange / cream / teal slabs, speed lines, halftone, tilted blocks |
| `netrunner` | Interface schematic: cyan linework, grid, reticle, red alert tags, terminal windows |
| `moon` | The dreamy end: indigo-to-coral dusk, a big moon, skyline, thin serif italics |

Inspired by, not copied from: no show frames, logos or characters are used. The author of these looks has not watched the show;
colours for `camcorder` and `trigger_flat` come from a k-means on trailer stills, the rest from general knowledge of the look.

## Use it

```bash
cd carousel-libraries
python3 build.py specs/sample.json --theme all          # writes out/<spec title>/<theme>/slide-NN.html (+ fonts/)
NODE_PATH=$(npm root -g) node render.cjs out/hype-vs-skill/night_city   # PNGs + overflow check (prints "N problem(s)")
python3 sheet.py out/hype-vs-skill/night_city           # one contact sheet of the five slides
NODE_PATH=$(npm root -g) python3 gallery/build_gallery.py   # the comparison page -> gallery/site/index.html
```

Needs Node with Playwright (already in the cloud image; `NODE_PATH=$(npm root -g)`), Python + Pillow, and network for the
Google Fonts (fetched on demand by `motion-graphic-libraries/mgl/fonts.py`, never committed).

## The spec

```json
{"title": "my-post", "brand": "MOON", "slides": [
  {"kind": "cover",     "kicker": "…", "title": "Line one\nline two\nline three\nline four", "sub": "…"},
  {"kind": "statement", "kicker": "…", "title": "A sentence with a *highlighted* word.", "note": "…", "note_label": "optional", "tag": "optional"},
  {"kind": "steps",     "kicker": "…", "title": "…", "steps": ["…", "…", "…"], "note": "…"},
  {"kind": "compare",   "kicker": "…", "left": {"label": "Before", "text": "…"}, "right": {"label": "After", "text": "…"}},
  {"kind": "cta",       "kicker": "…", "title": "Comment", "pill": "AI", "sub": "…"}]}
```

- `*word*` marks the highlighted word. English words stay English (Latin script), as in the reels.
- `cover` title: 2 or 4 short lines (the first half and second half get the two colours).
- `brand` is the series name in the corner; `note_label` / `tag` are optional small labels (left out when absent).
- Five kinds, three steps. More slides or kinds means adding a template to each theme.
- `specs/sample.json` is placeholder copy. `specs/mongolian.json` is a stress test with all-Mongolian copy **written by Claude, not checked by a native speaker**.

## What is checked, and what is not

- `render.cjs` flags any text or box that leaves the 36 px safe margin (elements marked `data-bleed` are exempt). Checked on both sample specs: 0 problems for all five looks.
- Titles shrink to fit in the browser (`data-fit` / `data-fith`), so long Mongolian words do not run off the slide. That is a limit, not magic: a paragraph in a title slot will get small.
- The overflow checker does not see collisions between elements. Contact sheets of both specs were looked at by eye; that is how the "AI" block on `night_city` and the Mongolian title/pill collisions were found. Look at the sheet after changing a template.
- Fonts verified to contain Ө ө Ү ү (read from the font files): Oswald, Montserrat, JetBrains Mono, IBM Plex Sans, Inter Tight, Roboto Serif, Cormorant Garamond, Manrope, Tektur. `roboto serif` is only about 12 % narrower at its narrowest width, so `camcorder` headlines run smaller than the others.
- Not tested: real post copy, other aspect ratios, uploading to Instagram.

## Adding a look

Copy a file in `cl/themes/`, set `NAME`, `TITLE`, `BLURB`, `FAMILIES`, `PALETTE`, `CSS` (use `@S` for the theme scope) and write `slide(kind, d, i, n)`.
Use `@BRAND` where the series name goes, `rich()` for text that may carry `*highlights*`, and `data-fit` on any title that may get long.
Add the name to `THEMES` in `cl/core.py`.
