---
name: moon-edit
description: Moon editing skill. Turns a raw talking-head recording (Mongolian speech with English words, or English) into a one-idea 9:16 motion-graphic reel with house captions, rendered with HyperFrames (HTML + GSAP). Use for any request to edit, cut, caption or make a reel/Short from a recording, to find the one idea in a ramble, or to make an iPad drawing (board) reel.
---

# Moon edit

End to end: raw recording -> transcript -> idea map (checkpoint) -> cut -> HyperFrames composition -> verified
draft -> `exports/<slug>/`.

- **Walking-and-talking / captioned reel (the default look):** read `references/quickstart-walk.md` first: it has the exact
  commands, a spec template and what each kind of tweak costs; the sections below are the long background.
- **iPad drawing / whiteboard reel (board on top, face at the bottom; Zoom or iPad screen recording):** read
  `references/quickstart-board.md` and `formats/ipad-board/`.
- Then the top section of `references/lessons.md`.

The engine is `$MOON_KIT` (herk-edit-kit, default `vendor/herk-edit-kit`); its own skills are in
`$MOON_KIT/.claude/skills/` (`hyperframes/SKILL.md`, `short-form-edit/SKILL.md`) and `$MOON_KIT/docs/EDITING-PLAYBOOK.md`.
Read them before building a composition.

Work in `projects/<slug>/` (slug = short kebab-case). Layout: `raw/ work/ renders/ assets/` (media, git-ignored),
plus the text files `README.md edl-plan.json script.txt spec.json DESIGN.md VERIFY.md index.html qa.json assets/*.json`.

**Use the library, not a hand-written build script:** `motion-graphic-libraries/` (read its README if the quickstart
sends you there). One command per phase: `run.py <proj> prep` (cut + ASR), then you write `script.txt` and `spec.json`,
then `run.py <proj> make` (align, face, build, lint, render, encode, QA table). The components are shown in the gallery
(`python3 motion-graphic-libraries/gallery/build_gallery.py`). A new kind of card is a new component file, built once and
reused. This is what keeps an edit cheap in tokens.

## 0. Inputs

1. Ask the user for the raw recording. They put it in `projects/<slug>/raw/` (or give you a path or a link they own).
   Never guess at private files or folders.
2. If they have a reference reel whose look they want, look at it (`ffmpeg ... fps=1/2.5,scale=360:-1,tile=4x4`
   contact sheet, then a denser pass on the opening). Write down what the look is made of (background, cards, captions,
   how the face is framed, how things animate). Read it, don't copy it. You can't hear it; say so.

## 1. Inspect and master

- `ffprobe` the raw: duration, fps, rotation, color_transfer (iPhone HLG HDR needs tone-mapping).
- Contact sheet of the raw. `python3 tools/make_master.py projects/<slug> projects/<slug>/raw/<file>`.

## 2. Transcribe

- Detect the language first (faster-whisper `detect_language` on 30 s windows).
- English: `python3 tools/transcribe.py <wav> <out.json> <secs>`.
- Mongolian: `tools/setup_mn_asr.sh` once, then `ASR_LANG=mn python3 tools/transcribe.py <wav> <out.json> <secs>`.
  Expect errors. Read it as a Mongolian reader would; restore English words in Latin script.
- Find real pauses with silencedetect (-38 dB, >= 0.35 s), not word gaps.

## 3. Idea map (checkpoint: do not skip)

Write `projects/<slug>/README.md`: numbered threads in order with times (what the speaker actually said), the ONE idea
you would build (the thread that makes a complete arc, ideally in the speaker's own order), what you would cut, the
persistent visual object, and the questions where the ASR is unclear. Show it to the user and wait for "go" or
corrections. Leave out any claim you could not read (numbers, money) until they confirm it.

## 4. Cut, then re-verify the cut

- `edl-plan.json` (see `tools/build_edl.py` docstring), render with `tools/build_edl.py <proj> --render`, then
  re-transcribe the cut and write `script.txt` from the reviewed words. Captions come from the reviewed script, never
  raw ASR. `tools/align_words.py <proj>` for timings.

## 5. Design and build

(`spec.json` + `run.py ... build` replace a hand-written build script; the steps below are what the spec must respect.)

- `DESIGN.md`: brief, the reference look and how it is reproduced (not copied), palette/type, caption rules, layouts,
  the persistent object and open loop, sound, what NOT to do. Graphics are generated; real footage only if the user
  supplies it.
- Fonts: for Mongolian load `cyrillic` + `cyrillic-ext` + `latin` woff2 (three `@font-face` rules with unicode-range).
  Space Grotesk has no Cyrillic.
- The build copies `motion-graphic-libraries/assets/gsap.min.js` into the project. Validate with the kit's
  `validate-plan.mjs`, `validate-footage.mjs` and `hyperframes lint`.

## 6. Render, QA, deliver

```bash
python3 motion-graphic-libraries/run.py projects/<slug> peek --at 1,10,30,50,70      # look at the contact sheet first
python3 motion-graphic-libraries/run.py projects/<slug> render encode qa [--sync 6] [--asr]
python3 motion-graphic-libraries/run.py projects/<slug> ship                         # exports/<slug>/
```

- Snapshot the graphics first (`peek`), then render. Look at a frame per scene and the first 2.5 s frame by frame.
  Re-transcribe the delivered audio.
- `qa --sync N` works in walk mode too (`tools/qa_walk_sync.py`: picture offsets vs the raw cut, audio lag).
- `VERIFY.md`: hash, measurements, checks, revisions and limits (you can't listen or watch in real time).
- Deliver the file in `exports/<slug>/` (in a cloud session, also send it to the user). Tell the user what's in it,
  what was cut, and what's unverified.
