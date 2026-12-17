"""Moon: the dreamy end of Night City. Indigo to coral dusk, a big moon with orbit rings, stars, a lit skyline, soft light leaks."""
from ..core import esc, rich

NAME = "moon"
TITLE = "Moon"
BLURB = "The dreamy end: indigo to coral dusk, a big moon with orbit rings, stars, a lit skyline, thin serif italics."
FAMILIES = ["Cormorant Garamond", "Montserrat", "Manrope"]
PALETTE = [("night", "#120A38"), ("violet", "#2A1363"), ("pink", "#E2478F"), ("coral", "#FF8A5B"), ("moon", "#FFEAF3"), ("cyan", "#6FF3E6")]
DEFS = ('<svg width="0" height="0" style="position:absolute"><filter id="g-moon" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" seed="3" stitchTiles="stitch"/>'
        '<feColorMatrix values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  0 0 0 1.4 -.2"/></filter></svg>')


def _lcg(seed):
    x = seed
    while True:
        x = (x * 1103515245 + 12345) & 0x7FFFFFFF
        yield x / 0x7FFFFFFF


def _stars():
    r = _lcg(11)
    out = []
    for _ in range(80):
        x, y, a = int(next(r) * 1060) + 10, int(next(r) * 820) + 20, 0.25 + next(r) * 0.65
        sz = 2 if next(r) < .8 else 3
        out.append(f'<i style="left:{x}px;top:{y}px;width:{sz}px;height:{sz}px;opacity:{a:.2f}"></i>')
    return "".join(out)


def _skyline():
    r = _lcg(5)
    x, out = -10, ""
    while x < 1090:
        w = 54 + int(next(r) * 70)
        h = 64 + int(next(r) * 118)
        shade = "#0B0524" if next(r) < .6 else "#170B3C"
        win = ""
        for _ in range(int(next(r) * 6)):
            wx, wy = 10 + int(next(r) * max(w - 26, 1)), 12 + int(next(r) * max(h - 30, 1))
            win += f'<u style="left:{wx}px;top:{wy}px"></u>'
        out += f'<b style="left:{x}px;width:{w}px;height:{h}px;background:{shade}">{win}</b>'
        x += w + int(next(r) * 8)
    return f'<div class="sky">{out}</div>'


STARS, SKY = _stars(), _skyline()
CSS = """
@S{background:#120A38;color:#FFF3F8;font-family:'Montserrat',sans-serif}
@S .bg{position:absolute;inset:0;background:linear-gradient(180deg,#120A38 0%,#2A1363 34%,#7A2A8E 62%,#D9457F 84%,#FF8A5B 100%)}
@S .st i{position:absolute;display:block;border-radius:50%;background:#FFF3F8}
@S .leak{position:absolute;inset:0;background:radial-gradient(620px 520px at -6% 78%,rgba(255,138,91,.55),transparent 70%),radial-gradient(520px 420px at 106% 40%,rgba(226,71,143,.35),transparent 70%);mix-blend-mode:screen}
@S .gr{position:absolute;inset:0;width:100%;height:100%;opacity:.3;mix-blend-mode:overlay;z-index:30}
@S .sky{position:absolute;left:0;right:0;bottom:0;height:200px;z-index:8}
@S .sky b{position:absolute;bottom:0;display:block}
@S .sky u{position:absolute;display:block;width:7px;height:9px;background:#FFD9A0;opacity:.85;box-shadow:0 0 8px rgba(255,217,160,.8)}
@S .moon{position:absolute;border-radius:50%;background:radial-gradient(circle at 34% 30%,#FFFFFF 0%,#FFEAF3 38%,#F3C6DD 100%);box-shadow:0 0 110px 34px rgba(255,214,235,.36),0 0 260px 90px rgba(226,71,143,.28);z-index:4}
@S .moon:after{content:"";position:absolute;inset:0;border-radius:50%;background:radial-gradient(circle at 62% 66%,rgba(170,110,160,.30) 0 9%,transparent 10%),radial-gradient(circle at 30% 70%,rgba(170,110,160,.22) 0 6%,transparent 7%),radial-gradient(circle at 70% 28%,rgba(170,110,160,.2) 0 5%,transparent 6%)}
@S .ring{position:absolute;border-radius:50%;border:2px solid rgba(255,243,248,.22);z-index:3}
@S .top{position:absolute;left:84px;right:84px;top:64px;display:flex;justify-content:space-between;font:600 26px 'Montserrat',sans-serif;letter-spacing:.42em;text-transform:uppercase;color:rgba(255,243,248,.85);z-index:30}
@S .sw{position:absolute;right:84px;bottom:46px;font:600 26px 'Montserrat',sans-serif;letter-spacing:.4em;color:#FFE9C8;z-index:31}
@S .kick{position:absolute;font:500 28px 'Montserrat',sans-serif;letter-spacing:.34em;text-transform:uppercase;color:#FFB9D6;z-index:10}
@S .w{position:absolute;font:500 84px/1.2 'Montserrat',sans-serif;letter-spacing:.22em;text-transform:uppercase;color:rgba(255,243,248,.92);z-index:10}
@S .it{position:absolute;font-family:'Cormorant Garamond',serif;font-style:italic;font-weight:600;line-height:.9;color:#FFF3F8;text-shadow:0 0 34px rgba(255,150,200,.55);z-index:10;text-wrap:balance}
@S .it em{font-style:italic;color:#FF9CC8;text-shadow:0 0 30px rgba(255,120,190,.8)}
@S .glass{position:absolute;background:rgba(18,10,56,.5);border:1.5px solid rgba(255,243,248,.38);border-radius:70px;z-index:10}
@S .mt{font-family:'Montserrat',sans-serif;font-weight:500;line-height:1.25}
@S .lab{position:absolute;font:600 26px 'Montserrat',sans-serif;letter-spacing:.34em;text-transform:uppercase;z-index:10}
"""


def chrome(i, n):
    sw = "" if i == n - 1 else '<div class="sw">SWIPE →</div>'
    return (f'<div class="bg"></div><div class="st">{STARS}</div><div class="leak"></div>{SKY}'
            f'<div class="top"><span>@BRAND</span><span>{i + 1:02d} — {n:02d}</span></div>{sw}'
            '<svg class="gr"><rect width="100%" height="100%" filter="url(#g-moon)"/></svg>')


def slide(kind, d, i, n):
    c = chrome(i, n)
    kk = esc(d.get("kicker", ""))
    if kind == "cover":
        lines = d["title"].split("\n")
        h = (len(lines) + 1) // 2
        a, b = "<br>".join(esc(x) for x in lines[:h]), "<br>".join(esc(x) for x in lines[h:])
        return (c + '<div class="ring" style="left:60px;top:-60px;width:900px;height:900px" data-bleed></div><div class="ring" style="left:-40px;top:-160px;width:1100px;height:1100px" data-bleed></div>'
                '<div class="moon" style="left:520px;top:170px;width:520px;height:520px" data-bleed></div>'
                f'<div class="kick" style="left:84px;top:176px">— {kk}</div>'
                f'<div class="w" style="left:80px;top:560px">{a}</div>'
                f'<div class="it" style="left:76px;top:790px;font-size:236px;line-height:.82">{b}</div>'
                f'<div class="it" style="left:84px;top:232px;font-size:48px;font-weight:500;text-shadow:none;color:#FFD9EA;line-height:1.1">{rich(d.get("sub", ""))}</div>')
    if kind == "statement":
        lab = f'<div class="lab" style="position:static;color:#FFB9D6;font-size:22px">{esc(d["note_label"])}</div>' if d.get("note_label") else ""
        return (c + '<div class="ring" style="left:600px;top:60px;width:560px;height:560px" data-bleed></div>'
                '<div class="moon" style="left:760px;top:150px;width:250px;height:250px"></div>'
                f'<div class="kick" style="left:84px;top:176px">— {kk}</div>'
                f'<div class="it" data-fit data-fith="505" style="left:80px;top:430px;width:900px;font-size:156px">{rich(d["title"])}</div>'
                f'<div class="glass" style="left:84px;top:960px;width:912px;padding:26px 50px 34px">{lab}'
                f'<div class="mt" style="font-size:50px;margin-top:8px">{rich(d.get("note", ""))}</div></div>')
    if kind == "steps":
        ph = ['background:#1d1048;border:3px solid rgba(255,243,248,.65)',
              'background:linear-gradient(90deg,#FFEAF3 50%,#1d1048 50%);border:3px solid rgba(255,243,248,.65)',
              'background:radial-gradient(circle at 34% 30%,#fff,#FFEAF3 40%,#F3C6DD);box-shadow:0 0 50px 14px rgba(255,214,235,.45)']
        rows = ""
        for j, s in enumerate(d["steps"][:3]):
            y = 600 + j * 190
            rows += (f'<div style="position:absolute;left:96px;top:{y}px;width:120px;height:120px;border-radius:50%;{ph[j]};z-index:10"></div>'
                     f'<div class="lab" style="left:262px;top:{y + 4}px;color:#FFB9D6;font-size:22px">step {j + 1}</div>'
                     f'<div class="mt" style="position:absolute;left:262px;top:{y + 42}px;width:720px;font-size:50px;font-weight:600;z-index:10">{rich(s)}</div>')
        return (c + f'<div class="kick" style="left:84px;top:176px">— {kk}</div>'
                f'<div class="it" style="left:80px;top:236px;width:900px;font-size:128px">{rich(d["title"])}</div>'
                f'<div class="mt" style="position:absolute;left:84px;top:480px;font-size:34px;color:#FFD9EA;z-index:10">{rich(d.get("note", ""))}</div>'
                '<div style="position:absolute;left:154px;top:720px;height:400px;border-left:3px dotted rgba(255,243,248,.4);z-index:9"></div>' + rows)
    if kind == "compare":
        L, R = d["left"], d["right"]
        return (c + f'<div class="kick" style="left:84px;top:176px">— {kk}</div>'
                '<div class="moon" style="left:96px;top:300px;width:220px;height:220px;opacity:.5;box-shadow:none;-webkit-mask:radial-gradient(circle at 72% 50%,transparent 54%,#000 55%);mask:radial-gradient(circle at 72% 50%,transparent 54%,#000 55%)"></div>'
                f'<div class="lab" style="left:370px;top:310px;color:#FFB9D6">{esc(L["label"])}</div>'
                f'<div class="it" style="left:370px;top:360px;width:640px;font-size:92px;color:#C9B3D6;text-shadow:none;text-decoration:line-through;text-decoration-thickness:4px;text-decoration-color:#FF8A5B">{rich(L["text"])}</div>'
                '<div class="moon" style="left:76px;top:690px;width:270px;height:270px"></div>'
                f'<div class="lab" style="left:400px;top:700px;color:#FFE9C8">{esc(R["label"])}</div>'
                f'<div class="it" style="left:400px;top:748px;width:620px;font-size:104px">{rich(R["text"])}</div>')
    return (c + f'<div class="kick" style="left:84px;top:176px">— {kk}</div>'
            '<div class="ring" style="left:-130px;top:90px;width:1340px;height:1340px" data-bleed></div>'
            '<div class="moon" style="left:170px;top:250px;width:740px;height:740px"></div>'
            f'<div class="it" style="left:84px;width:912px;top:380px;text-align:center;font-size:190px;color:#241055;text-shadow:none">{rich(d["title"])}</div>'
            f'<div class="mt" style="position:absolute;left:84px;width:912px;top:560px;text-align:center;font-weight:800;font-size:300px;line-height:1;color:#241055;z-index:10">{rich(d.get("pill", "AI"))}</div>'
            f'<div class="mt" style="position:absolute;left:84px;right:84px;top:1030px;text-align:center;font-size:46px;z-index:10;text-shadow:0 2px 18px rgba(18,10,56,.6)">{rich(d.get("sub", ""))}</div>')
