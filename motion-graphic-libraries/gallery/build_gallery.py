"""Build the component gallery page (gallery/site/index.html): every library component, live, plus the look lab.

The page is for looking at the library, not for editing. Each specimen plays the real component timeline (the same code that
builds a reel) on demo timings over a placeholder frame (no footage, no faces). The look mixer in the top bar puts any colour
palette and any font pairing on every themed card at once.

usage: python3 motion-graphic-libraries/gallery/build_gallery.py      -> gallery/site/index.html (+ assets/)
Publish: the artifact tool takes the files in gallery/site/ (index.html, assets/gsap.min.js, assets/fonts/*).
"""
import html
import json
import shutil
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIB = HERE.parent
sys.path.insert(0, str(LIB))

from mgl import fonts, kit, looks, theme  # noqa: E402
from mgl.components import ORIGINAL, REGISTRY, THEMED  # noqa: E402
from mgl.components.showcase import mongolian_badge  # noqa: E402
from mgl.util import fr, r3  # noqa: E402

SITE = HERE / "site"
SCALE = 0.36
AVATAR = ("data:image/svg+xml;utf8," + "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 112 112'><rect width='112' height='112' fill='%23DDD8FF'/>"
          "<circle cx='56' cy='44' r='20' fill='%235440F0'/><path d='M14 112c4-30 24-42 42-42s38 12 42 42z' fill='%235440F0'/></svg>")
GROUPS = ["Numbers", "Money and proof", "Ideas", "Looks"]
GROUP_NOTE = {
    "Numbers": "Cards that are about one number or one line of time.",
    "Money and proof": "Things that look like a real app or a real document: they make a claim feel true.",
    "Ideas": "Cards shaped like a thought: a pipeline, a slot machine that lands, a quote.",
    "Looks": "The two cards that show a font pairing or a colour palette themselves, cycling through several in one beat.",
}

GALLERY_CSS = """
html,body{width:auto;height:auto;overflow:auto;background:#F5F6F8;color:#15171C}
body{margin:0;padding:0 0 80px}
.wrap{max-width:1180px;margin:0 auto;padding:0 28px}
header{padding:48px 0 8px}
header h1{font-size:44px;letter-spacing:-.03em;margin:0 0 10px;font-weight:800}
header p{font-size:18px;line-height:1.55;color:#4B5262;max-width:780px;margin:0 0 8px}
nav.jump{display:flex;gap:8px;flex-wrap:wrap;margin:20px 0 0}
nav.jump a{font:700 14px Inter,sans-serif;color:#15171C;text-decoration:none;background:#fff;border:2px solid #E4E7EE;border-radius:999px;padding:6px 14px}
nav.jump a:hover{border-color:#5440F0;color:#5440F0}
.mixer{position:sticky;top:0;z-index:50;background:rgba(245,246,248,.94);backdrop-filter:blur(8px);border-bottom:2px solid #E4E7EE;margin:22px -28px 0;padding:10px 28px 12px}
.mixer .row{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:4px 0}
.mixer h4{margin:0 10px 0 0;font:800 12px Inter,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#4B5262;min-width:70px}
.chip{border:2px solid #E4E7EE;background:#fff;border-radius:999px;padding:4px 12px 5px;font:700 14px Inter,sans-serif;cursor:pointer;color:#15171C;display:inline-flex;align-items:center;gap:7px;line-height:1.2}
.chip:hover{border-color:#5440F0}.chip.on{border-color:#15171C;background:#15171C;color:#fff}
.chip .dots{display:inline-flex}.chip .dots i{width:13px;height:13px;border-radius:50%;margin-left:-3px;border:1.5px solid #fff;display:block}.chip .dots i:first-child{margin-left:0}
.chip small{font:600 11px Inter,sans-serif;opacity:.6}
.lab{margin-top:40px}
.lab h2,.grp h2{font-size:34px;letter-spacing:-.025em;margin:0 0 6px;font-weight:800}
.lab p.sub,.grp p.sub{font-size:16px;color:#4B5262;max-width:760px;margin:0 0 20px;line-height:1.5}
.board{background:var(--bg);border-radius:26px;padding:22px;border:2px solid #E4E7EE}
.pgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:16px}
.pc{background:var(--card);border:2px solid var(--line);border-radius:22px;padding:20px 22px 18px;color:var(--ink);cursor:pointer;position:relative;font-family:var(--f-body)}
.pc:hover,.pc.on{border-color:var(--accent)}.pc.on:after{content:"in use";position:absolute;right:14px;top:14px;font:800 11px Inter;letter-spacing:.08em;text-transform:uppercase;color:var(--on);background:var(--accent);border-radius:999px;padding:3px 10px}
.pc .top{display:flex;gap:8px;align-items:center;margin-bottom:6px}
.pc .nm{font:800 13px Inter;letter-spacing:.06em;text-transform:uppercase;background:var(--soft);color:var(--accent);border-radius:999px;padding:3px 11px}
.pc .bd{font:800 12px Inter;border-radius:999px;padding:3px 10px;color:#fff}.pc .bd.ok{background:#1FA67A}.pc .bd.no{background:#B4461E}
.pc .aa{font-family:var(--f-display);font-weight:var(--w-display);font-style:var(--s-display);font-stretch:var(--st-display);letter-spacing:var(--ls-display);font-size:calc(104px*min(var(--k-display),1));line-height:1.05;color:var(--accent)}
.pc .hl{font-family:var(--f-display);font-weight:var(--w-display);font-style:var(--s-display);font-stretch:var(--st-display);letter-spacing:var(--ls-display);text-transform:var(--tt-display);font-size:calc(32px*min(var(--k-display),1.1));line-height:1.08;margin:2px 0 8px}
.pc .kk{font-family:var(--f-accent);font-weight:var(--w-accent);font-style:var(--s-accent);font-stretch:var(--st-accent);letter-spacing:var(--ls-accent);text-transform:var(--tt-accent);font-size:calc(19px*var(--k-accent));color:var(--muted)}
.pc .bt{font-family:var(--f-body);font-weight:var(--w-body);font-size:15px;line-height:1.4;margin:8px 0 6px}
.pc .gl{font-family:var(--f-body);font-weight:var(--w-body);font-size:15px;color:var(--muted);margin-bottom:8px}
.pc .sp{display:flex;gap:10px;border-top:2px solid var(--line);padding-top:8px;font:500 11.5px 'SFMono-Regular',Menlo,monospace;color:var(--muted)}
.pc .sp div{flex:1;min-width:0}.pc .sp b{display:block;font:700 14px/1.2 var(--f-body);color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.palgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:16px}
.pl{border-radius:22px;padding:16px;border:2px solid transparent;cursor:pointer;position:relative}
.pl:hover,.pl.on{border-color:#15171C}.pl.on:after{content:"in use";position:absolute;right:12px;top:12px;font:800 11px Inter;letter-spacing:.08em;text-transform:uppercase;color:#fff;background:#15171C;border-radius:999px;padding:3px 10px}
.pl h3{margin:0;font:800 20px Inter;letter-spacing:-.01em}.pl p{margin:3px 0 12px;font:500 13px/1.4 Inter;opacity:.75;max-width:270px}
.pl .sws{display:flex;gap:6px;margin-bottom:12px}.pl .sws div{flex:1;height:84px;border-radius:14px;border:1.5px solid rgba(128,128,128,.3);display:flex;align-items:flex-end;padding:0 0 7px 8px;font:700 10px 'SFMono-Regular',Menlo,monospace}
.pl .rat{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px}.pl .rat span{font:700 12px Inter;border-radius:999px;padding:3px 10px 4px;border:1.5px solid currentColor}
.pl .rat span.ok{background:#1FA67A;color:#fff;border-color:#1FA67A}
.pl .ui{display:flex;gap:10px;align-items:flex-end}.pl .ui b{display:block;width:30px;border-radius:7px 7px 3px 3px}.pl .ui em{font:800 12px Inter;font-style:normal;border-radius:999px;padding:5px 14px;margin-left:auto}
.matrix{display:grid;grid-template-columns:110px repeat(9,1fr);gap:6px;align-items:stretch}
.matrix .h{font:800 11px Inter;letter-spacing:.04em;text-transform:uppercase;color:#4B5262;display:flex;align-items:flex-end;justify-content:center;padding-bottom:4px;text-align:center}
.matrix .r{font:800 12px Inter;color:#4B5262;display:flex;align-items:center}
.lm{border:2px solid rgba(128,128,128,.25);border-radius:14px;height:78px;cursor:pointer;padding:0;position:relative;display:flex;align-items:center;justify-content:center}
.lm:hover{border-color:#15171C;transform:scale(1.04)}.lm.on{border-color:#15171C;box-shadow:0 0 0 3px #fff,0 0 0 5px #15171C}
.lm span{font-size:36px;line-height:1}.lm i{position:absolute;right:7px;bottom:7px;width:11px;height:11px;border-radius:50%}
.grp{margin-top:64px}
.spec{display:grid;grid-template-columns:auto 1fr;gap:38px;margin-top:40px;padding-top:34px;border-top:2px solid #E4E7EE;align-items:start}
.frame{width:calc(1080px*%(S)s);flex:none}
.view{width:calc(1080px*%(S)s);height:calc(1920px*%(S)s);border-radius:18px;overflow:hidden;box-shadow:0 20px 50px rgba(21,23,28,.14);border:2px solid #E4E7EE;background:#F5F6F8;position:relative}
.stage{position:absolute;left:0;top:0;width:1080px;height:1920px;transform:scale(%(S)s);transform-origin:0 0;overflow:hidden;background:var(--bg)}
.paperc{position:absolute;inset:0;background-image:linear-gradient(rgba(128,128,128,.12) 2px,transparent 2px),linear-gradient(90deg,rgba(128,128,128,.12) 2px,transparent 2px);background-size:72px 72px;background-position:-6px -6px}
.arcs{position:absolute;inset:0}
.phframe{position:absolute;left:90px;top:1150px;width:900px;height:600px;outline:4px solid var(--violet);z-index:5;
  background:linear-gradient(135deg,#C9CEDA,#E4E7EE);display:flex;align-items:center;justify-content:center;font-weight:700;font-size:44px;color:#8A93A6;letter-spacing:.02em}
.ctl{display:flex;align-items:center;gap:10px;margin-top:12px;width:calc(1080px*%(S)s)}
.ctl button{font:700 14px Inter,sans-serif;border:2px solid #E4E7EE;background:#fff;border-radius:10px;padding:6px 12px;cursor:pointer;color:#15171C}
.ctl button:hover{border-color:#5440F0;color:#5440F0}
.ctl input{flex:1;accent-color:#5440F0}
.ctl span{font:600 13px Inter,sans-serif;color:#4B5262;min-width:44px;text-align:right}
.info h2{font-size:30px;letter-spacing:-.02em;margin:0 0 4px;font-weight:800}
.info .ty{display:inline-block;font:700 13px 'SFMono-Regular',Menlo,monospace;color:#5440F0;background:#DDD8FF;border-radius:8px;padding:3px 9px;margin-bottom:14px}
.info p{font-size:17px;line-height:1.55;color:#4B5262;margin:0 0 16px}
.info h3{font-size:12px;letter-spacing:.1em;text-transform:uppercase;color:#4B5262;margin:20px 0 8px;font-weight:700}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chips span{background:#fff;border:2px solid #E4E7EE;border-radius:999px;padding:4px 12px;font:600 13px 'SFMono-Regular',Menlo,monospace}
.chips span em{font-style:normal;color:#8A93A6;margin-left:6px}
details{margin-top:18px}summary{cursor:pointer;font:700 13px Inter;color:#4B5262}
pre{background:#15171C;color:#E4E7EE;border-radius:14px;padding:16px 18px;font:13px/1.55 'SFMono-Regular',Menlo,monospace;overflow:auto;margin:10px 0 0;max-height:300px}
.note{font-size:14px;color:#4B5262}
@media(max-width:860px){.spec{grid-template-columns:1fr}.matrix{grid-template-columns:70px repeat(9,1fr)}.lm span{font-size:22px}}
""".replace("%(S)s", str(SCALE))

# the frame / hook / closing specimen (these are core pieces of the reel, not components)
FRAME_TL = [
    "tl.set('#spk-push',{x:90,y:1150,scale:0.8333},0);",
    "tl.fromTo('#spk-frame,#sel',{scale:1.12},{scale:1,duration:.75,ease:'power3.inOut'},.5);",
    "tl.fromTo('#cur',{x:1180,y:1960},{x:1091,y:1817,duration:.5,ease:'power2.out'},0);",
    "tl.to('#cur',{x:983,y:1745,duration:.75,ease:'power3.inOut'},.5);",
    "tl.to('#cur',{x:1030,y:1800,opacity:0,duration:.35,ease:'power2.in'},1.4);",
    "tl.from('#spk-frame,#sel',{opacity:0,duration:.25,ease:'none'},0);",
    "tl.from('#hook .l1',{y:50,opacity:0,duration:.5,ease:'power3.out'},.15);",
    "tl.from('#hook .l2',{y:40,opacity:0,scale:.92,duration:.45,ease:'back.out(1.6)'},.38);",
    "tl.to('#hook',{y:-70,opacity:0,duration:.4,ease:'power2.in'},3.1);",
    "tl.to('#spk-frame',{clipPath:'inset(0px 0px 0px 0px)',duration:.6,ease:'power3.inOut'},5.4);",
    "tl.to('#spk-push',{x:0,y:0,scale:1,duration:.6,ease:'power3.inOut'},5.4);",
    "tl.to('#sel',{opacity:0,duration:.2,ease:'none'},5.4);",
    "tl.to('#grad',{opacity:1,duration:.5,ease:'none'},5.4);",
    "tl.from('#cta .a',{y:40,opacity:0,duration:.35,ease:'power3.out'},5.8);",
    "tl.from('#cta .b',{y:40,opacity:0,scale:.8,duration:.4,ease:'back.out(2)'},5.95);",
    "tl.to('#cta .b',{scale:1.06,duration:.25,ease:'sine.inOut',yoyo:true,repeat:1},6.6);",
]

LEGACY = "--violet:{accent};--lilac:{soft};--graphite:{ink};--cloud:{bg};--mist:{line};--slate:{muted};--mint:{accent2};"


def legacy(name):
    return LEGACY.format(**looks.palette(name))


def arcs():
    return theme.ARCS.replace('id="arcs"', 'class="arcs"')


def frame_specimen():
    inner = (f'<div class="paperc"></div>{arcs()}'
             '<div id="spk-frame"><div id="spk-push"><div style="width:1080px;height:1920px;'
             'background:linear-gradient(160deg,#C9CEDA,#8A93A6);display:flex;align-items:center;justify-content:center;font:700 70px Inter;color:#F5F6F8">your A-roll</div></div></div>'
             f'<div id="sel">{theme.handles()}</div>{theme.CURSOR}'
             '<div id="hook"><div class="l1">Hook title, line one</div><div class="l2">key phrase on a pill</div></div>'
             '<div id="grad"></div><div id="cta"><div class="a">comment</div><div class="b">AI</div></div>')
    info = {"id": "frame", "type": "frame + hook + closing", "title": "The frame, the hook, the closing", "group": "core",
            "desc": ("Not a card: the fixed parts of every reel. The speaker sits in a selection frame (handles, a cursor drags it into place "
                     "in the first second), the hook title holds the first 3 s, and at the end the frame expands to full-bleed with a "
                     "closing lockup. The speaker crop follows the face automatically (OpenCV track, smoothed). Follows the palette."),
            "needs": [], "params": {"hook": {"line1": "Одоо AI", "pill": "hype-ийн peak дээр", "end": 3.1},
                                    "closing": {"after": "ai_end", "delay": 0.7, "min_tail": 2.2, "line": "comment", "pill": "AI"}},
            "sfx": [], "dur": 8.4, "themed": True}
    return inner, FRAME_TL, "", info


CAPS = [("одоо ингээд хамгийн", None), ("peak дээрээ очиж", "peak"), ("хөөс нь хагарлаа", "хагарлаа"), ("3 сараас хойшоо", "3 сараас")]


def caption_specimen():
    caps, tl = "", []
    for k, (text, pill) in enumerate(CAPS):
        t = 0.3 + k * 1.5
        body = " ".join(f'<b class="pill">{w}</b>' if w == pill or (pill and w in pill.split()) else w for w in text.split())
        caps += f'<div class="cap" id="gc{k}" style="font-size:96px;opacity:0"><span>{body}</span></div>'
        tl += [f"tl.fromTo('#gc{k}',{{opacity:0,y:18,scale:.94}},{{opacity:1,y:0,scale:1,duration:.14,ease:'power3.out'}},{t});",
               f"tl.set('#gc{k}',{{opacity:0}},{t + 1.38});"]
    inner = f'<div class="paperc"></div>{arcs()}<div class="phframe">{theme.handles()}your A-roll</div>{caps}'
    info = {"id": "captions", "type": "captions", "title": "Captions", "group": "core",
            "desc": ("1 to 3 words per caption, one style, never over the mouth. The key word sits on a pill (palette accent). Chunks break on pauses and "
                     "length; every chunk appears 2 frames before the word. English words are written in English via mgl/lexicon.json."),
            "needs": [], "params": {"captions": {"display": [[["хорин", "долоон", "оны"], "2027-ын"]], "pill": ["peak", "hype", "skill", "AI"],
                                                 "strong_break": 0.22}}, "sfx": [], "dur": 6.6, "themed": True}
    return inner, tl, "", info


def component_specimen(typ):
    cls = REGISTRY[typ]
    comp = cls(f"c-{typ}")
    themed = getattr(cls, "themed", False)
    demo = dict(cls.demo)
    dur = r3(max(demo.values()) + 3.0) if demo else r3(cls.min_dur * comp.pace + 2.4)
    ctx = types.SimpleNamespace(T=demo, r3=r3, fr=fr, start=0, end=dur, DUR=dur, T11=dur, hook_end=0)
    card = comp.html("").replace("assets/avatar.jpg", AVATAR)
    tl = [f"tl.from('#{comp.id}',{{y:90,opacity:0,duration:.45,ease:'power3.out'}},0.1);"] + comp.timeline(ctx)
    sfx = sorted({n for n, _, _ in comp.sfx(ctx)})
    inner = f'<div class="paperc"></div>{arcs()}<div class="phframe">{theme.handles()}your A-roll</div>{card}'
    if themed:
        enter = {"type": typ, "id": f"{typ.split('_')[0]}1", "enter": {"anchor": "<a spoken word>", "offset": -0.1},
                 "params": {"at": {b: "<anchor>" for b in cls.beats[:2]}}}
        needs = [(f"beat {b}", None) for b in cls.beats]
    else:
        enter = {"type": typ, "id": f"c-{typ}", "enter": {"anchor": cls.needs[0], "offset": -0.1}}
        needs = [(n, demo.get(n)) for n in cls.needs]
    info = {"id": typ, "type": typ, "title": typ.replace("_", " ").capitalize(), "desc": cls.description, "group": getattr(cls, "group", "original"),
            "needs": needs, "params": comp.p, "sfx": sfx, "dur": dur, "enter": enter, "themed": themed, "min_dur": getattr(cls, "min_dur", None)}
    return inner, tl, (kit.JS if themed else "") + comp.js(), info


# ---------- look lab ----------
def pairing_board():
    out = ""
    for name, p in looks.PAIRINGS.items():
        label, ok = mongolian_badge(name)
        spec = "".join(f'<div>{r}<b style="font-family:var(--f-{r});font-weight:var(--w-{r});font-style:var(--s-{r});font-stretch:var(--st-{r})">{html.escape(p[r]["family"])}</b>'
                       f'{p[r]["weight"]}{" italic" if p[r]["style"] == "italic" else ""}</div>' for r in ("display", "body", "accent"))
        out += (f'<div class="pc" data-pair="{name}" style="{looks.pairing_vars(name)}"><div class="top"><span class="nm">{html.escape(p["label"])}</span>'
                f'<span class="bd {"ok" if ok else "no"}">{html.escape(label)}</span></div>'
                f'<div class="aa">Aa</div><div class="kk">the kicker line</div><div class="hl">Build in public</div>'
                f'<div class="bt">Edit a reel from one ramble. No B-roll, no timeline.</div><div class="gl">Өдөр бүр бүтээ · Үнэ 1 234 &amp;</div>'
                f'<div class="sp">{spec}</div><div style="font:500 12px/1.4 Inter;color:var(--muted);margin-top:8px">{html.escape(p["mood"])}</div></div>')
    return f'<div class="board pgrid" id="pairboard">{out}</div>'


def palette_board():
    out = ""
    for name in looks.PALETTES:
        p = looks.palette(name)
        sws = "".join(f'<div style="background:{p[k]};color:{looks.on_color(p[k])}">{p[k]}</div>' for k in ("bg", "card", "ink", "accent", "accent2", "soft"))
        rats = ""
        for lab, a, b in (("ink on bg", p["ink"], p["bg"]), ("on-accent", p["on"], p["accent"]), ("accent on card", p["accent"], p["card"])):
            r = looks.contrast(a, b)
            rats += f'<span class="{"ok" if looks.grade(r) in ("AA", "AAA") else ""}">{lab} {r:.1f}:1 {looks.grade(r)}</span>'
        bars = "".join(f'<b style="height:{h}px;background:{p[c]}"></b>' for h, c in ((46, "accent"), (74, "accent2"), (34, "soft"), (88, "accent")))
        out += (f'<div class="pl" data-pal="{name}" style="background:{p["bg"]};color:{p["ink"]}"><h3>{html.escape(p["label"])}</h3><p>{html.escape(p["mood"])}</p>'
                f'<div class="sws">{sws}</div><div class="rat" style="color:{p["muted"]}">{rats}</div>'
                f'<div class="ui" style="background:{p["card"]};border-radius:14px;padding:12px;border:1.5px solid {p["line"]}">{bars}'
                f'<em style="background:{p["accent"]};color:{p["on"]}">Button</em></div></div>')
    return f'<div class="palgrid">{out}</div>'


def matrix():
    cells = '<div></div>' + "".join(f'<div class="h">{html.escape(p["label"])}</div>' for p in looks.PAIRINGS.values())
    for pn, pp in looks.PALETTES.items():
        pal = looks.palette(pn)
        cells += f'<div class="r">{html.escape(pp["label"])}</div>'
        for fn, f in looks.PAIRINGS.items():
            d = f["display"]
            cells += (f'<button class="lm" data-pal="{pn}" data-pair="{fn}" style="background:{pal["bg"]}"><span style="font-family:{looks._stack(d["family"])};'
                      f'font-weight:{d["weight"]};font-style:{d["style"]};font-stretch:{d["stretch"]}%;color:{pal["accent"]};text-transform:none;'
                      f'font-size:{int(36 * min(d["k"], 1))}px">Aa</span><i style="background:{pal["accent2"]}"></i></button>')
    return f'<div class="matrix">{cells}</div>'


def section(k, inner, tl, js, info):
    chips = "".join(f"<span>{html.escape(n)}<em>{'' if t is None else f'{t:.1f}s'}</em></span>" for n, t in info["needs"]) or '<span class="note" style="border:none;padding:0">none: fixed part of every reel</span>'
    if info["id"] in ("frame", "captions"):
        chips = '<span style="border:none;padding:0;font-family:Inter">none: built from the aligned words and the closing anchor</span>'
    if info.get("themed") and info["id"] not in ("frame", "captions"):
        chips = ('<span class="note" style="border:none;padding:0">starts when the card enters; sync beats to spoken words with params.at: </span>' + chips)
    sfx = ", ".join(info["sfx"]) or "none"
    snippet = json.dumps(info["params"], ensure_ascii=False, indent=1)
    entry = ""
    if "enter" in info:
        entry = ('<h3>Entry in spec.json "components"</h3><pre>' + html.escape(json.dumps(info["enter"], ensure_ascii=False)) + "</pre>")
    note = f' · plays fully in {info["min_dur"]:.1f}s' if info.get("min_dur") else ""
    return (f'<section class="spec" id="sp-{info["id"]}"><div class="frame"><div class="view"><div class="stage {"themed" if info.get("themed") else ""}" id="stage{k}">{inner}</div></div>'
            f'<div class="ctl"><button id="pl{k}">Replay</button><input id="sl{k}" type="range" min="0" max="1000" value="0"><span id="tm{k}">0.0s</span></div></div>'
            f'<div class="info"><h2>{html.escape(info["title"])}</h2><div class="ty">{html.escape(info["type"])}{note}</div><p>{html.escape(info["desc"])}</p>'
            f'<h3>Hangs on</h3><div class="chips">{chips}</div>'
            f'<h3>Sounds</h3><p class="note" style="margin:0">{sfx}</p>'
            f'<details><summary>Params and spec entry (for editing, not for viewing)</summary><pre>{html.escape(snippet)}</pre>{entry}</details></div></section>')


def main():
    fonts.ensure(looks.all_families())
    specs_core = [frame_specimen(), caption_specimen()]
    specs_orig = [component_specimen(c.type) for c in ORIGINAL]
    by_group = {g: [component_specimen(c.type) for c in THEMED if c.group == g] for g in GROUPS}
    ordered = [("core", "The reel itself", "Fixed parts of every reel. They follow the palette; the original four cards below keep the Studio look.", specs_core),
               ("original", "Original cards", "The four cards built for the first reel (Studio violet, Inter). Not themed.", specs_orig)]
    ordered += [(g.lower().replace(" ", "-"), g, GROUP_NOTE[g], by_group[g]) for g in GROUPS]

    body, scripts, k = "", [], 0
    for gid, gname, gnote, specs in ordered:
        body += f'<div class="grp" id="{gid}"><h2>{gname}</h2><p class="sub">{gnote}</p>'
        for inner, tl, js, info in specs:
            body += section(k, inner, tl, js, info)
            scripts.append(f"(function(){{const tl=gsap.timeline({{paused:true}});\nconst $=s=>document.querySelector(s);\n{js}\n" + "\n".join(tl)
                           + f"\ntl.set({{}},{{}},{info['dur']});reg({k},tl);}})();")
            k += 1
        body += "</div>"

    pal_js = json.dumps({n: looks.palette_vars(n) + legacy(n) for n in looks.PALETTES})
    pair_js = json.dumps({n: looks.pairing_vars(n) for n in looks.PAIRINGS})
    pal_chips = "".join(f'<button class="chip" data-pal="{n}"><span class="dots"><i style="background:{looks.palette(n)["bg"]}"></i><i style="background:{looks.palette(n)["accent"]}"></i>'
                        f'<i style="background:{looks.palette(n)["accent2"]}"></i></span>{html.escape(p["label"])}</button>' for n, p in looks.PALETTES.items())
    pair_chips = "".join(f'<button class="chip" data-pair="{n}" style="{looks.pairing_vars(n)}font-family:var(--f-display);font-weight:var(--w-display);font-style:var(--s-display);font-stretch:var(--st-display);text-transform:none;font-size:{int(15 * min(p["display"]["k"], 1))}px">'
                         f'{html.escape(p["label"])}</button>' for n, p in looks.PAIRINGS.items())
    nav = "".join(f'<a href="#{gid}">{gname}</a>' for gid, gname, _, _ in ordered)
    seen_css, comp_css = set(), ""
    for c in REGISTRY.values():
        x = c("x").css()
        if x and x not in seen_css:
            seen_css.add(x)
            comp_css += x + "\n"
    studio = looks.palette_vars("studio") + looks.pairing_vars("studio") + legacy("studio")
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Motion graphic libraries: components and looks</title><script src="assets/gsap.min.js"></script>
<style>{theme.CSS.replace('/*CARDZ*/', '')}
{fonts.css(looks.all_families())}
{kit.CSS}
{comp_css}
.stage,.board{{{studio}}}
{GALLERY_CSS}</style></head><body><div class="wrap">
<header><h1>Motion graphic libraries</h1>
<p>{len(REGISTRY)} components, 9 colour palettes and 9 font pairings. A reel is a <code>spec.json</code>: which cards, which spoken word each hangs on, the text on them, and one <code>look</code>
(a palette and a pairing). Everything below is the real component code playing over a placeholder frame, 1080x1920 scaled down.</p>
<p>Use the mixer to put any palette and any pairing on every card at once. The badge on each pairing is read from the font files: whether it can set Mongolian, including Ө and Ү.</p>
<nav class="jump"><a href="#looks-lab">Looks lab</a>{nav}</nav>
<div class="mixer"><div class="row"><h4>Palette</h4>{pal_chips}</div><div class="row"><h4>Fonts</h4>{pair_chips}</div></div></header>
<div class="lab" id="looks-lab"><h2>Looks lab</h2><p class="sub">Click anything on these boards to put it on every card below. The matrix at the bottom is every palette with every pairing.</p>
<h3 style="font:800 13px Inter;letter-spacing:.1em;text-transform:uppercase;color:#4B5262;margin:0 0 10px">Font pairings</h3>{pairing_board()}
<h3 style="font:800 13px Inter;letter-spacing:.1em;text-transform:uppercase;color:#4B5262;margin:30px 0 10px">Colour palettes</h3>{palette_board()}
<h3 style="font:800 13px Inter;letter-spacing:.1em;text-transform:uppercase;color:#4B5262;margin:30px 0 10px">Look matrix (rows: palette, columns: pairing)</h3>{matrix()}</div>
{body}
</div>
<script>
const PAL={pal_js},PAIR={pair_js};let curP='studio',curF='studio';
function applyLook(){{const css=PAL[curP]+PAIR[curF];
  document.querySelectorAll('.stage,.board').forEach(e=>{{e.style.cssText=css}});
  document.querySelectorAll('#pairboard .pc').forEach(e=>{{e.style.cssText=PAIR[e.dataset.pair]}});
  document.querySelectorAll('[data-pal]').forEach(e=>{{if(e.classList.contains('chip')||e.classList.contains('pl'))e.classList.toggle('on',e.dataset.pal===curP)}});
  document.querySelectorAll('[data-pair]').forEach(e=>{{if(e.classList.contains('chip')||e.classList.contains('pc'))e.classList.toggle('on',e.dataset.pair===curF)}});
  document.querySelectorAll('.lm').forEach(e=>e.classList.toggle('on',e.dataset.pal===curP&&e.dataset.pair===curF))}}
document.addEventListener('click',e=>{{const t=e.target.closest('[data-pal],[data-pair]');if(!t)return;
  if(t.dataset.pal)curP=t.dataset.pal;if(t.dataset.pair)curF=t.dataset.pair;applyLook()}});
applyLook();
const R=[];
function reg(k,tl){{R[k]=tl}}
{chr(10).join(scripts)}
R.forEach((tl,k)=>{{
  const sl=document.getElementById('sl'+k),tm=document.getElementById('tm'+k),pl=document.getElementById('pl'+k);
  let held=false;
  tl.eventCallback('onUpdate',()=>{{if(!held)sl.value=tl.progress()*1000;tm.textContent=tl.time().toFixed(1)+'s'}});
  tl.eventCallback('onComplete',()=>setTimeout(()=>{{if(!held)tl.restart()}},1800));
  sl.addEventListener('input',()=>{{held=true;tl.pause();tl.progress(sl.value/1000);tm.textContent=tl.time().toFixed(1)+'s'}});
  pl.addEventListener('click',()=>{{held=false;tl.restart()}});
  const io=new IntersectionObserver(es=>es.forEach(e=>{{if(e.isIntersecting&&!held){{if(tl.progress()===0||tl.progress()===1)tl.restart();else tl.play()}}else tl.pause()}}),{{threshold:.45}});
  io.observe(document.getElementById('stage'+k).parentElement);
}});
window.__R=R;
</script></body></html>"""
    SITE.mkdir(parents=True, exist_ok=True)
    (SITE / "assets").mkdir(exist_ok=True)
    shutil.copy(LIB / "assets/gsap.min.js", SITE / "assets/gsap.min.js")
    shutil.rmtree(SITE / "assets/fonts", ignore_errors=True)  # only the fonts a pairing uses, never leftovers
    (SITE / "assets/fonts").mkdir(parents=True, exist_ok=True)
    for f in (LIB / "assets/fonts").glob("inter-*.woff2"):
        shutil.copy(f, SITE / "assets/fonts" / f.name)
    fonts.install(looks.all_families(), SITE / "assets/fonts")
    (SITE / "index.html").write_text(page, encoding="utf-8")
    print(f"gallery: {k} specimens -> {SITE / 'index.html'} ({len(page) // 1024} KB)")


if __name__ == "__main__":
    main()
