# Captions preset: for InVideo AI and other editor agents

The house caption style, written by a person as a taste reference (not by Claude). Walk mode (`mgl/walk.py`) implements it with
fixes: a stacked shadow for legibility, a Cyrillic italic for Mongolian, and Apple emoji pictures instead of Noto.

Two parts: a **brief** to paste into the agent's prompt, and **settings** to set by hand if the editor has a
caption style panel. Upload the fonts in `fonts/` first if the editor supports custom fonts. They're free
(SIL OFL), so sharing them with a team or tool is fine. Otherwise pick the same families from its Google Fonts list.


## Paste-in brief


```
CAPTIONS: use our house caption style. Do not change the picture or audio.


Running captions
- Font: Inter Tight Bold, white, size ≈ 2.8% of video height (54 px on 1080x1920), tight letter spacing.
- Soft dark drop shadow only (black ~65% opacity, ~20 px blur, no offset). NO outline, NO background box.
- Sentence case as spoken. Never all caps. No trailing periods or commas.
- 1–4 words per caption, one line, max ~22 characters. Break at punctuation and at pauses.
- Hard cut in and out, timed to the words. No bounce, no pop, no word-by-word highlight, no karaoke colours.
- Position: centred, just below the speaker's chin (≈66% down the frame on a talking head). Never over a face.
  Keep all text inside the middle 77% of the width and between 17% and 75% of the height.
- Over white screen recordings, switch captions to near-black with no shadow.


Emoji
- Noto Color Emoji (or the editor's colour emoji), slightly larger than the text, right after the words.
- Only on concrete "meaning" words (places, objects, actions you could draw), about one every 3–5 seconds,
  never on consecutive captions, never reaction faces (no 😂🔥💯).
- The emoji pops in (quick scale-up with slight overshoot, tilted ~-6°) when its word is spoken.


Title (first 2–3 seconds, until the first cut)
- Two-line stacked lockup below the chin: line 1 small "Instrument Serif Italic" (e.g. "Travel content ✈️"),
  line 2 one big word in "Roboto Serif" Extra Condensed Black, all caps (e.g. "PLAYBOOK"), lines tight together.
- Same soft shadow. Running captions are hidden while it's up. It fades out.


CTA (if the video asks people to comment)
- Same lockup: "Comment 💬" in Instrument Serif Italic appears on the word "comment", then the keyword in
  Roboto Serif Extra Condensed Black caps appears on the keyword. It holds to the end.
```


## Settings to set by hand


| Setting | Value |
|---|---|
| Font | Inter Tight, Bold (700) |
| Size | 54 px at 1080 wide (≈ 5% of width / 2.8% of height) |
| Colour | #FFFFFF |
| Letter spacing | −2.5 % (−1 to −2 in most UIs) |
| Stroke / outline | none |
| Background | none |
| Shadow | #000000, 65 % opacity, blur 20, distance 0–2 |
| Case | as typed (sentence case) |
| Words per line / lines | max 4 / 1 |
| Animation | none (cut); emoji: "pop" / "scale in" ≈ 0.2 s if available |
| Position | centre, y ≈ 66 % (talking head) / 58–65 % (b-roll) |
| Highlight active word | off |


Title / CTA text layers: Instrument Serif Italic ~90 px over Roboto Serif ExtraCondensed Black ~185 px,
centred, line spacing ~0.86, same shadow, fade out 0.25 s.


If the editor can't do per-emoji pop or two-font lockups, render the overlay with `captions.py` and import
`<name>_overlay.mov` (transparent) as the top track instead.
