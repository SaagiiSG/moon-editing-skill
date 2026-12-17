"""Walk mode: the speaker full-bleed and the house caption preset, light on graphics (spec "mode": "walk").

Preset (styles/captions-house-preset.md, with legibility and Mongolian-glyph fixes):
  running captions  Inter Tight 700, 54 px, white, no box/outline, stacked soft shadow, sentence case, hard cuts, 1-4 words / one line / <= 22 chars,
                    centred just below the chin (follows the face track), kept inside 17-75 % of the height
  emoji             Noto Color Emoji after the words, pops in on its word (scale 0 -> 1.22 -> 1, tilt -6 deg, 0.2 s); an explicit list in the spec
  title lockup     first seconds: small italic line over one big Roboto Serif Extra Condensed Black caps word; captions hidden while it is up
  cta lockups      "Comment" small + keyword big, from the spoken words, held to the end; captions hidden under them
  tree             optional plain-text folder tree typed in line by line, no box
Spec (template: .claude/skills/moon-edit/references/quickstart-walk.md): anchors [[name, phrase]] in transcript order; emoji [{at, emoji}]; title {small, big, big_px, hold};
tree {at, lines, hold}; cta [{small, big, big_px, note, small_at, big_at}].
"""
import json
from html import escape as esc
from pathlib import Path

import numpy as np

from . import audio, fonts
from . import lines as gl
from . import scene as gsc
from .anchors import find_all
from .captions import display_rules, tokens_of
from .util import FPS, fr, norm, r3

FAMILIES = ["Inter Tight", "Roboto Serif", "Roboto Serif Italic", "JetBrains Mono"]
# Optional font set (spec "fonts": "onest" or {"set": "onest", "accent": "#hex"}); without it nothing below changes.
# The house pair: Onest for captions + heading words; Cormorant Garamond bold italic in blue for ONE accent word per heading,
# set 12 % bigger than the words around it (inline, 1.12em); Source Code Pro for small labels.
FONT_SETS = {
    "onest": {
        "families": ["Onest", "Cormorant Garamond", "Source Code Pro"],
        "accent": "#6FA8FF",   # first try #4F8CFF vanished on the busy scarf in the storyboard mock; lighter blue + tight dark edge reads
        "css": """
.cap{font:700 54px/64px 'Onest','Noto Color Emoji',sans-serif;letter-spacing:-.02em}
.hd{font:800 104px/1.08 'Onest',sans-serif;letter-spacing:-.025em}
.hd .ac,.acbig{font-family:'Cormorant Garamond',serif;font-style:italic;font-weight:700;color:var(--accent);letter-spacing:-.01em;
 text-shadow:0 0 6px rgba(0,0,0,.95),0 0 6px rgba(0,0,0,.95),0 0 12px rgba(0,0,0,.9),0 0 20px rgba(0,0,0,.7),0 0 20px rgba(0,0,0,.7)}
.hd .ac{font-size:1.12em;line-height:1}
.acbig{line-height:.9;white-space:nowrap;margin-top:-6px}
.lbl{font:500 56px/1 'Source Code Pro',monospace;letter-spacing:.01em;height:90px}.lbl .em2{display:inline-block;height:64px;width:64px;vertical-align:-10px;margin-left:8px}
""",
    },
}
# Optional "gfx" items (spec "gfx": [...]): a screenshot or a minimal line graphic shown full-size while the picture is dimmed ("dim and draw"), because the free room above
# the speaker's head is only about 150-250 px. Captions and lockups stay on top. Without "gfx" nothing below changes.
GFX_CSS = """
.dim{position:absolute;inset:0;opacity:0;z-index:1}
.gfx{position:absolute;z-index:2}.tree{z-index:3}.photo{z-index:4}.cap,.lock{z-index:6}.gfx .g{display:block;width:100%;height:auto;overflow:visible;filter:drop-shadow(0 0 6px rgba(0,0,0,.7))}
.g .d{stroke-dasharray:1 2;stroke-dashoffset:0}.g .w{stroke:#fff}.g .b{stroke:var(--accent,#6FA8FF)}
.g .lab{font:500 34px 'Source Code Pro',monospace;fill:#fff;text-anchor:middle}
.g .dot{fill:var(--accent,#6FA8FF);stroke:#fff;stroke-width:3}
.gshot{border-radius:22px;overflow:hidden;box-shadow:0 0 0 2px rgba(255,255,255,.5),0 16px 40px rgba(0,0,0,.5)}.gshot img{display:block;width:100%}
"""
# only added when a project uses "pages" or "broll" (so older reels stay byte-identical)
# accent words inside captions (spec captions "accent": [...]); added only when the list is set, so older reels build byte-identical
CAP_ACCENT_CSS = """
.cap .ac{font-family:'Cormorant Garamond',serif;font-style:italic;font-weight:700;color:var(--accent);font-size:1.22em;letter-spacing:-.01em;
 text-shadow:0 0 6px rgba(0,0,0,.95),0 0 6px rgba(0,0,0,.95),0 0 12px rgba(0,0,0,.9),0 0 20px rgba(0,0,0,.7)}
"""
# two-row captions (spec captions "row2"); only added when set
CAP_ROWS_CSS = """
.cap .r1{display:block;height:64px}.cap .r2{display:block;font-family:'Cormorant Garamond',serif;font-style:italic;font-weight:700;color:var(--accent);
 font-size:ROW2PXpx;line-height:1;margin-top:-4px;letter-spacing:-.015em;
 text-shadow:0 0 6px rgba(0,0,0,.95),0 0 6px rgba(0,0,0,.95),0 0 14px rgba(0,0,0,.9),0 0 26px rgba(0,0,0,.7)}
"""
STACK_CSS = """
.gstack{height:1px}.gsk{position:absolute;box-sizing:border-box;border-radius:14px;overflow:hidden;opacity:0;background:#fff;
 box-shadow:0 14px 34px rgba(0,0,0,.45),0 0 0 2px rgba(255,255,255,.6)}.gsk img{display:block;width:100%;height:auto}.gsk[data-h] img{height:100%;object-fit:cover;object-position:left top}
"""
GFX_CSS_MORE = """
.gpages{background:#fff}.gpi{position:absolute;left:0;top:0;width:100%}.g .lab.k{font-weight:700}.gic .g .d{stroke-width:7}.g .cy{stroke:#FFD43B}.g .cp{stroke:#FF5CA8}.g .cg{stroke:#3DDC84}.g .co{stroke:#FF8A3D}.g .cv{stroke:#A78BFA}.g .cr{stroke:#FF4D4D}.gic .g .d.px{stroke-width:12;stroke-linecap:butt}
.bro{position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:hidden;opacity:0;z-index:2;background:#000}
.bz,.bro video{position:absolute;left:0;top:0;width:1080px;height:1920px}.bro video{object-fit:cover}.bsh{position:absolute;left:0;top:0;width:1080px;height:1920px}
"""
# spec "theme": "light" (board mode: board-on-top / face-at-bottom layout with captions on the white band between them).
# Dark text, no black glow; the accent comes from fonts.accent (#005DEB there: same hue as #6FA8FF, 5.3:1 on #FDFDFD). Only added when set.
LIGHT_CSS = """
#reel,html,body{background:#FDFDFD}
.cap,.lock{color:#141414;text-shadow:none}
.cap .ac,.cap .r2,.hd .ac,.acbig{text-shadow:none}
"""
BAND = (0.17, 0.75)           # captions stay between these fractions of the height
LINE_H = 64
BAN_EMOJI = set("😂🔥💯😭😍🤣😅😎🤩🥳🙌👏")


def make_chunks(tokens, dur, max_words=4, max_chars=22, pause=0.22, min_on=0.4, glue=(), brk=frozenset(), stop_break=False):
    """Split between pauses into balanced groups (no orphan word), then time them: shown 2 frames before the first word, cut off just after the last.
    glue: particles (e.g. "л") that stay on the same caption as the word before them instead of opening the next one."""
    runs, cur = [], []
    for k, t in enumerate(tokens):
        cur.append(t)
        gap = tokens[k + 1][1] - t[2] if k + 1 < len(tokens) else 9
        if gap >= pause or (brk and brk & set(t[3])) or (stop_break and t[0].rstrip("»\"'").endswith((".", "?", "!", ":"))):    # brk: word indices that must end a caption (two-row captions)
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    chunks = []
    for run in runs:
        units = []
        for x in run:
            if glue and units and x[0].lower().strip(".,!?") in glue:
                units[-1].append(x)
            else:
                units.append([x])
        n, k = len(units), max(1, -(-len(units) // max_words))
        while True:
            sizes = [n // k + (1 if i < n % k else 0) for i in range(k)]
            groups, p = [], 0
            for s in sizes:
                groups.append([x for u in units[p:p + s] for x in u])
                p += s
            if k >= n or all(len(" ".join(x[0] for x in g)) <= max_chars for g in groups):
                break
            k += 1
        for g in groups:
            chunks.append({"tok": [x[0] for x in g], "start": g[0][1], "end": g[-1][2], "idx": [i for x in g for i in x[3]], "emoji": None, "tidx": [x[3] for x in g]})
    lead = 2 / FPS
    for a, b in zip(chunks, chunks[1:]):
        a["show_end"] = min(b["start"] - lead - 1 / FPS, a["end"] + 0.22)
    chunks[-1]["show_end"] = min(dur, chunks[-1]["end"] + 0.4)
    prev = 0.0
    for c in chunks:
        c["show"] = fr(max(prev, c["start"] - lead))
        c["show_end"] = fr(max(c["show_end"], c["show"] + 3 / FPS))
        prev = c["show_end"]
    for a, b in zip(chunks, chunks[1:]):        # on-screen floor, only while it does not delay the next caption
        a["show_end"] = fr(max(a["show_end"], min(a["show"] + min_on, b["start"] - lead - 1 / FPS)))
    return chunks


def chin_series(face):
    """chin(t) = face-box centre + 0.6 x size (size median-filtered); returns (ts, chin, found_share)."""
    s = face["samples"]
    ts = np.array([x["t"] for x in s], float)
    cy = np.array([x["cy"] for x in s], float)
    sz = np.array([x["size"] for x in s], float)
    w = 9
    pad = np.pad(sz, (w // 2, w // 2), mode="edge")
    med = np.array([np.median(pad[i:i + w]) for i in range(len(sz))])
    found = np.mean([bool(x.get("found", True)) for x in s])
    return ts, cy + 0.6 * med, float(found)


def place(chunks, ts, chin, fixed_from_bottom=None):
    """Per chunk: target centre = highest-below-chin of the chunk +-1 s, +30 gap, +half a line; dead band 40 px, slew 100 px per chunk, band limits last.
    fixed_from_bottom (e.g. 0.45): every caption centred at that fraction of the height above the bottom edge, whatever the face does."""
    lo, hi = BAND[0] * 1920 + LINE_H / 2, BAND[1] * 1920 - LINE_H / 2
    prev, clamped = None, 0
    for c in chunks:
        m = (ts >= c["start"] - 1.0) & (ts <= c["end"] + 1.0)
        ch = float(np.max(chin[m])) if m.any() else float(np.interp(c["start"], ts, chin))
        if fixed_from_bottom is not None:
            c["yc"], c["chin"] = int(round(1920 * (1 - fixed_from_bottom))), int(round(ch))
            continue
        y = ch + 30 + LINE_H / 2
        if prev is not None:
            if abs(y - prev) < 40:
                y = prev
            else:
                y = prev + max(-100, min(100, y - prev))
        if y > hi:
            clamped += 1
        y = min(max(y, lo), hi)
        c["yc"] = int(round(y))
        c["chin"] = int(round(ch))
        prev = y
    return clamped


CSS = """
html,body{margin:0;background:#000}#reel{position:relative;width:1080px;height:1920px;overflow:hidden;background:#000}
#spk-wrap{position:absolute;inset:0}#spk{position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover}
.cap{position:absolute;left:0;width:1080px;height:64px;text-align:center;white-space:nowrap;color:#fff;font:700 54px/64px 'Inter Tight','Noto Color Emoji',sans-serif;letter-spacing:-.025em;
 text-shadow:0 0 20px rgba(0,0,0,.65),0 0 20px rgba(0,0,0,.65),0 0 20px rgba(0,0,0,.65)}
.em{display:inline-block;height:68px;width:68px;margin-left:12px;vertical-align:-14px}
.lock{position:absolute;left:0;width:1080px;text-align:center;color:#fff;text-shadow:0 0 20px rgba(0,0,0,.65),0 0 20px rgba(0,0,0,.65),0 0 20px rgba(0,0,0,.65)}
.sm{font:italic 400 90px/1 'Roboto Serif Italic','Noto Color Emoji',serif;font-stretch:75%;letter-spacing:-.01em;height:90px}.sm .em2{display:inline-block;height:84px;width:84px;vertical-align:-14px;margin-left:6px}
.bg{font:900 185px/.86 'Roboto Serif',serif;font-stretch:62.5%;text-transform:uppercase;white-space:nowrap;margin-top:-6px}
.note{font:700 40px/1 'Inter Tight',sans-serif;letter-spacing:-.02em;margin-top:14px;opacity:.92}
.tree{position:absolute;left:64px;top:150px;margin:0;color:#fff;font:600 34px/1.35 'JetBrains Mono',monospace;text-shadow:0 0 14px rgba(0,0,0,.7),0 0 14px rgba(0,0,0,.7)}
.tree span{display:block}
.photo{position:absolute;box-sizing:border-box;border-radius:20px;overflow:hidden;box-shadow:0 16px 40px rgba(0,0,0,.42),0 0 0 2px rgba(255,255,255,.55)}
.photo.logo{background:#fff;padding:24px 28px}.photo img{display:block;width:100%;height:100%}.photo.logo img{object-fit:contain}.photo.shot img{object-fit:cover}
.photo.mark{box-shadow:none;border-radius:0;overflow:visible}.photo.mark img{object-fit:contain;filter:drop-shadow(0 8px 18px rgba(0,0,0,.5))}
"""


def emoji_src(ch, pdir):
    """Apple emoji image for one emoji (files from tools/fetch_photos.py: <dir>/emoji_<codepoints>.png)."""
    if ch.startswith("PIC:"):    # a real image file inside an icons graphic (gl.i_photo)
        return f"{pdir}/{ch[4:]}"
    return f"{pdir}/emoji_" + "-".join(f"{ord(c):x}" for c in ch if ord(c) != 0xFE0F) + ".png"


def limit_mix(wav, ceiling):
    """The voice has inter-sample peaks about 0.7 dB over its sample peak and the AAC encode adds about 0.3 dB, so the sample ceiling must sit near -3 dBFS to land under -1.5 dBTP: limit the peaks only (loudness stays)."""
    import subprocess
    tmp = Path(wav).with_suffix(".lim.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af", f"alimiter=limit={ceiling}:attack=5:release=60:level=disabled",
                    "-c:a", "pcm_s16le", str(tmp)], check=True)
    tmp.replace(wav)
    print(f"mix.wav limited to {ceiling} ({20 * np.log10(ceiling):.1f} dBFS sample peak)")


def build(proj, skip_audio=False):
    proj = Path(proj)
    spec = json.loads((proj / "spec.json").read_text(encoding="utf8"))
    edl = json.loads((proj / "assets/edit-decisions.json").read_text())
    WORDS = json.loads((proj / "assets/transcript.json").read_text())["words"]
    face = json.loads((proj / "assets/face-track.json").read_text())
    DUR = round(round(edl["duration"] * FPS) / FPS, 6)
    cfg = spec.get("captions", {})
    idx, T = find_all(WORDS, spec["anchors"])

    tokens = tokens_of(WORDS, display_rules(cfg.get("display", [])))
    # two-row captions: captions "row2": [{"at": anchor, "n": words}] puts the last n words up to that
    # anchor alone on a second, bigger row in the accent font, and ends the caption there; row 1 = the rest of the caption + its emoji
    row2 = {}
    for r in cfg.get("row2", []):
        for j in range(r.get("n", 1)):
            row2[idx[r["at"]] - j] = r["at"]
    brk = frozenset(idx[r["at"]] for r in cfg.get("row2", []))
    chunks = make_chunks(tokens, DUR, cfg.get("max_words", 4), cfg.get("max_chars", 22), cfg.get("pause", 0.22), cfg.get("min_on", 0.4), tuple(cfg.get("glue", [])), brk, cfg.get("break_at_stop", False))
    if row2:    # a caption that would hold only its second-row word(s) joins the caption before it when that one has no second row (no lone big word)
        merged = []
        for c in chunks:
            p = merged[-1] if merged else None
            if (p and all(any(i in row2 for i in ix) for ix in c["tidx"]) and not any(i in row2 for ix in p["tidx"] for i in ix)
                    and c["start"] - p["end"] < 0.7 and len(p["tok"]) <= cfg.get("max_words", 4)):
                p.update(tok=p["tok"] + c["tok"], idx=p["idx"] + c["idx"], tidx=p["tidx"] + c["tidx"], end=c["end"], show_end=c["show_end"])
            else:
                merged.append(c)
        chunks = merged
    ts, chin, found = chin_series(face)

    fx = spec.get("fonts")
    fx = {"set": fx} if isinstance(fx, str) else fx
    fset = FONT_SETS[fx["set"]] if fx else None
    fams = fset["families"] if fset else FAMILIES
    ti = spec.get("title")   # optional: without it the first words are captioned from t=0
    title_end = fr(ti.get("hold", 2.5)) if ti else 0.0
    cta = spec.get("cta")
    cta_t = fr(T[cta[0]["small_at"]]) if cta else DUR
    dropped_title = []
    for c in chunks:
        if c["show"] < title_end - 0.05:
            if c["end"] > title_end + 0.25 and c["show_end"] > title_end + 0.55:   # still being said when the title has faded: hold the caption back until then
                c["show"] = fr(title_end + 0.25)
            else:
                dropped_title.append(" ".join(c["tok"]))
    chunks = [c for c in chunks if title_end - 0.05 <= c["show"] < cta_t - 0.1]
    if chunks and chunks[-1]["show_end"] > cta_t:
        chunks[-1]["show_end"] = fr(cta_t)
    clamped = place(chunks, ts, chin, cfg.get("fixed_from_bottom"))

    # emoji: explicit list, checked
    sfx, last_t, last_chunk = [], -99, -9
    for e in spec.get("emoji", []):
        if any(ch in BAN_EMOJI for ch in e["emoji"]):
            raise SystemExit(f"emoji {e['emoji']} is on the ban list (no reaction faces / fire / 100)")
        wi, tt = idx[e["at"]], T[e["at"]]
        k = next((n for n, c in enumerate(chunks) if wi in c["idx"]), None)
        if k is None:
            raise SystemExit(f"emoji at {e['at']!r}: its word is under the title or a lockup, so no caption carries it")
        if k - last_chunk < cfg.get("emoji_chunk_gap", 2) or tt - last_t < cfg.get("emoji_min_gap", 3.0):
            raise SystemExit(f"emoji at {e['at']!r}: needs at least 3 s and a caption in between after the previous emoji")
        tp = max(chunks[k]["show"] + 0.02, min(tt, chunks[k]["show_end"] - 0.40))   # at its word, but early enough to be seen 0.4 s
        chunks[k]["emoji"] = (e["emoji"], tp)
        sfx.append(("pop", r3(tp), -26))
        last_t, last_chunk = tt, k

    epdir = spec.get("photos", {}).get("dir", "assets/photos")
    clips, tl = [], []
    if ti:
        cs = ti.get("small", "")
        if fset:   # heading in Onest with one accent word (Cormorant Garamond bold italic, blue, 1.12em); "\n" in head breaks the line
            title_in = (f'<div class="hd" style="font-size:{ti.get("head_px", 104)}px">{esc(ti["head"]).replace(chr(10), "<br>")}'
                        f'<span class="ac">{esc(ti["accent"])}</span></div>')
        else:
            title_in = (f'<div class="sm" style="font-size:{ti.get("small_px", 90)}px;height:{ti.get("small_px", 90)}px">{esc(cs)}</div>'
                        f'<div class="bg" style="font-size:{ti["big_px"]}px">{esc(ti["big"])}</div>')
        clips.append(f'<div id="title" class="clip lock" data-start="0" data-duration="{r3(title_end + 0.4)}" data-track-index="2" style="top:{0}px">' + title_in + '</div>')
        tl.append("tl.from('#title',{opacity:0,duration:.25,ease:'none'},0);")
        tl.append(f"tl.to('#title',{{opacity:0,duration:.25,ease:'none'}},{r3(title_end)});")
        tl.append(f"tl.set('#title',{{opacity:0}},{r3(title_end + 0.25)});")
        title_top = int(float(np.max(chin[(ts >= 0) & (ts <= title_end)])) + 24)
        clips[-1] = clips[-1].replace('style="top:0px"', f'style="top:{title_top}px"')

    acc = {norm(a) for a in cfg.get("accent", [])}    # words shown in the accent font (Cormorant Garamond bold italic, accent colour) inside captions
    for k, c in enumerate(chunks):
        inner = " ".join(f'<span class="ac">{esc(t)}</span>' if norm(t) in acc else esc(t) for t in c["tok"])
        r2 = [t for t, ix in zip(c["tok"], c["tidx"]) if any(i in row2 for i in ix)] if row2 else []
        if r2:
            inner = " ".join(esc(t) for t, ix in zip(c["tok"], c["tidx"]) if not any(i in row2 for i in ix))
            c["row2"] = " ".join(r2)
        if c["emoji"]:
            inner += f'<img id="e{k:03d}" class="em" src="{emoji_src(c["emoji"][0], epdir)}" alt="">'
            tt = c["emoji"][1]
            tl.append(f"tl.fromTo('#e{k:03d}',{{scale:0,rotation:-6,opacity:0}},{{scale:1.22,rotation:-6,opacity:1,duration:.1,ease:'power2.out'}},{r3(tt)});")
            tl.append(f"tl.to('#e{k:03d}',{{scale:1,duration:.1,ease:'power1.inOut',overwrite:'auto'}},{r3(tt + 0.1)});")
        if c.get("row2"):
            inner = f'<span class="r1">{inner}</span><span class="r2">{esc(c["row2"].rstrip(".,:;"))}</span>'
        clips.append(f'<div id="c{k:03d}" class="clip cap" data-start="{c["show"]}" data-duration="{int((c["show_end"] - c["show"]) * 1000) / 1000}" '
                     f'data-track-index="7" style="top:{c["yc"] - LINE_H // 2}px">{inner}</div>')

    tr = spec.get("tree")
    if tr:
        t0, hold = T[tr["at"]], tr.get("hold", 4.0)
        lines = "".join(f'<span id="tr{n}">{esc(x)}</span>' for n, x in enumerate(tr["lines"]))
        clips.append(f'<pre id="tree" class="clip tree" data-start="{r3(t0)}" data-duration="{r3(hold + 0.4)}" data-track-index="5">{lines}</pre>')
        for n in range(len(tr["lines"])):
            tl.append(f"tl.fromTo('#tr{n}',{{opacity:0,x:-14}},{{opacity:1,x:0,duration:.25,ease:'power2.out'}},{r3(t0 + 0.1 + n * 0.45)});")
            sfx.append(("key", r3(t0 + 0.1 + n * 0.45), -32))
        tl.append(f"tl.to('#tree',{{opacity:0,duration:.35,ease:'none'}},{r3(t0 + hold)});")
        tl.append(f"tl.set('#tree',{{opacity:0}},{r3(t0 + hold + 0.35)});")

    photo_plan, broll_plan = [], []
    ph = spec.get("photos")
    if ph and ph.get("items"):
        from PIL import Image
        pdir, top, max_h = ph.get("dir", "assets/photos"), ph.get("top", 248), ph.get("max_h", 244)
        fts = np.array([x["t"] for x in face["samples"]], float)
        headtop = np.array([x["cy"] - 0.8 * x["size"] for x in face["samples"]], float)   # estimate of the top of the hair
        for n, it in enumerate(ph["items"]):
            of, slot, gap = it.get("of", 1), it.get("slot", 0), 20
            t_in, t_out = fr(T[it["in"]] + it.get("in_off", -0.05)), fr(T[it["out"][0]] + it["out"][1])
            ws = (960 - gap * (of - 1)) / of
            h = min(max_h, int(ws / 1.6)) if it["kind"] == "shot" else min(max_h, int(ws / 1.9))
            if it["kind"] == "mark":                            # cut-out logo: no card, a fixed box, the group centred as a row
                mk = ph.get("mark_px", 210)
                w = h = mk
                x = int(round((1080 - (of * mk + (of - 1) * ph.get("mark_gap", 70))) / 2 + slot * (mk + ph.get("mark_gap", 70))))
                y = top + (max_h - h) // 2
                m = (fts >= t_in) & (fts <= t_out)
                room = float(headtop[m].min()) - 12 - (y + h) if m.any() else 0
                if room < 0:
                    print(f"  note: photo {it['img']} at {t_in}s ends {-room:.0f}px below the estimated top of the hair")
                tid = f"p{n:02d}"
                clips.append(f'<div id="{tid}" class="clip photo mark" data-start="{t_in}" data-duration="{r3(t_out - t_in + 0.05)}" data-track-index="{20 + n}" '
                             f'style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><img src="{pdir}/{it["img"]}" alt=""></div>')
                tl.append(f"tl.fromTo('#{tid}',{{opacity:0,y:-20,scale:.85}},{{opacity:1,y:0,scale:1,duration:.24,ease:'back.out(1.6)'}},{t_in});")
                tl.append(f"tl.to('#{tid}',{{opacity:0,y:-8,duration:.15,ease:'power1.in'}},{r3(t_out - 0.15)});")
                tl.append(f"tl.set('#{tid}',{{opacity:0}},{t_out});")
                photo_plan.append({"img": it["img"], "t": t_in, "to": t_out, "x": x, "y": y, "w": w, "h": h, "roomAboveHair": int(room)})
                continue
            if it["kind"] == "shot":
                im = Image.open(proj / pdir / it["img"])
                asp = im.size[0] / im.size[1]
                w = min(int(ws), int(round(h * asp)))          # never wider than its slot
                h = int(round(w / asp))
            else:
                w = int(ws)
            x = int(round(60 + slot * (ws + gap) + (ws - w) / 2))
            y = top + (max_h - h) // 2                            # centred in the zone so mixed cards line up
            m = (fts >= t_in) & (fts <= t_out)
            room = float(headtop[m].min()) - 12 - (y + h) if m.any() else 0
            if room < 0:
                print(f"  note: photo {it['img']} at {t_in}s ends {-room:.0f}px below the estimated top of the hair")
            rot = it.get("rot", (-1.5, 1.5)[slot % 2] if of == 2 else 0)
            tid = f"p{n:02d}"
            clips.append(f'<div id="{tid}" class="clip photo {it["kind"]}" data-start="{t_in}" data-duration="{r3(t_out - t_in + 0.05)}" data-track-index="{20 + n}" '
                         f'style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><img src="{pdir}/{it["img"]}" alt=""></div>')
            tl.append(f"tl.fromTo('#{tid}',{{opacity:0,y:-22,scale:.92,rotation:{rot}}},{{opacity:1,y:0,scale:1,rotation:{rot},duration:.22,ease:'power3.out'}},{t_in});")
            tl.append(f"tl.to('#{tid}',{{opacity:0,y:-10,duration:.15,ease:'power1.in'}},{r3(t_out - 0.15)});")
            tl.append(f"tl.set('#{tid}',{{opacity:0}},{t_out});")
            photo_plan.append({"img": it["img"], "t": t_in, "to": t_out, "x": x, "y": y, "w": w, "h": h, "roomAboveHair": int(room)})

    def tref(x):    # an anchor name, or plain seconds on the edited timeline (new, used by "broll" and "pages")
        return float(x) if isinstance(x, (int, float)) else T[x]

    for n, g in enumerate(spec.get("gfx", [])):
        gid = f"gx{n}"
        t_in, t_out = fr(tref(g["in"]) + g.get("in_off", 0.0)), fr(tref(g["out"][0]) + g["out"][1])
        if t_out - t_in < 1.0:
            raise SystemExit(f"gfx {n} ({g['kind']}): on screen for {t_out - t_in:.2f}s, needs at least 1 s")
        if g["kind"] == "scene":    # line drawings that draw on, move, turn and shake with the words (mgl/scene.py)
            def sref(a):
                return tref(a[0]) + a[1] if isinstance(a, list) else tref(a)
            svg_sc, tl_sc = gsc.build(g, gid, t_in, t_out, sref)
            if g.get("scrim"):    # a soft dark fade at the top so white lines read over a bright ceiling
                clips.append(f'<div id="{gid}s" class="clip scr" data-start="{t_in}" data-duration="{r3(t_out - t_in + 0.05)}" data-track-index="{70 + n}" '
                             f'style="background:linear-gradient(rgba(0,0,0,{g["scrim"]}),rgba(0,0,0,{round(g["scrim"] * 0.5, 2)}) 60%,rgba(0,0,0,0))"></div>')
                tl.append(f"tl.fromTo('#{gid}s',{{opacity:0}},{{opacity:1,duration:.4,ease:'none'}},{t_in});")
                tl.append(f"tl.to('#{gid}s',{{opacity:0,duration:.45,ease:'none'}},{r3(t_out - 0.45)});")
                tl.append(f"tl.set('#{gid}s',{{opacity:0}},{t_out});")
            clips.append(f'<div id="{gid}" class="clip gfx" data-start="{t_in}" data-duration="{r3(t_out - t_in + 0.05)}" data-track-index="{40 + n}" '
                         f'style="left:0;top:{g.get("top", 30)}px;width:1080px;filter:drop-shadow(0 0 3px rgba(0,0,0,.7)) drop-shadow(0 2px 10px rgba(0,0,0,.4))">{svg_sc}</div>')
            tl.extend(tl_sc)
            for sa in ([g["shake_at"]] if g.get("shake_at") is not None else []):    # 3-frame screen shake (the crash)
                ts0 = r3(sref(sa))
                tl.append(f"tl.to('#spk-wrap',{{keyframes:[{{x:-14,y:6,duration:.033}},{{x:12,y:-5,duration:.033}},{{x:-7,y:3,duration:.033}},{{x:0,y:0,duration:.05}}]}},{ts0});")
                tl.append(f"tl.to('#{gid}',{{keyframes:[{{x:-10,duration:.033}},{{x:9,duration:.033}},{{x:-5,duration:.033}},{{x:0,duration:.05}}]}},{ts0});")
            tl.append(f"tl.fromTo('#{gid}',{{opacity:0,y:10}},{{opacity:1,y:0,duration:.4,ease:'power2.out'}},{r3(t_in)});")
            tl.append(f"tl.to('#{gid}',{{opacity:0,y:-8,duration:.45,ease:'power2.in'}},{r3(t_out - 0.45)});")
            tl.append(f"tl.set('#{gid}',{{opacity:0}},{t_out});")
            continue
        if g["kind"] == "broll":    # full-bleed cutaway of the creator's own footage (tools/prep_broll.py); the voice keeps going, the clip is muted; captions stay on top
            bdir = spec.get("broll", {}).get("dir", "assets/broll")
            if not (proj / bdir / g["clip"]).exists():
                raise SystemExit(f"gfx {n}: {bdir}/{g['clip']} is missing, run: python3 tools/prep_broll.py {proj}")
            shade = g.get("shade", 0.3)
            clips.append(f'<div id="{gid}" class="bro"><div id="{gid}z" class="bz"><video id="{gid}v" src="{bdir}/{g["clip"]}" muted playsinline data-start="{t_in}" '
                         f'data-duration="{r3(t_out - t_in)}" data-media-start="{g.get("media_start", 0)}" data-track-index="{30 + n}"></video></div>'
                         f'<div class="bsh" style="background:rgba(0,0,0,{shade})"></div></div>')
            tl.append(f"tl.set('#{gid}',{{opacity:1}},{t_in});")
            tl.append(f"tl.fromTo('#{gid}z',{{scale:1}},{{scale:{g.get('push', 1.05)},duration:{r3(t_out - t_in)},ease:'none'}},{t_in});")
            tl.append(f"tl.set('#{gid}',{{opacity:0}},{r3(t_out)});")
            broll_plan.append({"clip": g["clip"], "t": t_in, "to": t_out, "media_start": g.get("media_start", 0)})
            continue
        if g.get("dim"):
            clips.append(f'<div id="{gid}d" class="clip dim" data-start="{t_in}" data-duration="{r3(t_out - t_in + 0.05)}" data-track-index="3" '
                         f'style="background:rgba(0,0,0,{g["dim"]})"></div>')
            tl.append(f"tl.fromTo('#{gid}d',{{opacity:0}},{{opacity:1,duration:.3,ease:'none'}},{t_in});")
            tl.append(f"tl.to('#{gid}d',{{opacity:0,duration:.3,ease:'none'}},{r3(t_out - 0.3)});")
            tl.append(f"tl.set('#{gid}d',{{opacity:0}},{t_out});")
        w, y = g.get("w", 980 if g["kind"] in ("shot", "pages") else 740), g.get("top", 300)
        x = g.get("left", (1080 - w) // 2)
        if g["kind"] == "shot":
            pdir = spec.get("photos", {}).get("dir", "assets/photos")
            clips.append(f'<div id="{gid}" class="clip gfx gshot" data-start="{t_in}" data-duration="{r3(t_out - t_in + 0.05)}" data-track-index="4" '
                         f'style="left:{x}px;top:{y}px;width:{w}px"><img src="{pdir}/{g["img"]}" alt=""></div>')
            tl.append(f"tl.fromTo('#{gid}',{{opacity:0,scale:.94,y:14}},{{opacity:1,scale:1,y:0,duration:.4,ease:'power3.out'}},{r3(t_in + 0.1)});")
            tl.append(f"tl.fromTo('#{gid} img',{{scale:1}},{{scale:1.06,duration:{r3(t_out - t_in)},ease:'none'}},{t_in});")
        elif g["kind"] == "pages":    # several same-size screenshots flipped one after another inside one card
            from PIL import Image
            pdir = spec.get("photos", {}).get("dir", "assets/photos")
            sizes = {Image.open(proj / pdir / im).size for im in g["imgs"]}
            if len(sizes) != 1:
                raise SystemExit(f"gfx {n} (pages): images must all have the same size, got {sorted(sizes)}")
            iw, ih = sizes.pop()
            h, hold, first = int(round(w * ih / iw)), g.get("hold", 0.8), g.get("first", 0.55)
            if t_in + first + (len(g["imgs"]) - 1) * hold > t_out - 0.25:
                raise SystemExit(f"gfx {n} (pages): {len(g['imgs'])} pages x {hold}s do not fit between {t_in} and {t_out}")
            inner = "".join(f'<img src="{pdir}/{im}" alt="">' for im in g["imgs"])
            clips.append(f'<div id="{gid}" class="clip gfx gshot gpages" data-start="{t_in}" data-duration="{r3(t_out - t_in + 0.05)}" data-track-index="4" '
                         f'style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><div id="{gid}i" class="gpi">{inner}</div></div>')
            tl.append(f"tl.fromTo('#{gid}',{{opacity:0,scale:.94,y:14}},{{opacity:1,scale:1,y:0,duration:.4,ease:'power3.out'}},{r3(t_in + 0.1)});")
            for k in range(1, len(g["imgs"])):
                tl.append(f"tl.to('#{gid}i',{{y:{-k * h},duration:.2,ease:'power2.inOut'}},{r3(t_in + first + k * hold - 0.2)});")
        elif g["kind"] == "stack":    # cards that land one after another and stay, each tilted a little (e.g. a pile of screenshots)
            pdir = spec.get("photos", {}).get("dir", "assets/photos")
            dy0 = {"top": -70, "bottom": 90}[g.get("from", "top")]
            inner = ""
            for k, it in enumerate(g["items"]):
                tk = fr(tref(it["at"]) + it.get("off", 0.0))
                if not t_in <= tk < t_out - 0.3:
                    raise SystemExit(f"gfx {n} (stack): card {k} lands at {tk}s, outside {t_in}-{t_out}")
                hh = it.get("h", g.get("h"))
                st = f'left:{it.get("dx", 0)}px;top:{it.get("dy", 0)}px;width:{it.get("w", w)}px' + (f";height:{hh}px" if hh else "")
                inner += f'<div id="{gid}s{k}" class="gsk"{" data-h" if hh else ""} style="{st}"><img src="{pdir}/{it["img"]}" alt=""></div>'
                rot = it.get("rot", 0)
                tl.append(f"tl.fromTo('#{gid}s{k}',{{opacity:0,y:{dy0},rotation:{rot * 2}}},{{opacity:1,y:0,rotation:{rot},duration:.3,ease:'power3.out'}},{tk});")
                if g.get("sfx", "tap"):
                    sfx.append((g.get("sfx", "tap"), r3(tk + 0.22), g.get("sfx_db", -30)))
            clips.append(f'<div id="{gid}" class="clip gfx gstack" data-start="{t_in}" data-duration="{r3(t_out - t_in + 0.05)}" data-track-index="4" '
                         f'style="left:{x}px;top:{y}px;width:{w}px">{inner}</div>')
        else:
            if g["kind"] == "tree":
                if g.get("blue_at"):    # draw the white tree fast enough to be finished when the word for the blue links is said
                    bl = T[g["blue_at"]] - t_in
                    sc = min(1.0, max(0.6, (bl - 0.25) / 3.6))
                    vb, paths = gl.tree(blue_at=round(max(bl, 3.6 * sc), 2), scale=round(sc, 3))
                else:
                    vb, paths = gl.tree()
            elif g["kind"] == "numline":
                vb, paths = gl.zero_to_one()
            elif g["kind"] == "bar":    # context-window bar: "mark_at" = when the first `frac` turns blue (anchor or seconds)
                frac = g.get("frac", 0.4)
                t_mark = tref(g["mark_at"]) + g.get("mark_off", 0.0)
                vb, paths = gl.window_bar(mark=round(t_mark - t_in - 0.15, 2), frac=frac)
                bar_labels = (g.get("label_left", "0"), g.get("label_right", "1M"), g.get("label_mark", "400K"), round(30 + frac * 540))
            elif g["kind"] == "icons":    # small line icons, each drawn when its word is said (mgl/lines.py ICONS): items [{"icon", "x", "y", "at", ...}]
                vb = g.get("vb", "0 0 600 140")
                paths, idur = gl.icons(g["items"], lambda a: round(tref(a) - t_in - 0.15, 2), lambda ch: emoji_src(ch, spec.get("photos", {}).get("dir", "assets/photos")))
            else:
                raise SystemExit(f"gfx kind {g['kind']!r} unknown (shot, pages, stack, broll, tree, numline, bar, icons)")
            clips.append(f'<div id="{gid}" class="clip gfx{" gic" if g["kind"] == "icons" else ""}" data-start="{t_in}" data-duration="{r3(t_out - t_in + 0.05)}" data-track-index="4" '
                         f'style="left:{x}px;top:{y}px;width:{w}px{(";filter:drop-shadow(0 0 3px rgba(0,0,0,.6)) drop-shadow(0 2px 8px rgba(0,0,0,.35))" if g.get("smooth") else ";filter:drop-shadow(0 1px 3px rgba(0,0,0,.6))") if g["kind"] == "icons" else ""}">'
                         f'{gl.svg(vb, paths, gid, numline=g["kind"] == "numline", bar=bar_labels if g["kind"] == "bar" else None, emoji_src=lambda ch: emoji_src(ch, spec.get("photos", {}).get("dir", "assets/photos")))}</div>')
            for i, (_d, t, _c) in enumerate(paths):
                if _d.startswith("PIC:"):    # a real image (logo, screenshot) inside an icons graphic: eases in
                    tl.append(f"tl.fromTo('#{gid}p{i}',{{opacity:0,y:8}},{{opacity:1,y:0,duration:.5,ease:'power2.out'}},{r3(t_in + 0.15 + t)});")
                    continue
                if _d.startswith("IMG:"):    # an Apple emoji inside an icons graphic: pops in like the caption emoji
                    tl.append(f"tl.fromTo('#{gid}p{i}',{{opacity:0,scale:0}},{{opacity:1,scale:1,duration:.25,ease:'back.out(2)',svgOrigin:'{_d.split(':')[2]} {_d.split(':')[3]}'}},{r3(t_in + 0.15 + t)});")
                    continue
                dd = g.get("fill_dur", 0.6) if (g["kind"] == "bar" and i == 3) else 0.6    # the blue fill of a bar may travel slowly (a progress line)
                if g["kind"] == "icons":
                    dd = idur[i]
                if g.get("smooth"):    # slower, eased in and out
                    dd = round(dd * 1.6, 2)
                ds = f"{dd:g}"[1:] if 0 < dd < 1 else f"{dd:g}"    # .6 as before (keeps older reels' index.html identical)
                ease = "sine.inOut" if g.get("smooth") else ("none" if dd > 0.6 else "power1.out")
                tl.append(f"tl.fromTo('#{gid}p{i}',{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:{ds},ease:'{ease}'}},{r3(t_in + 0.15 + t)});")
            if g["kind"] == "bar":
                tl.append(f"tl.from('#{gid} .lab:not(.k)',{{opacity:0,duration:.3,ease:'none'}},{r3(t_in + 0.3)});")
                tl.append(f"tl.fromTo('#{gid} .k',{{opacity:0}},{{opacity:1,duration:.3,ease:'none'}},{r3(t_mark + 0.15)});")
                tl.append(f"tl.to('#{gid}p0',{{opacity:.3,duration:.4,ease:'none'}},{r3(t_mark + 0.15)});")
            if g["kind"] == "numline":
                tl.append(f"tl.from('#{gid} .lab',{{opacity:0,duration:.3,ease:'none'}},{r3(t_in + 0.3)});")
                tl.append(f"tl.fromTo('#{gid} .dot',{{attr:{{cx:30}}}},{{attr:{{cx:570}},duration:1.6,ease:'power2.inOut'}},{r3(t_in + 0.65)});")
        if g.get("smooth"):
            tl.append(f"tl.fromTo('#{gid}',{{opacity:0,y:10}},{{opacity:1,y:0,duration:.4,ease:'power2.out'}},{r3(t_in)});")
            tl.append(f"tl.to('#{gid}',{{opacity:0,y:-8,duration:.45,ease:'power2.in'}},{r3(t_out - 0.45)});")
        else:
            tl.append(f"tl.to('#{gid}',{{opacity:0,duration:.25,ease:'none'}},{r3(t_out - 0.25)});")
        tl.append(f"tl.set('#{gid}',{{opacity:0}},{t_out});")

    if cta:
        ctop = cta[0]["top"] if "top" in cta[0] else int(float(np.interp(cta_t, ts, chin)) + 24)
        s0 = fr(T[cta[0]["small_at"]])
        clips.append(f'<div id="cs" class="clip lock" data-start="{s0}" data-duration="{r3(DUR - s0)}" data-track-index="8" style="top:{ctop}px">'
                     f'<div class="{"lbl" if fset else "sm"}">{esc(cta[0]["small"].replace(chr(0x1F4AC), "")).strip()} <img class="em2" src="{emoji_src(chr(0x1F4AC), epdir)}" alt=""></div></div>')
        tl.append(f"tl.from('#cs',{{opacity:0,y:18,duration:.3,ease:'power3.out'}},{s0});")
        for n, c in enumerate(cta):
            b0 = fr(T[c["big_at"]])
            b1 = fr(T[cta[n + 1]["big_at"]]) if n + 1 < len(cta) else DUR
            clips.append(f'<div id="cb{n}" class="clip lock" data-start="{b0}" data-duration="{r3(b1 - b0)}" data-track-index="{9 + n}" style="top:{ctop + 90 - 6}px">'
                         f'<div class="{"acbig" if fset else "bg"}" style="font-size:{c["big_px"]}px">{esc(c["big"])}</div>' + (f'<div class="note">{esc(c["note"])}</div>' if c.get("note") else "") + '</div>')
            tl.append(f"tl.from('#cb{n}',{{opacity:0,scale:.92,duration:.2,ease:'power3.out'}},{b0});")

    fam_css = fonts.css(fams)
    fonts.install(fams, proj / "assets/fonts")
    extra_css = (f":root{{--accent:{fx.get('accent', fset['accent'])}}}" + fset["css"]) if fset else ""
    if fset and cfg.get("accent"):
        extra_css += CAP_ACCENT_CSS
    if cfg.get("row2"):
        extra_css += CAP_ROWS_CSS.replace("ROW2PX", str(cfg.get("row2_px", 124)))
    if spec.get("gfx"):
        extra_css += GFX_CSS
        if any(g["kind"] == "stack" for g in spec["gfx"]):
            extra_css += STACK_CSS
        if any(g["kind"] in ("pages", "broll", "bar", "icons") for g in spec["gfx"]):
            extra_css += GFX_CSS_MORE
    if any(g["kind"] == "scene" for g in spec.get("gfx", [])):
        extra_css += ".scr{position:absolute;left:0;top:0;width:1080px;height:720px;z-index:1;opacity:0}"
    if spec.get("punch"):    # alternate the framing at every cut (100 % <-> punch %), centred on the face, so a jump reads as an edit
        sc = spec["punch"].get("scale", 1.1)
        fs = face["samples"]
        fts = np.array([q["t"] for q in fs])
        fcx = np.array([q["cx"] if q.get("found") else np.nan for q in fs], float)
        fcy = np.array([q["cy"] if q.get("found") else np.nan for q in fs], float)
        ok = ~np.isnan(fcx)
        for k, kp in enumerate(edl["keeps"]):
            if k == 0:
                continue
            t0 = fr(kp["start"])
            m = (fts >= kp["start"]) & (fts <= kp["end"]) & ok
            cx = float(np.median(fcx[m])) if m.any() else 540.0
            cy = float(np.median(fcy[m])) if m.any() else 760.0
            tl.append(f"tl.set('#spk-wrap',{{scale:{sc if k % 2 else 1},transformOrigin:'{int(cx)}px {int(cy)}px'}},{t0});")
    if spec.get("theme") == "light":   # board mode: captions on a white page, so dark text and no black glow; added last so it wins
        extra_css += LIGHT_CSS
    if not skip_audio:
        audio.build_mix(proj, sorted(sfx, key=lambda x: x[1]), DUR, **({"chain": spec["audio"]["chain"]} if spec.get("audio", {}).get("chain") else {}))
        limit_mix(proj / "assets/mix.wav", 0.70)
    body = (f'<div id="reel" data-composition-id="reel" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">\n'
            f'<div id="spk-wrap"><video id="spk" src="assets/aroll.mp4" muted playsinline data-start="0" data-duration="{DUR}" data-track-index="0"></video></div>\n'
            + "\n".join(clips) + "\n"
            f'<audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{DUR}" data-track-index="1" data-volume="1"></audio>\n</div>')
    script = ("<script>window.__timelines=window.__timelines||{};const tl=gsap.timeline({paused:true});\n" + "\n".join(tl) + "\nwindow.__timelines['reel']=tl;</script>")
    doc = (f'<!doctype html>\n<html lang="{spec.get("lang", "mn")}"><head><meta charset="utf-8"><title>{spec.get("title_text", proj.name)}</title>\n'
           f'<script src="assets/gsap.min.js"></script>\n<style>{fam_css}\n{CSS}{extra_css}</style></head>\n<body>\n{body}\n{script}\n</body></html>\n')
    (proj / "index.html").write_text(doc, encoding="utf-8")

    plan = {"mode": "walk", "fps": FPS, "duration": DUR,
            "scenes": ([{"id": "s01-title", "start": 0.0, "end": r3(title_end), "layout": "face"}] if ti else []) + [
                       {"id": "s02-talk", "start": r3(title_end), "end": r3(cta_t), "layout": "face"},
                       {"id": "s03-cta", "start": r3(cta_t), "end": DUR, "layout": "face"}],
            "anchors": {k: r3(v) for k, v in T.items()}, "captionChunks": len(chunks),
            "photos": photo_plan, **({"broll": broll_plan} if broll_plan else {}), "captionsUnderTitle": dropped_title, "captionsClampedAtBandBottom": clamped, "faceFoundShare": round(found, 3),
            "chunks": [{"t": r3(c["show"]), "to": r3(c["show_end"]), "text": " ".join(c["tok"]), "yc": c["yc"], "chin": c["chin"], "emoji": c["emoji"][0] if c["emoji"] else None} for c in chunks]}
    (proj / "assets/plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False))
    print(f"index.html written (walk): {len(chunks)} caption chunks, {len(sfx)} cues, duration {DUR}s; face found {found:.0%}; "
          f"{clamped} captions pinned at the band bottom; {len(dropped_title)} under the title")
    return plan
