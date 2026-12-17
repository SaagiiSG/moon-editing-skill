"""Shared pieces for the themed components: card CSS driven by look variables, text/number helpers, icons, a tiny JS writer.

Themed cards never hard-code a colour or a font: they read --bg --card --ink --muted --line --accent --accent2 --soft --on --good --bad
and --f-display / --f-body / --f-accent / --f-mono, so any palette and any pairing can be put on any of them.
"""
import html
import re

CSS = """
.card.t{background:var(--card);border-color:var(--line);color:var(--ink);font-family:var(--f-body);font-weight:var(--w-body);font-synthesis:none}
.card.t .bar{border-color:var(--line)}.card.t .bar i{background:var(--line)}
.card.t .bar b{font-family:var(--f-body);font-weight:700;color:var(--muted)}
.card.t .bar em{font-family:var(--f-body);color:var(--accent);background:var(--soft)}
.tb{position:absolute;left:0;right:0;top:64px;bottom:0;overflow:hidden}
.t-h{font-family:var(--f-display);font-weight:var(--w-display);font-style:var(--s-display);font-stretch:var(--st-display);letter-spacing:var(--ls-display);text-transform:var(--tt-display);line-height:1.04}
.t-k{font-family:var(--f-accent);font-weight:var(--w-accent);font-style:var(--s-accent);font-stretch:var(--st-accent);letter-spacing:var(--ls-accent);text-transform:var(--tt-accent);color:var(--muted);font-size:calc(25px*var(--k-accent));line-height:1.1}
.t-b{font-family:var(--f-body);font-weight:var(--w-body);line-height:1.3}
.t-m{font-family:var(--f-mono);font-weight:600}
.t-chip{display:inline-flex;align-items:center;gap:8px;background:var(--accent);color:var(--on);border-radius:999px;padding:6px 20px 8px;font-family:var(--f-body);font-weight:800;line-height:1.1}
.t-chip.soft{background:var(--soft);color:var(--accent)}
.t-chip.line{background:transparent;color:var(--ink);border:2px solid var(--line)}
.t-nw{white-space:nowrap}
.t-abs{position:absolute}
.t-ico{display:block}
"""

JS = r"""function mgType(el,text,t0,dur){const o={p:0};tl.to(o,{p:1,duration:dur,ease:'none',onUpdate(){el.textContent=text.slice(0,Math.round(o.p*text.length))}},t0)}
function mgCount(el,a,b,t0,dur,dec,pre,suf,ease){const o={v:a};tl.to(o,{v:b,duration:dur,ease:ease||'power3.out',onUpdate(){const s=o.v.toFixed(dec).split('.');s[0]=s[0].replace(/\B(?=(\d{3})+(?!\d))/g,',');el.textContent=pre+s.join('.')+suf}},t0)}
function mgSteps(el,times,t0,total,suf){const o={p:0};tl.to(o,{p:1,duration:total,ease:'none',onUpdate(){const c=o.p*total;let n=0;for(const x of times)if(x<=c)n++;el.textContent=n+suf}},t0)}
"""

ICONS = {  # 24x24, stroke icons (own paths, no third-party set)
    "bell": "M6 17h12l-1.5-2V10a4.5 4.5 0 0 0-9 0v5zM10 20a2 2 0 0 0 4 0",
    "dollar": "M12 3v18M16.5 7.6C15.6 6.4 14 5.8 12 5.8c-2.5 0-4 1.2-4 3 0 4.4 8.3 2.2 8.3 6.4 0 1.8-1.6 3-4.3 3-2 0-3.700-.6-4.600-1.900",
    "heart": "M12 20s-7-4.400-7-10a4 4 0 0 1 7-2.500A4 4 0 0 1 19 10c0 5.600-7 10-7 10z",
    "user": "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4 20c1-4 4-6 8-6s7 2 8 6",
    "bolt": "M13 3 5 13h6l-1 8 8-10h-6z",
    "msg": "M4 5h16v11H9l-5 4z",
    "check": "M5 12.500l4.500 4.500L19 7.500",
    "search": "M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM16.500 16.500 21 21",
    "star": "M12 3l2.700 5.600 6.100.9-4.400 4.300 1 6.100L12 17l-5.400 2.900 1-6.100L3.200 9.500l6.100-.9z",
    "rocket": "M12 3c3 2 5 5 5 9l-2 3H9l-2-3c0-4 2-7 5-9zM9 15l-2 4M15 15l2 4M12 9.500v.1",
    "code": "M8 7 3 12l5 5M16 7l5 5-5 5M14 5l-4 14",
    "clock": "M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16zM12 8v4.500l3 2",
    "flag": "M6 21V4M6 5h11l-2 4 2 4H6",
    "mail": "M4 6h16v12H4zM4 7l8 6 8-6",
    "play": "M8 5v14l11-7z",
    "cart": "M3 4h2.500l2 11h10l2-8H7M9 20v.1M17 20v.1",
    "sparkle": "M12 3l1.800 5.200L19 10l-5.200 1.800L12 17l-1.800-5.200L5 10l5.200-1.800zM19 16l.8 2.200L22 19l-2.200.8L19 22l-.8-2.200L16 19l2.200-.8z",
    "mic": "M12 4a3 3 0 0 0-3 3v5a3 3 0 0 0 6 0V7a3 3 0 0 0-3-3zM6 11a6 6 0 0 0 12 0M12 17v3",
    "scissors": "M6 6a2 2 0 1 0 .1 0M6 18a2 2 0 1 0 .1 0M8 7.500 20 17M8 16.500 20 7",
    "trend": "M3 17l6-6 4 4 8-8M15 7h6v6",
}


def icon(name, size=40, sw=2.2, color="currentColor", extra=""):
    return (f'<svg class="t-ico" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round" {extra}><path d="{ICONS[name]}"/></svg>')


def esc(s):
    return html.escape(str(s), quote=True)


def num(v):
    v = round(float(v), 3)
    return str(int(v)) if v == int(v) else str(v)


def _js(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return num(v)
    if isinstance(v, str):
        return "'" + v.replace("\\", "\\\\").replace("'", "\\'") + "'"
    if isinstance(v, dict):
        return "{" + ",".join(f"{k if re.fullmatch(r'[A-Za-z_$][\w$]*', k) else _js(k)}:{_js(x)}" for k, x in v.items()) + "}"
    if isinstance(v, (list, tuple)):
        return "[" + ",".join(_js(x) for x in v) + "]"
    raise TypeError(v)


class TL:
    """Collects timeline lines. Keys are unquoted, strings single-quoted: the same shape the hand-written components use."""

    def __init__(self):
        self.lines = []

    def to(self, sel, props, t):
        self.lines.append(f"tl.to('{sel}',{_js(props)},{num(t)});")

    def frm(self, sel, props, t):
        self.lines.append(f"tl.from('{sel}',{_js(props)},{num(t)});")

    def fromto(self, sel, a, b, t):
        self.lines.append(f"tl.fromTo('{sel}',{_js(a)},{_js(b)},{num(t)});")

    def set(self, sel, props, t):
        self.lines.append(f"tl.set('{sel}',{_js(props)},{num(t)});")

    def raw(self, line):
        self.lines.append(line)

    def type(self, sel, text, t, dur):
        self.lines.append(f"mgType($('{sel}'),{_js(text)},{num(t)},{num(dur)});")

    def count(self, sel, a, b, t, dur, dec=0, pre="", suf="", ease=None):
        self.lines.append(f"mgCount($('{sel}'),{num(a)},{num(b)},{num(t)},{num(dur)},{dec},{_js(pre)},{_js(suf)},{_js(ease or 'power3.out')});")
