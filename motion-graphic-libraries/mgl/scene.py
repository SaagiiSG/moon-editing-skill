"""Walk-mode "scene" graphics: line drawings that draw on, move, turn and shake with the words.

spec gfx item:
  {"kind": "scene", "in": anchor, "in_off": s, "out": [anchor, s], "top": 30, "h": 560, "scrim": 0.55, "shake_at": anchor-or-[anchor, off],
   "items": [{"draw": "car", "x": 300, "y": 230, "s": 1.2, "at": anchor, "delay": s, ...draw params,
              "anim": [{"at": anchor, "off": s, "dx": 200, "dy": 0, "rot": 0, "part": "wheels", "dur": 1.0, "ease": "power2.inOut",
                        "repeat": 0, "yoyo": false, "opacity": null}]}]}
Coordinates are pixels of the 1080-wide frame (viewBox 0 0 1080 h). Each draw returns elements in its own units (scaled by `s`);
moving parts ("wheels", "needle", "wheel", "pin") get their own group so they can turn about their own pivot.
White = #fff, blue = the accent. Nothing here is a picture: every shape is drawn by code.
"""
import math

SW = 7


def _n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


# element tuples: ("p", d, cls, t, dur, width, dash)  path drawn on (stroke-dashoffset 1 -> 0)
#                 ("f", markup-with-{id}, t, dur)       anything shown with a fade / pop (fills, text)
def P(d, cls="w", t=0.0, dur=0.5, w=SW, dash=None):
    return ("p", d, cls, t, dur, w, dash)


def F(markup, t=0.0, dur=0.25):
    return ("f", markup, t, dur)


def circ(x, y, r):
    return f"M{_n(x - r)},{_n(y)} a{_n(r)},{_n(r)} 0 1 0 {_n(2 * r)},0 a{_n(r)},{_n(r)} 0 1 0 {_n(-2 * r)},0"


def dot(x, y, r, color="#fff", stroke=None):
    s = f' stroke="{stroke}" stroke-width="4"' if stroke else ""
    return f'<circle id="{{id}}" cx="{_n(x)}" cy="{_n(y)}" r="{_n(r)}" fill="{color}"{s} style="opacity:0"/>'


def text(x, y, s, size=40, fam="'Onest',sans-serif", weight=700, color="#fff", style="normal"):
    return (f'<text id="{{id}}" x="{_n(x)}" y="{_n(y)}" fill="{color}" font-family="{fam}" font-size="{size}" font-weight="{weight}" '
            f'font-style="{style}" text-anchor="middle" style="opacity:0">{s}</text>')


ACC = "var(--accent,#6FA8FF)"


# ---- drawings (each returns {"base": [elements], parts: {name: (pivot_x, pivot_y, [elements])}}) ----
def d_check(it):
    k = it.get("k", 1.0)
    return {"base": [P(f"M{_n(-40 * k)},0 L{_n(-10 * k)},{_n(30 * k)} L{_n(50 * k)},{_n(-40 * k)}", it.get("cls", "b"), 0, 0.45, it.get("w", 16))]}


def d_cross(it):
    k = it.get("k", 1.0)
    return {"base": [P(f"M{_n(-110 * k)},{_n(-110 * k)} L{_n(110 * k)},{_n(110 * k)}", "w", 0, 0.25, 16),
                     P(f"M{_n(110 * k)},{_n(-110 * k)} L{_n(-110 * k)},{_n(110 * k)}", "w", 0.18, 0.25, 16)]}


def d_data(it):
    """15 data dots appear one by one (stagger); the item is usually moved into a box with an anim."""
    els = [F(dot((k % 5) * 60, (k // 5) * 70 + (k % 2) * 18, 9), 0.06 * k, 0.15) for k in range(15)]
    return {"base": els}


def d_cube(it):
    return {"base": [P("M0,40 L100,0 L200,40 L200,160 L100,200 L0,160 Z", "b", 0, 0.7),
                     P("M0,40 L100,80 L200,40 M100,80 L100,200", "b", 0.45, 0.4, 5)]}


def d_compass(it):
    r = it.get("r", 120)
    base = [P(circ(0, 0, r), "w", 0, 0.6)]
    for k in range(4):
        a = k * math.pi / 2
        base.append(P(f"M{_n(math.sin(a) * (r - 18))},{_n(-math.cos(a) * (r - 18))} L{_n(math.sin(a) * (r - 4))},{_n(-math.cos(a) * (r - 4))}", "w", 0.4 + 0.05 * k, 0.2, 5))
    base.append(F(text(0, -r - 18, "N", 34, "'Source Code Pro',monospace", 500), 0.5))
    col = ACC if it.get("locked") else "none"
    stroke = ACC if it.get("locked") else "#fff"
    needle = [F(f'<path id="{{id}}" d="M0,{_n(-(r - 22))} L14,0 L0,{_n(r - 34)} L-14,0 Z" fill="{col}" stroke="{stroke}" stroke-width="5" '
                f'stroke-linejoin="round" style="opacity:0"/>', 0.55)]
    return {"base": base, "needle": (0, 0, needle)}


def d_car(it):
    """sports car side view, nose to the RIGHT (long hood right, short tail left); origin = rear bottom; 306 x 88 units."""
    base = [P("M0,62 L6,46 Q20,33 60,28 L104,8 Q138,1 156,8 L214,30 Q266,34 300,44 L306,62", "w", 0, 0.8),
            P("M80,28 L110,11 Q132,8 152,13 L194,30 Z", "w", 0.45, 0.4, 5),
            P("M0,62 L38,62 M98,62 L212,62 M270,62 L306,62", "w", 0.6, 0.3)]
    parts = {}
    for name, cx in (("w1", 68), ("w2", 241)):
        parts[name] = (cx, 62, [F(f'<circle id="{{id}}" cx="{cx}" cy="62" r="26" fill="#111" stroke="#fff" stroke-width="{SW}" style="opacity:0"/>', 0.5, 0.2),
                                F(f'<path id="{{id}}" d="M{cx - 18},62 L{cx + 18},62 M{cx},44 L{cx},80" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round" style="opacity:0"/>', 0.55, 0.2)])
    if it.get("lights") is not None:    # headlight beams at the nose; "lights" = seconds after the car starts drawing
        lt = it["lights"]
        base += [P("M306,48 L410,28", "b", lt, 0.25, 5), P("M306,52 L420,52", "b", lt + 0.05, 0.25, 5), P("M306,56 L410,76", "b", lt + 0.1, 0.25, 5)]
    if it.get("speed") is not None:    # speed lines behind the tail
        st = it["speed"]
        base += [P(f"M-30,{y} L{-30 - L},{y}", "w", st + 0.06 * k, 0.2, 5) for k, (y, L) in enumerate(((22, 60), (40, 90), (58, 50)))]
    return {"base": base, **parts}


def d_fork(it):
    """road from the car to a three-way split, then a blue '?'."""
    return {"base": [P("M0,0 L190,0", "w", 0, 0.4), P("M190,0 Q330,0 430,-160", "w", 0.35, 0.45, 5),
                     P("M190,0 L500,0", "w", 0.42, 0.45, 5), P("M190,0 Q330,0 430,120", "w", 0.49, 0.45, 5),
                     F(text(580, 50, "?", 190, "'Cormorant Garamond',serif", 700, ACC, "italic"), 0.85, 0.3)]}


def d_zigzag(it):
    return {"base": [P("M0,120 Q120,-10 240,110 T480,100 T720,70", "w", 0, 1.0, 5, "18 16")]}


def d_barrier(it):
    return {"base": [P("M0,0 L0,280 M100,-20 L100,260", "w", 0, 0.4, 6)] + [P(f"M0,{30 + 40 * k} L100,{10 + 40 * k}", "w", 0.2 + 0.04 * k, 0.15, 5) for k in range(6)]}


def d_burst(it):
    return {"base": [P(f"M{_n(math.cos(a) * 40)},{_n(math.sin(a) * 40)} L{_n(math.cos(a) * 100)},{_n(math.sin(a) * 100)}", "b", 0.02 * k, 0.15, 8)
                     for k, a in enumerate(i * math.pi / 4 for i in range(8))]}


def d_road3(it):
    """a road with three milestone flags; flag k fills blue at it["fill"][k] (seconds after the item starts)."""
    xs = it.get("xs", [260, 540, 820])
    base = [P("M110,330 L970,330", "w", 0, 0.6, 5), P("M110,400 L970,400", "w", 0.1, 0.6, 5), P("M140,365 L940,365", "w", 0.2, 0.6, 4, "26 22")]
    for k, x0 in enumerate(xs):
        base += [P(f"M{x0},330 L{x0},210", "w", 0.4 + 0.1 * k, 0.25, 5), P(f"M{x0},210 L{x0 + 70},232 L{x0},254 Z", "w", 0.5 + 0.1 * k, 0.25, 5),
                 F(text(x0 + 30, 194, str(k + 1), 46, "'Cormorant Garamond',serif", 700, "#fff", "italic"), 0.6 + 0.1 * k)]
        if it.get("fill") and k < len(it["fill"]):
            base.append(F(f'<path id="{{id}}" d="M{x0},210 L{x0 + 70},232 L{x0},254 Z" fill="{ACC}" stroke="{ACC}" stroke-width="5" stroke-linejoin="round" style="opacity:0"/>', it["fill"][k], 0.3))
    return {"base": base}


def d_venn(it):
    """two circles (left: label a, right: label b); the overlap fills blue at it["fill_t"]."""
    r = it.get("r", 150)
    return {"base": [P(circ(0, 0, r), "w", 0, 0.6), F(text(-70, 12, it.get("a", "мэдлэг"), 40), 0.4)],
            "right": (0, 0, [P(circ(it.get("gap", 220), 0, r), "b", 0.2, 0.6), F(text(it.get("gap", 220) + 80, 12, it.get("b", "AI data"), 40), 0.6)]),
            "_overlap": it.get("fill_t")}


def d_arrow_up(it):
    return {"base": [P("M0,120 L0,-60", "b", 0, 0.35, 9), P("M-40,-20 L0,-60 L40,-20", "b", 0.25, 0.25, 9)]}


def d_flow(it):
    """internet (globe) -> head -> done (check), then a blue dashed AI arc skipping over."""
    th, td = it.get("t_head", 0.8), it.get("t_done", 1.4)
    base = [P(circ(0, 0, 70), "w", 0, 0.5), P("M-70,0 L70,0 M0,-70 Q-40,0 0,70 M0,-70 Q40,0 0,70", "w", 0.3, 0.4, 4),
            P("M95,0 L200,0", "w", th - 0.25, 0.3, 5),
            P(circ(320, -30, 56), "w", th, 0.45), P("M250,80 Q320,30 390,80", "w", th + 0.2, 0.3, 6),
            P("M440,0 L545,0", "w", td - 0.25, 0.3, 5), P("M610,0 L640,30 L700,-40", "w", td, 0.35, 10)]
    if it.get("ai") is not None:
        base += [P("M0,-90 Q330,-260 650,-70", "b", it["ai"], 0.7, 6, "20 14"),
                 F(text(330, -190, "AI", 60, "'Cormorant Garamond',serif", 700, ACC, "italic"), it["ai"] + 0.4)]
    return {"base": base}


def d_wheel(it):
    """steering wheel (turns as part 'wheel' about its centre)."""
    return {"base": [], "wheel": (0, 0, [P(circ(0, 0, 150), "w", 0, 0.6), P(circ(0, 0, 118), "w", 0.2, 0.5, 4), P(circ(0, 0, 34), "b", 0.4, 0.3),
                                         P("M-148,0 L-34,0 M34,0 L148,0 M0,34 L0,148", "w", 0.5, 0.4)])}


def d_map(it):
    """a map card with a grid, a dashed route (draws at it["route"]) and a pin that drops at it["pin"]; checks along the route at it["checks"]."""
    base = [F('<rect id="{id}" x="0" y="0" width="800" height="360" rx="28" fill="rgba(0,0,0,.28)" stroke="#fff" stroke-width="5" style="opacity:0"/>', 0, 0.3)]
    base += [P(f"M{100 * k},0 L{100 * k},360", "w", 0.1 + 0.03 * k, 0.3, 2) for k in range(1, 8)]
    base += [P(f"M0,{90 * k} L800,{90 * k}", "w", 0.15 + 0.03 * k, 0.3, 2) for k in range(1, 4)]
    rt = it.get("route", 0.6)
    base.append(P("M180,285 Q280,285 330,200 T500,130 T680,150", "b", rt, 1.1, 6, "18 14"))
    parts = {"pin": (680, 150, [F(f'<path id="{{id}}" d="M680,150 C650,115 650,80 680,65 C710,80 710,115 680,150 Z" fill="{ACC}" stroke="#fff" stroke-width="4" style="opacity:0"/>', it.get("pin", rt + 1.0), 0.2),
                                F('<circle id="{id}" cx="680" cy="92" r="10" fill="#fff" style="opacity:0"/>', it.get("pin", rt + 1.0) + 0.05, 0.2)])}
    for k, (cx, cy) in enumerate(((300, 230), (460, 150), (580, 125))):
        if it.get("checks") is not None:
            base.append(P(f"M{cx - 24},{cy} L{cx - 6},{cy + 18} L{cx + 30},{cy - 24}", "w", it["checks"] + 0.35 * k, 0.25, 8))
    return {"base": base, **parts}


def d_dots14(it):
    return {"base": [F(dot(90 * (k % 7), 100 * (k // 7), 26, ACC), 0.12 * k, 0.15) for k in range(14)]
            + [F(text(270, 190, it.get("label", "14 хоног"), 44, "'Onest',sans-serif", 700), 1.0)]}


def d_calendar(it):
    """Line-drawn calendar page: month on top, the day big in the blue serif, a pulsing LIVE dot beside it."""
    page = "M24,40 H276 Q300,40 300,64 V296 Q300,320 276,320 H24 Q0,320 0,296 V64 Q0,40 24,40 Z"
    return {"base": [P(page, "w", 0, 0.55),
                     P("M80,18 V56", "w", 0.35, 0.2), P("M220,18 V56", "w", 0.4, 0.2), P("M0,118 H300", "w", 0.45, 0.25, 5),
                     F(text(150, 103, it.get("month", "12 сар"), 38, "'Onest',sans-serif", 700), 0.55, 0.25),
                     F(text(150, 292, it.get("day", "20"), 200, "'Cormorant Garamond',serif", 700, ACC, "italic"), 0.7, 0.3),
                     F(text(it.get("live_x", 470), 199, it.get("live", "LIVE"), 58, "'Onest',sans-serif", 700), 1.0, 0.25)],
            "live": (372, 180, [F(dot(372, 180, 17, ACC), 0.95, 0.2)])}


def d_chip(it):
    return {"base": [F('<rect id="{id}" x="0" y="0" width="480" height="120" rx="60" fill="rgba(0,0,0,.38)" stroke="#fff" stroke-width="5" style="opacity:0"/>', 0, 0.3),
                     F(dot(70, 60, 16, ACC), 0.2), F(text(270, 78, it.get("text", "12.20 · LIVE"), 52, "'Source Code Pro',monospace", 600), 0.25)]}


DRAWS = {"check": d_check, "cross": d_cross, "data": d_data, "cube": d_cube, "compass": d_compass, "car": d_car, "fork": d_fork, "zigzag": d_zigzag,
         "barrier": d_barrier, "burst": d_burst, "road3": d_road3, "venn": d_venn, "arrow_up": d_arrow_up, "flow": d_flow, "wheel": d_wheel,
         "map": d_map, "dots14": d_dots14, "chip": d_chip, "calendar": d_calendar}


def r3(x):
    return round(x + 1e-9, 3)


def build(g, gid, t_in, t_out, tref):
    """-> (svg markup, timeline lines). tref(anchor-or-seconds) -> absolute seconds."""
    h = g.get("h", 560)
    out, tl = [], []
    eid = [0]

    def emit(el, t0):
        eid[0] += 1
        i = f"{gid}e{eid[0]}"
        if el[0] == "p":
            _, d, cls, t, dur, w, dash = el
            if dash:    # a dashed line is revealed with a mask-free trick: draw a solid copy hidden, show the dashed one by opacity
                out.append(f'<path id="{i}" d="{d}" fill="none" class="{cls}" stroke-width="{w}" stroke-dasharray="{dash}" stroke-linecap="round" style="opacity:0"/>')
                tl.append(f"tl.fromTo('#{i}',{{opacity:0}},{{opacity:1,duration:{dur},ease:'none'}},{r3(t0 + t)});")
            else:
                out.append(f'<path id="{i}" class="d {cls}" pathLength="1" d="{d}" fill="none" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
                tl.append(f"tl.fromTo('#{i}',{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:{dur},ease:'power1.inOut'}},{r3(t0 + t)});")
        else:
            _, mk, t, dur = el
            out.append(mk.replace("{id}", i))
            tl.append(f"tl.fromTo('#{i}',{{opacity:0}},{{opacity:1,duration:{dur},ease:'none'}},{r3(t0 + t)});")

    for k, it in enumerate(g["items"]):
        if it["draw"] not in DRAWS:
            raise SystemExit(f"scene draw {it['draw']!r} unknown ({', '.join(DRAWS)})")
        t0 = (tref(it["at"]) if "at" in it else t_in + 0.15) + it.get("delay", 0.0)
        s = it.get("s", 1.0)
        it = dict(it)
        for key, a in it.get("rel", {}).items():    # draw parameters given as anchors -> seconds after this item starts
            it[key] = round(tref(a) - t0, 3)
        for key, lst in it.get("rel_list", {}).items():    # a list of anchors -> a list of seconds
            it[key] = [round(tref(a) - t0, 3) for a in lst]
        spec = DRAWS[it["draw"]](it)
        iid = f"{gid}i{k}"
        out.append(f'<g transform="translate({_n(it.get("x", 0))},{_n(it.get("y", 0))}) scale({s})"><g id="{iid}">')
        for el in spec["base"]:
            emit(el, t0)
        pivots = {}
        for name, val in spec.items():
            if name in ("base",) or name.startswith("_"):
                continue
            px, py, els = val
            out.append(f'<g id="{iid}_{name}">')
            for el in els:
                emit(el, t0)
            out.append("</g>")
            pivots[name] = (px, py)
        if spec.get("_overlap") is not None:    # venn overlap: the left circle clipped by the right one, filled blue
            r = it.get("r", 150)
            out.append(f'<clipPath id="{iid}cl"><circle cx="0" cy="0" r="{r}"/></clipPath><circle id="{iid}ov" cx="{it.get("gap", 220)}" cy="0" r="{r}" fill="{ACC}" '
                       f'clip-path="url(#{iid}cl)" style="opacity:0"/>')
            tl.append(f"tl.to('#{iid}ov',{{opacity:.6,duration:.4,ease:'none'}},{r3(t0 + spec['_overlap'])});")
        out.append("</g></g>")
        for a in it.get("anim", []):
            ta = (tref(a["at"]) if "at" in a else t0) + a.get("off", 0.0)
            part = a.get("part")
            targets = [(f"#{iid}_{p}", pivots[p]) for p in (("w1", "w2") if part == "wheels" else (part,))] if part else [(f"#{iid}", None)]
            for sel, pv in targets:
                props = []
                if "dx" in a:
                    props.append(f"x:{_n(a['dx'] / s)}")
                if "dy" in a:
                    props.append(f"y:{_n(a['dy'] / s)}")
                if "rot" in a:
                    props.append(f"rotation:{a['rot']}")
                if "opacity" in a:
                    props.append(f"opacity:{a['opacity']}")
                if pv is None and a.get("origin"):
                    pv = a["origin"]
                if pv:
                    props.append(f"svgOrigin:'{_n(pv[0])} {_n(pv[1])}'")
                if a.get("repeat"):
                    props.append(f"repeat:{a['repeat']}")
                if a.get("yoyo"):
                    props.append("yoyo:true")
                props.append(f"duration:{a.get('dur', 0.8)},ease:'{a.get('ease', 'power2.inOut')}'")
                tl.append(f"tl.to('{sel}',{{{','.join(props)}}},{r3(ta)});")
    svg = (f'<svg class="g gsc" viewBox="0 0 1080 {h}" xmlns="http://www.w3.org/2000/svg" fill="none" stroke-linecap="round" stroke-linejoin="round">'
           + "".join(out) + "</svg>")
    return svg, tl
