"""spec.json + aligned words + face track -> index.html, assets/mix.wav, assets/sfx-cues.json, assets/plan.json.

Layout: hook title, then a stack of cards in the top half (each enters on a spoken word), the speaker in a violet selection
frame below (face-follow crop), captions between, and at the end the frame goes full-bleed with a closing lockup.
See ../README.md for the spec format.
"""
import json
import re
import types
from pathlib import Path

import numpy as np

from . import audio, fonts, kit, looks, theme
from .anchors import find_all
from .captions import cap_html, display_rules, make_chunks, tokens_of
from .components import REGISTRY
from .face import FACE_OFF, K, FaceCrop
from .util import FPS, fr, r3

HOOK_PHASE_Y = 60      # the first card waits at this offset while the hook title is up
CARD_X = 0.6           # an incoming card overlaps the old one for this long


def load_spec(proj):
    spec = json.loads((proj / "spec.json").read_text(encoding="utf8"))
    spec.setdefault("title", proj.name)
    spec.setdefault("lang", "mn")
    spec.setdefault("hook", {"line1": "", "pill": "", "end": 3.1})
    spec["hook"].setdefault("end", 3.1)
    spec.setdefault("captions", {})
    spec["captions"].setdefault("display", [])
    spec["captions"].setdefault("pill", [])
    spec["captions"].setdefault("strong_break", 0.22)
    return spec


def check_needs(spec, T):
    missing = []
    for c in spec["components"]:
        for n in REGISTRY[c["type"]](c["id"], c.get("params")).required():
            if n not in T:
                missing.append(f'{c["id"]} ({c["type"]}) needs anchor "{n}"')
    for n in (spec["closing"]["after"],):
        if n not in T:
            missing.append(f'closing needs anchor "{n}"')
    if missing:
        raise SystemExit("spec is missing anchors:\n  " + "\n  ".join(missing))


def build(proj, skip_audio=False):
    proj = Path(proj)
    if json.loads((proj / "spec.json").read_text(encoding="utf8")).get("mode") == "walk":
        from . import walk          # full-bleed speaker + house caption preset (see walk.py)
        return walk.build(proj, skip_audio)
    spec = load_spec(proj)
    edl = json.loads((proj / "assets/edit-decisions.json").read_text())
    WORDS = json.loads((proj / "assets/transcript.json").read_text())["words"]
    crop = FaceCrop(json.loads((proj / "assets/face-track.json").read_text()))
    DUR = round(round(edl["duration"] * FPS) / FPS, 6)

    _, T = find_all(WORDS, spec["anchors"])
    check_needs(spec, T)
    END_WORD = WORDS[-1]["end"]

    # captions
    tokens = tokens_of(WORDS, display_rules(spec["captions"]["display"]))
    chunks = make_chunks(tokens, DUR, spec["captions"]["strong_break"])
    cl = spec["closing"]
    END_START = fr(T[cl["after"]] + cl.get("delay", 0.7))
    T11 = END_START
    if END_WORD - T11 < cl.get("min_tail", 2.2):
        T11 = fr(END_WORD - cl.get("min_tail", 2.2))
    HOOK_END = spec["hook"]["end"]
    pill = set(spec["captions"]["pill"])

    # components: ordered cards; each enters on an anchor and overlaps the next by CARD_X
    comps, starts = [], []
    for c in spec["components"]:
        comps.append(REGISTRY[c["type"]](c["id"], c.get("params")))
        e = c["enter"]
        starts.append(0 if e == 0 else fr(T[e["anchor"]] + e.get("offset", 0)))
    ends = starts[1:] + [T11]
    for comp, a, b in zip(comps, starts, ends):
        need = getattr(comp, "min_dur", 0)
        if need and b - a < need * comp.pace - 0.05:
            print(f"warning: {comp.id} ({comp.type}) plays fully in {need * comp.pace:.1f}s but its slot is {b - a:.1f}s: later beats get cut. "
                  f"Give it more room (earlier enter / later next card) or set params.pace below 1.")
    ctx = types.SimpleNamespace(T=T, r3=r3, fr=fr, proj=proj, crop=crop, T11=T11, DUR=DUR, hook_end=HOOK_END)

    # audio
    sfx = []
    for comp, s, e in zip(comps, starts, ends):
        ctx.start, ctx.end = s, e
        sfx += comp.sfx(ctx)
    if not skip_audio:
        audio.build_mix(proj, sorted(sfx, key=lambda x: x[1]), DUR)

    # html clips
    clips, caps, tl = [], [], []
    clips.append(f'<div id="hook" class="clip" data-start="0" data-duration="{HOOK_END + 0.5}" data-track-index="2">'
                 f'<div class="l1">{spec["hook"]["line1"]}</div><div class="l2">{spec["hook"]["pill"]}</div></div>')
    for i, (comp, s, e) in enumerate(zip(comps, starts, ends)):
        ctx.start, ctx.end = s, e
        comp.prepare(ctx)
        extra = f'data-start="{s}" data-duration="{r3(e + (CARD_X if i < len(comps) - 1 else 0.5) - s)}" data-track-index="{3 + i if i < 4 else 20 + i}"'
        clips.append(comp.html(extra))
    clips.append(f'<div id="cta" class="clip" data-start="{r3(T11 + 0.4)}" data-duration="{r3(DUR - T11 - 0.4)}" data-track-index="8">'
                 f'<div class="a">{cl["line"]}</div><div class="b">{cl["pill"]}</div></div>')
    clips.append(f'<div id="grad" class="clip" data-start="{r3(T11)}" data-duration="{r3(DUR - T11)}" data-track-index="9"></div>')

    for k, c in enumerate(chunks):
        size, inner = cap_html(c, pill, END_START)
        end = c["start"] >= END_START - 0.05
        caps.append(f'<div id="c{k:03d}" class="clip cap{" end" if end else ""}" data-start="{c["show"]}" data-duration="{int((c["show_end"] - c["show"]) * 1000) / 1000}" '
                    f'data-track-index="7"><span style="font-size:{size}px">{inner}</span></div>')
        tl.append(f"tl.from('#c{k:03d} span',{{opacity:0,y:18,scale:.94,duration:.14,ease:'power3.out'}},{c['show']});")

    # timeline: face-follow, opener, hook, cards, closing
    Y0 = crop.y_at(0.0)
    tl.append(f"tl.set('#spk-push',{{x:90,y:{1150 - Y0 * K:.1f},scale:{K:.5f}}},0);")
    t = 0.0
    while t < T11 - 0.01:
        t2 = min(t + 1.0, T11)
        tl.append(f"tl.to('#spk-push',{{y:{1150 - crop.y_at(t2) * K:.1f},duration:{r3(t2 - t)},ease:'none'}},{r3(t)});")
        t = t2
    tl.append("tl.fromTo('#spk-frame,#sel',{scale:1.12},{scale:1,duration:.75,ease:'power3.inOut'},.5);")
    tl.append("tl.fromTo('#cur',{x:1180,y:1960},{x:1091,y:1817,duration:.5,ease:'power2.out'},0);")
    tl.append("tl.to('#cur',{x:983,y:1745,duration:.75,ease:'power3.inOut'},.5);")
    tl.append("tl.to('#cur',{x:1030,y:1800,opacity:0,duration:.35,ease:'power2.in'},1.4);")
    tl.append("tl.from('#spk-frame,#sel',{opacity:0,duration:.25,ease:'none'},0);")
    tl.append("tl.from('#hook .l1',{y:50,opacity:0,duration:.5,ease:'power3.out'},.15);")
    tl.append("tl.from('#hook .l2',{y:40,opacity:0,scale:.92,duration:.45,ease:'back.out(1.6)'},.38);")
    tl.append(f"tl.to('#hook',{{y:-70,opacity:0,duration:.4,ease:'power2.in'}},{HOOK_END});")
    scenes = []
    for i, (comp, s, e) in enumerate(zip(comps, starts, ends)):
        ctx.start, ctx.end = s, e
        if i == 0:
            tl.append(f"tl.fromTo('#{comp.id}',{{y:190,opacity:0}},{{y:{HOOK_PHASE_Y},opacity:1,duration:.55,ease:'power3.out'}},.4);")
            tl.append(f"tl.to('#{comp.id}',{{y:0,duration:.5,ease:'power3.inOut'}},{HOOK_END});")
        else:
            tl.append(f"tl.from('#{comp.id}',{{y:90,opacity:0,duration:.45,ease:'power3.out'}},{s});")
        tl += comp.timeline(ctx)
        scenes += comp.scenes(ctx)
    scenes.append(("close", T11, DUR))
    tl.append(f"tl.to('#spk-frame',{{clipPath:'inset(0px 0px 0px 0px)',duration:.6,ease:'power3.inOut'}},{T11});")
    tl.append(f"tl.to('#spk-push',{{x:0,y:0,scale:1,duration:.6,ease:'power3.inOut'}},{T11});")
    tl.append(f"tl.to('#grad',{{opacity:1,duration:.5,ease:'none'}},{T11});")
    tl.append(f"tl.from('#cta .a',{{y:40,opacity:0,duration:.35,ease:'power3.out'}},{r3(T11 + 0.4)});")
    tl.append(f"tl.from('#cta .b',{{y:40,opacity:0,scale:.8,duration:.4,ease:'back.out(2)'}},{r3(T11 + 0.55)});")
    tl.append(f"tl.to('#cta .b',{{scale:1.06,duration:.25,ease:'sine.inOut',yoyo:true,repeat:1}},{r3(T11 + 1.2)});")

    # hard-kill every fade-out so a scrubbed or restarted timeline never leaves a ghost
    extra = []
    for line in tl:
        m = re.match(r"tl\.to\('([^']+)',\{(.*)\},([\d.]+)\);$", line)
        if m and re.search(r"opacity:0(?![\d.])", m.group(2)) and "yoyo" not in m.group(2):
            d = re.search(r"duration:([\d.]+)", m.group(2))
            if d:
                extra.append(f"tl.set('{m.group(1)}',{{opacity:0}},{r3(float(m.group(3)) + float(d.group(1)))});")
    tl += extra

    # assemble
    css = theme.CSS.replace("/*CARDZ*/", "".join(f"#{c.id}{{z-index:{3 + i}}}" for i, c in enumerate(comps)))
    themed = any(getattr(c, "themed", False) for c in comps)
    look = spec.get("look")
    if themed or look:
        used = {(look or {}).get("pairing", "studio")}
        for c in comps:
            used |= set(c.pairings())
        css += "\n" + looks.root_css(look) + "\n" + looks.font_css(look, used)
        fonts.install(looks.font_families(look, used), proj / "assets/fonts")
        if themed:
            css += "\n" + kit.CSS
    seen_css = set()
    for c in comps:
        x = c.css()
        if x and x not in seen_css:
            seen_css.add(x)
            css += "\n" + x
    js = "\nconst $=s=>document.querySelector(s);\n" + (kit.JS if themed else "")
    seen = set()
    for c in comps:
        j = c.js()
        if j and j not in seen:
            seen.add(j)
            js += j
    body = (f'<div id="reel" data-composition-id="reel" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">\n'
            f'<div id="paper"></div>{theme.ARCS}\n'
            f'<div id="spk-frame"><div id="spk-push"><video id="spk" src="assets/aroll.mp4" muted playsinline data-start="0" '
            f'data-duration="{DUR}" data-track-index="0"></video></div></div>\n'
            f'<div id="sel" class="clip" data-start="0" data-duration="{r3(T11)}" data-track-index="12">{theme.handles()}</div>{theme.CURSOR}\n'
            + "\n".join(clips) + "\n" + "\n".join(caps) + "\n"
            f'<audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{DUR}" data-track-index="1" data-volume="1"></audio>\n</div>')
    script = ("<script>window.__timelines=window.__timelines||{};const tl=gsap.timeline({paused:true});"
              + js + "\n" + "\n".join(tl) + "\nwindow.__timelines['reel']=tl;</script>")
    doc = (f'<!doctype html>\n<html lang="{spec["lang"]}"><head><meta charset="utf-8"><title>{spec["title"]}</title>\n'
           f'<script src="assets/gsap.min.js"></script>\n<style>{css}</style></head>\n<body>\n{body}\n{script}\n</body></html>\n')
    (proj / "index.html").write_text(doc, encoding="utf-8")

    plan = {"fps": FPS, "duration": DUR,
            "scenes": [{"id": f"s{n:02d}-{name}", "start": r3(a), "end": r3(b), "layout": "face"}
                       for n, (name, a, b) in enumerate(scenes, 1)],
            "anchors": {k: r3(v) for k, v in T.items()}, "captionChunks": len(chunks), "faceCrop": {"scale": K, "faceOffset": FACE_OFF},
            "pan": [[r3(x), round(crop.y_at(x), 1)] for x in list(np.arange(0, T11 - 0.01, 1.0)) + [T11]],
            "framedFrom": 1.6, "framedUntil": r3(T11 - 0.2)}
    (proj / "assets/plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False))
    print(f"index.html written: {len(chunks)} caption chunks, {len(tl)} timeline lines, duration {DUR}s")
    return plan
