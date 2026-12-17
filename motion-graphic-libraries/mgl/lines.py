"""Minimal line graphics as SVG (walk mode "gfx" items and storyboards).

Every path carries pathLength=1, so animating stroke-dashoffset 1 -> 0 draws it. One white stroke weight, one blue accent (the cross-links, the dot).
A graphic is (viewBox, [(d, delay_seconds, "w"|"b"), ...]); `svg()` turns it into markup, with ids so a GSAP timeline can draw each path at its delay.
"""

W = 5  # stroke width in viewBox units


def _p(d, t, cls="w"):
    return (d, round(t, 2), cls)


def folder(x, y, t):
    d = f"M{x},{y+12} Q{x},{y+4} {x+8},{y+4} H{x+34} L{x+44},{y+16} H{x+88} Q{x+96},{y+16} {x+96},{y+24} V{y+64} Q{x+96},{y+72} {x+88},{y+72} H{x+8} Q{x},{y+72} {x},{y+64} Z"
    return [_p(d, t)]


def file(x, y, t):
    return [_p(f"M{x},{y} H{x+38} L{x+60},{y+22} V{y+76} H{x} Z", t), _p(f"M{x+38},{y} V{y+22} H{x+60}", t + .15)]


def tree(blue_at=None, scale=1.0):
    """Folder tree that draws itself in white (all delays times `scale`), then blue links join files across the folders (the "linked together"
    moment) from `blue_at` seconds on (default: right after the white part, 3.6 x scale)."""
    S = lambda t: t * scale  # noqa: E731
    blue_at = S(3.6) if blue_at is None else blue_at
    out = folder(252, 20, 0.0) + [_p("M300,96 V170", S(0.5)), _p("M110,170 H490", S(0.75))]
    for i, cx in enumerate([110, 300, 490]):
        t0 = S(1.0 + i * 0.12)
        out += [_p(f"M{cx},170 V250", t0)] + folder(cx - 48, 250, t0 + S(0.2))
        a, b = cx - 40, cx + 40
        t1 = S(1.9 + i * 0.12)
        out += [_p(f"M{cx},326 V396", t1), _p(f"M{a},396 H{b}", t1 + S(.2)), _p(f"M{a},396 V470", t1 + S(.4)), _p(f"M{b},396 V470", t1 + S(.4))]
        out += file(a - 30, 470, t1 + S(.6)) + file(b - 30, 470, t1 + S(.7))
    out += [_p("M150,554 C150,618 260,618 260,554", blue_at, "b"), _p("M340,554 C340,618 450,618 450,554", blue_at + .3, "b"),
            _p("M70,554 C70,690 530,690 530,554", blue_at + .6, "b")]
    return "0 0 600 720", out


def zero_to_one():
    """A thin 0 to 1 line with tick marks; the dot (class .dot, cx 30 -> 570) and the labels are added by `svg(..., numline=True)`."""
    out = [_p("M30,60 H570", 0.0)]
    for k in range(11):
        big = k in (0, 10)
        out.append(_p(f"M{30 + 54 * k},{36 if big else 48} V{84 if big else 72}", 0.1 + k * 0.05))
    return "0 0 600 140", out


def window_bar(mark, frac=0.4):
    """A context-window bar: a thin track 0 -> 1M drawn first; at `mark` seconds (after the graphic starts) the first `frac` of it turns blue
    (the part where the answers still hold), a blue tick closes it, and the rest of the track fades (walk.py fades path 0). Labels come from `svg(..., bar=...)`."""
    x = round(30 + frac * 540)
    out = [_p("M30,60 H570", 0.0), _p("M30,36 V84", 0.1), _p("M570,36 V84", 0.2),
           _p(f"M30,60 H{x}", max(mark, 0.4), "b"), _p(f"M{x},34 V86", max(mark, 0.4) + 0.35, "b")]
    return "0 0 600 140", out


# ---- small line icons for walk-mode "icons" graphics ----
# Each icon is drawn around (x, y) in viewBox units, `s` scales it, and returns [(d, delay_s, cls, draw_seconds), ...]; all paths use the same stroke as the rest.
import math


def _n(v):
    return f"{round(v, 1):g}"


def _circ(cx, cy, r):
    return f"M{_n(cx - r)},{_n(cy)} a{_n(r)},{_n(r)} 0 1,0 {_n(2 * r)},0 a{_n(r)},{_n(r)} 0 1,0 {_n(-2 * r)},0"


def _seg(a, b, ra=0.0, rb=0.0):
    """straight line a -> b, shortened by ra at the start and rb at the end"""
    L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    return f"M{_n(a[0] + ux * ra)},{_n(a[1] + uy * ra)} L{_n(b[0] - ux * rb)},{_n(b[1] - uy * rb)}"


def _head(tip, frm, size=14):
    """two short strokes making an arrow head at `tip`, pointing away from `frm`"""
    ang = math.atan2(tip[1] - frm[1], tip[0] - frm[0])
    out = ""
    for da in (math.radians(155), math.radians(-155)):
        out += f" M{_n(tip[0])},{_n(tip[1])} L{_n(tip[0] + size * math.cos(ang + da))},{_n(tip[1] + size * math.sin(ang + da))}"
    return out


def _rrect(x0, y0, x1, y1, r):
    return (f"M{_n(x0 + r)},{_n(y0)} H{_n(x1 - r)} Q{_n(x1)},{_n(y0)} {_n(x1)},{_n(y0 + r)} V{_n(y1 - r)} Q{_n(x1)},{_n(y1)} {_n(x1 - r)},{_n(y1)} "
            f"H{_n(x0 + r)} Q{_n(x0)},{_n(y1)} {_n(x0)},{_n(y1 - r)} V{_n(y0 + r)} Q{_n(x0)},{_n(y0)} {_n(x0 + r)},{_n(y0)} Z")


def i_graph(x, y, s, cls, it):
    """a node-and-link network picture"""
    N = [(-62, -6), (-30, -34), (10, -24), (44, -40), (60, 2), (18, 20), (-20, 26)]
    E = [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (5, 6), (6, 0), (1, 5), (2, 4)]
    P = [(x + s * a, y + s * b) for a, b in N]
    out = [(_seg(P[a], P[b], 8 * s, 8 * s), 0.05 * k, cls or "w", 0.4) for k, (a, b) in enumerate(E)]
    out += [(_circ(px, py, 7 * s), 0.1 + 0.07 * j, cls or "w", 0.35) for j, (px, py) in enumerate(P)]
    return out


def i_strike(x, y, s, cls, it):
    w, h = it.get("w", 190) * s / 2, it.get("h", 120) * s / 2
    return [(f"M{_n(x - w)},{_n(y + h)} L{_n(x + w)},{_n(y - h)}", 0.0, cls or "b", 0.35)]


def i_bubble(x, y, s, cls, it):
    d = (f"M{_n(x - 46 * s)},{_n(y - 40 * s)} H{_n(x + 46 * s)} Q{_n(x + 60 * s)},{_n(y - 40 * s)} {_n(x + 60 * s)},{_n(y - 26 * s)} V{_n(y + 12 * s)} "
         f"Q{_n(x + 60 * s)},{_n(y + 26 * s)} {_n(x + 46 * s)},{_n(y + 26 * s)} H{_n(x - 12 * s)} L{_n(x - 36 * s)},{_n(y + 48 * s)} V{_n(y + 26 * s)} "
         f"H{_n(x - 46 * s)} Q{_n(x - 60 * s)},{_n(y + 26 * s)} {_n(x - 60 * s)},{_n(y + 12 * s)} V{_n(y - 26 * s)} Q{_n(x - 60 * s)},{_n(y - 40 * s)} {_n(x - 46 * s)},{_n(y - 40 * s)} Z")
    return [(d, 0.0, cls or "w", 0.7), (f"M{_n(x - 34 * s)},{_n(y - 14 * s)} H{_n(x + 34 * s)}", 0.55, cls or "w", 0.3),
            (f"M{_n(x - 34 * s)},{_n(y + 4 * s)} H{_n(x + 8 * s)}", 0.7, cls or "w", 0.3)]


def i_magnifier(x, y, s, cls, it):
    return [(_circ(x - 8 * s, y - 8 * s, 24 * s), 0.0, cls or "b", 0.55), (f"M{_n(x + 10 * s)},{_n(y + 10 * s)} L{_n(x + 36 * s)},{_n(y + 36 * s)}", 0.4, cls or "b", 0.3)]


def i_text(x, y, s, cls, it):
    return [(f"M{_n(x - 30 * s)},{_n(y + dy * s)} H{_n(x + dx * s)}", 0.12 * k, cls or "w", 0.35) for k, (dy, dx) in enumerate([(-18, 30), (0, 30), (18, 8)])]


def i_image(x, y, s, cls, it):
    return [(_rrect(x - 36 * s, y - 28 * s, x + 36 * s, y + 28 * s, 5 * s), 0.0, cls or "w", 0.5),
            (f"M{_n(x - 36 * s)},{_n(y + 20 * s)} L{_n(x - 10 * s)},{_n(y - 4 * s)} L{_n(x + 6 * s)},{_n(y + 12 * s)} L{_n(x + 16 * s)},{_n(y + 2 * s)} L{_n(x + 36 * s)},{_n(y + 22 * s)}", 0.3, cls or "w", 0.4),
            (_circ(x + 16 * s, y - 12 * s, 6 * s), 0.55, cls or "b", 0.3)]


def i_code(x, y, s, cls, it):
    return [(f"M{_n(x - 12 * s)},{_n(y - 22 * s)} L{_n(x - 36 * s)},{_n(y)} L{_n(x - 12 * s)},{_n(y + 22 * s)}", 0.0, cls or "w", 0.35),
            (f"M{_n(x + 12 * s)},{_n(y - 22 * s)} L{_n(x + 36 * s)},{_n(y)} L{_n(x + 12 * s)},{_n(y + 22 * s)}", 0.15, cls or "w", 0.35),
            (f"M{_n(x + 5 * s)},{_n(y - 28 * s)} L{_n(x - 5 * s)},{_n(y + 28 * s)}", 0.3, "b", 0.3)]


def i_page(x, y, s, cls, it):
    x0, y0 = x - 30 * s, y - 38 * s
    return [(f"M{_n(x0)},{_n(y0)} H{_n(x0 + 38 * s)} L{_n(x0 + 60 * s)},{_n(y0 + 22 * s)} V{_n(y0 + 76 * s)} H{_n(x0)} Z", 0.0, cls or "w", 0.5),
            (f"M{_n(x0 + 38 * s)},{_n(y0)} V{_n(y0 + 22 * s)} H{_n(x0 + 60 * s)}", 0.3, cls or "w", 0.25),
            (f"M{_n(x0 + 12 * s)},{_n(y0 + 44 * s)} H{_n(x0 + 48 * s)}", 0.45, "b", 0.3)]


def i_ring(x, y, s, cls, it):
    return [(_circ(x, y, it.get("r", 34) * s), 0.0, cls or "b", 0.55)]


def i_dot(x, y, s, cls, it):
    return [(_circ(x, y, it.get("r", 10) * s), 0.0, cls or "w", 0.4)]


def i_coin(x, y, s, cls, it):
    return [(_circ(x, y, 13 * s), 0.0, cls or "b", 0.4), (_circ(x, y, 6 * s), 0.12, cls or "b", 0.3)]


def i_arrow(x, y, s, cls, it):
    a, b = (x, y), (it["x2"], it["y2"])
    return [(_seg(a, b) + _head(b, a, 14 * s), 0.0, cls or "w", 0.5)]


def i_carrow(x, y, s, cls, it):
    """curved arrow from (x, y) to (x2, y2) bending towards control point (cx, cy)"""
    a, c, b = (x, y), (it["cx"], it["cy"]), (it["x2"], it["y2"])
    return [(f"M{_n(a[0])},{_n(a[1])} Q{_n(c[0])},{_n(c[1])} {_n(b[0])},{_n(b[1])}" + _head(b, c, 14 * s), 0.0, cls or "w", 0.7)]


def i_window(x, y, s, cls, it):
    w, h = it.get("w", 240) * s / 2, it.get("h", 150) * s / 2
    return [(_rrect(x - w, y - h, x + w, y + h, 10 * s), 0.0, cls or "b", 0.8), (f"M{_n(x - w)},{_n(y - h + 28 * s)} H{_n(x + w)}", 0.5, cls or "b", 0.4)]


def i_wline(x, y, s, cls, it):
    return [(f"M{_n(x)},{_n(y)} H{_n(x + it.get('len', 100) * s)}", 0.0, cls or "w", 0.45)]


PIX = {"<": ["....#", "...#.", "..#..", ".#...", "..#..", "...#.", "....#"],
       "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
       ">": ["#....", ".#...", "..#..", "...#.", "..#..", ".#...", "#...."]}


def i_pxcode(x, y, s, cls, it):
    """pixel-art </> (pixelated, bright colours): each pixel is a 12-unit square drawn as a butt-capped stroke, popping in left to right"""
    p, out, k = 12 * s, [], 0
    cols = it.get("colors", ["cy", "cp", "cg"])
    for gi, ch in enumerate("</>"):
        x0 = x - 3 * 6 * p / 2 + gi * 6 * p
        for r, row in enumerate(PIX[ch]):
            for c, v in enumerate(row):
                if v == "#":
                    px, py = x0 + c * p, y - 3.5 * p + r * p + p / 2
                    out.append((f"M{_n(px)},{_n(py)} h{_n(p)}", 0.02 * k, f"px {cols[gi]}", 0.08))
                    k += 1
    return out


def i_emoji(x, y, s, cls, it):
    """an Apple emoji image (size `size` viewBox units) centred at x, y; walk.py pops it in"""
    sz = it.get("size", 64) * s
    return [(f"IMG:{it['emoji']}:{_n(x)}:{_n(y)}:{_n(sz)}", 0.0, "", 0.25)]


def i_fork(x, y, s, cls, it):
    """a road that splits in two: stem up from (x, y), then a left and a right branch (`w` apart, `h` tall)"""
    w, h = it.get("w", 300) * s / 2, it.get("h", 120) * s
    stem = (f"M{_n(x)},{_n(y)} V{_n(y - h * 0.35)}", 0.0, cls or "w", 0.35)
    left = (f"M{_n(x)},{_n(y - h * 0.35)} C{_n(x)},{_n(y - h * 0.7)} {_n(x - w)},{_n(y - h * 0.6)} {_n(x - w)},{_n(y - h)}", 0.3, it.get("lcls", "cy"), 0.5)
    right = (f"M{_n(x)},{_n(y - h * 0.35)} C{_n(x)},{_n(y - h * 0.7)} {_n(x + w)},{_n(y - h * 0.6)} {_n(x + w)},{_n(y - h)}", it.get("rdelay", 0.3), it.get("rcls", "cg"), 0.5)
    return [stem, left, right]


def i_line(x, y, s, cls, it):
    return [(f"M{_n(x)},{_n(y)} L{_n(it['x2'])},{_n(it['y2'])}", 0.0, cls or "w", it.get("dur", 0.4))]


def i_photo(x, y, s, cls, it):
    """a real image (cut-out logo / screenshot) from the project's photos dir, `w` x `h` viewBox units centred at x, y; walk.py fades it in"""
    w, h = it.get("w", 160) * s, it.get("h", 100) * s
    return [(f"PIC:{it['file']}:{_n(x)}:{_n(y)}:{_n(w)}:{_n(h)}", 0.0, "", 0.5)]


def i_laptop(x, y, s, cls, it):
    w, h = 76 * s, 48 * s
    return [(f"M{_n(x - w / 2)},{_n(y + h / 2)} V{_n(y - h / 2)} H{_n(x + w / 2)} V{_n(y + h / 2)}", 0.0, cls or "w", 0.5),
            (f"M{_n(x - w / 2 - 14 * s)},{_n(y + h / 2 + 6 * s)} H{_n(x + w / 2 + 14 * s)}", 0.35, cls or "w", 0.35)]


def i_dumbbell(x, y, s, cls, it):
    out = [(f"M{_n(x - 34 * s)},{_n(y)} H{_n(x + 34 * s)}", 0.0, cls or "w", 0.4)]
    for k, sx in enumerate((-1, 1)):
        out.append((f"M{_n(x + sx * 34 * s)},{_n(y - 22 * s)} V{_n(y + 22 * s)}", 0.25 + k * 0.1, cls or "w", 0.3))
        out.append((f"M{_n(x + sx * 46 * s)},{_n(y - 14 * s)} V{_n(y + 14 * s)}", 0.35 + k * 0.1, cls or "w", 0.25))
    return out


def i_loop(x, y, s, cls, it):
    """two curved arrows chasing each other round a circle (repeat)"""
    r = it.get("r", 32) * s
    a = (f"M{_n(x - r)},{_n(y)} A{_n(r)},{_n(r)} 0 0 1 {_n(x + r)},{_n(y)}" + _head((x + r, y), (x + r, y - 30), 12 * s))
    b = (f"M{_n(x + r)},{_n(y + 8 * s)} A{_n(r)},{_n(r)} 0 0 1 {_n(x - r)},{_n(y + 8 * s)}" + _head((x - r, y + 8 * s), (x - r, y + 38 * s), 12 * s))
    return [(a, 0.0, cls or "w", 0.5), (b, 0.35, cls or "w", 0.5)]


def i_gift(x, y, s, cls, it):
    w, h = 70 * s, 50 * s
    return [(_rrect(x - w / 2, y - h / 2 + 10 * s, x + w / 2, y + h / 2 + 10 * s, 6 * s), 0.0, cls or "w", 0.5),
            (f"M{_n(x - w / 2 - 6 * s)},{_n(y - h / 2 + 10 * s)} H{_n(x + w / 2 + 6 * s)}", 0.3, cls or "w", 0.3),
            (f"M{_n(x)},{_n(y - h / 2 + 10 * s)} V{_n(y + h / 2 + 10 * s)}", 0.4, it.get("rcls", "b"), 0.3),
            (f"M{_n(x)},{_n(y - h / 2 + 10 * s)} C{_n(x - 26 * s)},{_n(y - h / 2 - 16 * s)} {_n(x - 30 * s)},{_n(y - h / 2 + 8 * s)} {_n(x)},{_n(y - h / 2 + 10 * s)} "
             f"C{_n(x + 30 * s)},{_n(y - h / 2 + 8 * s)} {_n(x + 26 * s)},{_n(y - h / 2 - 16 * s)} {_n(x)},{_n(y - h / 2 + 10 * s)}", 0.55, it.get("rcls", "b"), 0.4)]


def i_ticket(x, y, s, cls, it):
    w, h, n = 96 * s, 52 * s, 9 * s
    x0, y0, x1, y1 = x - w / 2, y - h / 2, x + w / 2, y + h / 2
    d = (f"M{_n(x0)},{_n(y0)} H{_n(x1)} V{_n(y - n)} A{_n(n)},{_n(n)} 0 0 0 {_n(x1)},{_n(y + n)} V{_n(y1)} H{_n(x0)} V{_n(y + n)} "
         f"A{_n(n)},{_n(n)} 0 0 0 {_n(x0)},{_n(y - n)} Z")
    return [(d, 0.0, cls or "w", 0.6), (f"M{_n(x + 18 * s)},{_n(y0 + 8 * s)} V{_n(y1 - 8 * s)}", 0.4, it.get("rcls", "b"), 0.3)]


def i_half(x, y, s, cls, it):
    """a ring with its right half drawn again in the accent colour (50 %)"""
    r = it.get("r", 30) * s
    return [(_circ(x, y, r), 0.0, cls or "w", 0.6),
            (f"M{_n(x)},{_n(y - r)} A{_n(r)},{_n(r)} 0 0 1 {_n(x)},{_n(y + r)}", 0.45, it.get("rcls", "b"), 0.5)]


ICONS = {"photo": i_photo, "laptop": i_laptop, "dumbbell": i_dumbbell, "loop": i_loop, "gift": i_gift, "ticket": i_ticket, "half": i_half,
         "pxcode": i_pxcode, "emoji": i_emoji, "fork": i_fork, "line": i_line, "graph": i_graph, "strike": i_strike, "bubble": i_bubble, "magnifier": i_magnifier, "text": i_text, "image": i_image, "code": i_code, "page": i_page,
         "ring": i_ring, "dot": i_dot, "coin": i_coin, "arrow": i_arrow, "carrow": i_carrow, "window": i_window, "wline": i_wline}


def icons(items, base, emoji_src=None):
    """items: [{"icon": name, "x":, "y":, "s":, "cls":, "at": anchor-or-seconds, "delay": extra seconds, ...icon params}]; `base(at)` -> seconds after the graphic starts drawing.
    Returns (paths, draw_seconds) for walk.py."""
    out, durs = [], []
    for it in items:
        if it["icon"] not in ICONS:
            raise SystemExit(f"icon {it['icon']!r} unknown ({', '.join(ICONS)})")
        t0 = (base(it["at"]) if "at" in it else 0.0) + it.get("delay", 0.0)
        for d, dt, cls, dur in ICONS[it["icon"]](it.get("x", 300), it.get("y", 70), it.get("s", 1.0), it.get("cls"), it):
            out.append(_p(d, max(0.0, t0 + dt), cls))
            durs.append(dur)
    return out, durs


def _el(prefix, i, d, t, cls, emoji_src):
    if d.startswith("IMG:"):    # IMG:<emoji>:<x>:<y>:<size>
        _, ch, x, y, sz = d.split(":")
        x, y, sz = float(x), float(y), float(sz)
        return f'<image id="{prefix}p{i}" href="{emoji_src(ch)}" x="{_n(x - sz / 2)}" y="{_n(y - sz / 2)}" width="{_n(sz)}" height="{_n(sz)}" style="opacity:0"/>'
    if d.startswith("PIC:"):    # PIC:<file>:<x>:<y>:<w>:<h> (file relative to the photos dir)
        _, f, x, y, w, h = d.split(":")
        x, y, w, h = float(x), float(y), float(w), float(h)
        return f'<image id="{prefix}p{i}" href="{emoji_src("PIC:" + f)}" x="{_n(x - w / 2)}" y="{_n(y - h / 2)}" width="{_n(w)}" height="{_n(h)}" preserveAspectRatio="xMidYMid meet" style="opacity:0"/>'
    return f'<path id="{prefix}p{i}" class="d {cls}" pathLength="1" d="{d}" style="--t:{t}s"/>'


def svg(viewbox, paths, prefix, numline=False, bar=None, emoji_src=None):
    body = "".join(_el(prefix, i, d, t, cls, emoji_src) for i, (d, t, cls) in enumerate(paths))
    if bar:    # bar = (left label, right label, mark label, x of the mark)
        body += (f'<text class="lab" x="30" y="124">{bar[0]}</text><text class="lab" x="570" y="124">{bar[1]}</text>'
                 f'<text class="lab k" x="{bar[3]}" y="124">{bar[2]}</text>')
    if numline:
        body += '<text class="lab" x="30" y="124">0</text><text class="lab" x="570" y="124">1</text><circle class="dot" cx="30" cy="60" r="13"/>'
    return (f'<svg class="g" viewBox="{viewbox}" xmlns="http://www.w3.org/2000/svg" fill="none" stroke-width="{W}" stroke-linecap="round" stroke-linejoin="round">{body}</svg>')
