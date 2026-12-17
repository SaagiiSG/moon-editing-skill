"""Night City: season-1 energy. Black, hazard yellow, hot magenta and cyan, cut-corner panels, RGB-split headlines, scanlines."""
from ..core import esc, rich

NAME = "night_city"
TITLE = "Night City"
BLURB = "Season-1 energy: black, hazard yellow, hot magenta and cyan, cut-corner panels, split-colour headlines, scanlines."
FAMILIES = ["Oswald", "JetBrains Mono", "IBM Plex Sans"]
PALETTE = [("black", "#0A0912"), ("panel", "#14111F"), ("yellow", "#FCEE0A"), ("cyan", "#12E3F5"), ("magenta", "#FF2D7A"), ("ink", "#F3F1E7")]
CSS = """
@S{background:#0A0912;color:#F3F1E7;font-family:'IBM Plex Sans',sans-serif}
@S .bg{position:absolute;inset:0;background:radial-gradient(900px 700px at 4% 104%,rgba(255,45,122,.30),transparent 62%),radial-gradient(800px 640px at 104% -2%,rgba(18,227,245,.22),transparent 60%),#0A0912}
@S .grid{position:absolute;inset:0;background-image:linear-gradient(rgba(252,238,10,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(252,238,10,.05) 1px,transparent 1px);background-size:54px 54px}
@S .scan{position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(0,0,0,.20) 0 2px,transparent 2px 5px);z-index:60}
@S .br{position:absolute;width:64px;height:64px;border:0 solid #FCEE0A;z-index:40}
@S .tl{left:30px;top:30px;border-left-width:7px;border-top-width:7px}@S .tr{right:30px;top:30px;border-right-width:7px;border-top-width:7px}
@S .bl{left:30px;bottom:44px;border-left-width:7px;border-bottom-width:7px}@S .rb{right:30px;bottom:44px;border-right-width:7px;border-bottom-width:7px}
@S .top{position:absolute;left:84px;right:84px;top:62px;display:flex;justify-content:space-between;align-items:center;font:700 30px 'JetBrains Mono',monospace;letter-spacing:.12em;z-index:30}
@S .tag{background:#FCEE0A;color:#0A0912;padding:6px 26px 6px 16px;clip-path:polygon(0 0,100% 0,calc(100% - 16px) 100%,0 100%);font-weight:800}
@S .ct{color:#12E3F5}@S .ct b{color:#FF2D7A;font-weight:700}
@S .hz{position:absolute;left:0;right:0;bottom:0;height:34px;background:repeating-linear-gradient(-45deg,#FCEE0A 0 26px,#0A0912 26px 52px);z-index:30}
@S .sw{position:absolute;left:84px;bottom:70px;font:800 30px 'JetBrains Mono',monospace;letter-spacing:.22em;color:#FCEE0A;z-index:30}
@S .k{position:absolute;font:700 34px 'JetBrains Mono',monospace;letter-spacing:.08em;color:#12E3F5;z-index:10}
@S .d{position:absolute;font-family:'Oswald',sans-serif;font-weight:700;text-transform:uppercase;line-height:.93;z-index:10;text-wrap:balance}
@S .rgb{text-shadow:-7px 0 #FF2D7A,7px 0 #12E3F5}
@S .y{color:#FCEE0A;text-shadow:-6px 0 rgba(255,45,122,.8),6px 0 rgba(18,227,245,.8)}
@S .d em{font-style:normal;color:#0A0912;background:linear-gradient(#FCEE0A,#FCEE0A) 0 58% / 100% 62% no-repeat;padding:0 16px;margin:0 -4px;-webkit-box-decoration-break:clone;box-decoration-break:clone;text-shadow:none}
@S .ghost{position:absolute;right:40px;top:640px;font:700 520px/1 'Oswald',sans-serif;color:transparent;-webkit-text-stroke:3px rgba(18,227,245,.30);z-index:2}
@S .vert{position:absolute;right:90px;top:272px;writing-mode:vertical-rl;font:700 30px 'JetBrains Mono',monospace;letter-spacing:.34em;color:#FCEE0A;z-index:10}
@S .pn{position:absolute;background:var(--c);clip-path:polygon(0 0,calc(100% - 34px) 0,100% 34px,100% 100%,34px 100%,0 calc(100% - 34px));z-index:10}
@S .pi{position:absolute;inset:5px;background:#14111F;clip-path:polygon(0 0,calc(100% - 30px) 0,100% 30px,100% 100%,30px 100%,0 calc(100% - 30px))}
@S .px{position:absolute;inset:0;display:flex;align-items:center}
@S .lab{position:absolute;font:700 26px 'JetBrains Mono',monospace;letter-spacing:.14em;text-transform:uppercase}
@S .big{font-family:'Oswald',sans-serif;font-weight:700;text-transform:uppercase;line-height:1}
@S .body{font-family:'IBM Plex Sans',sans-serif;font-weight:600;line-height:1.25}
"""


def chrome(i, n):
    sw = "" if i == n - 1 else '<div class="sw">SWIPE ▸▸▸</div>'
    return ('<div class="bg"></div><div class="grid"></div><i class="br tl"></i><i class="br tr"></i><i class="br bl"></i><i class="br rb"></i>'
            f'<div class="top"><span class="tag">@BRAND</span><span class="ct">{i + 1:02d}<b>/</b>{n:02d}</span></div>{sw}<div class="hz"></div><div class="scan"></div>')


def panel(x, y, w, h, color, inner, solid=None):
    bg = f'<div class="pi" style="background:{solid}"></div>' if solid else '<div class="pi"></div>'
    return f'<div class="pn" style="--c:{color};left:{x}px;top:{y}px;width:{w}px;height:{h}px">{bg}<div class="px">{inner}</div></div>'


def slide(kind, d, i, n):
    c = chrome(i, n)
    k = f'<div class="k" style="left:84px;top:196px">// {esc(d.get("kicker", ""))}</div>'
    if kind == "cover":
        lines = d["title"].split("\n")
        h = (len(lines) + 1) // 2
        a, b = "<br>".join(rich(x) for x in lines[:h]), "<br>".join(rich(x) for x in lines[h:])
        return (c + '<div class="ghost">01</div>' + k + f'<div class="d" data-fit="925" data-fith="900" style="left:80px;top:262px;width:920px;font-size:236px;white-space:nowrap">'
                f'<div class="rgb" data-m style="display:block;width:max-content">{a}</div><div class="y" data-m style="display:block;width:max-content">{b}</div></div>'
                f'<div class="vert">{rich(d.get("sub", ""))}</div>')
    if kind == "statement":
        lab = f'<div class="lab" style="position:static;color:#12E3F5;font-size:24px">// {esc(d["note_label"])}</div>' if d.get("note_label") else ""
        return (c + k + f'<div class="d" data-fit data-fith="600" style="left:84px;top:272px;width:912px;font-size:152px;line-height:.99">{rich(d["title"])}</div>'
                + panel(84, 900, 912, 210, "#12E3F5", f'<div style="padding:0 44px">{lab}'
                        f'<div class="body" style="font-size:54px;margin-top:6px">{rich(d.get("note", ""))}</div></div>'))
    if kind == "steps":
        cols = ["#FCEE0A", "#12E3F5", "#FF2D7A"]
        rows = ""
        for j, s in enumerate(d["steps"][:3]):
            rows += panel(84, 596 + j * 208, 912, 178, cols[j], f'<div class="big" style="font-size:132px;color:{cols[j]};width:200px;padding-left:40px">{j + 1:02d}</div>'
                          f'<div class="body" style="font-size:50px;flex:1;padding-right:40px">{rich(s)}</div>')
        return (c + k + f'<div class="d" data-fit data-fith="230" style="left:84px;top:262px;width:912px;font-size:118px">{rich(d["title"])}</div>'
                f'<div class="lab" style="left:84px;top:526px;color:#8C88A0;font-size:32px;letter-spacing:.06em;text-transform:none">{rich(d.get("note", ""))}</div>' + rows)
    if kind == "compare":
        L, R = d["left"], d["right"]
        return (c + k
                + panel(84, 270, 912, 400, "#FF2D7A", f'<div style="padding:0 48px"><div class="lab" style="position:static;color:#FF2D7A">{esc(L["label"])}</div>'
                        f'<div class="big" data-fit data-fith="230" style="font-size:112px;margin-top:14px;color:#8C88A0;text-decoration:line-through;text-decoration-color:#FF2D7A;text-decoration-thickness:8px">{rich(L["text"])}</div></div>')
                + panel(84, 720, 912, 470, "#FCEE0A", f'<div style="padding:0 48px"><div class="lab" style="position:static;color:#0A0912;background:#0A0912;color:#FCEE0A;padding:2px 14px;display:inline-block">{esc(R["label"])}</div>'
                        f'<div class="big" data-fit data-fith="330" style="font-size:132px;margin-top:18px;color:#0A0912;line-height:.98">{rich(R["text"])}</div></div>', solid="#FCEE0A")
                + '<div class="big" style="position:absolute;left:760px;top:604px;z-index:20;font-size:84px;background:#0A0912;color:#12E3F5;padding:6px 26px;border:5px solid #12E3F5;transform:skewX(-10deg)">VS</div>')
    if kind == "cta":
        return (c + k + f'<div class="d rgb" data-fit style="left:80px;top:272px;width:920px;font-size:214px;color:#F3F1E7;white-space:nowrap">{rich(d["title"])}</div>'
                f'<div class="d" style="left:84px;top:516px;font-size:500px;line-height:.9;color:#0A0912;background:#FCEE0A;padding:0 54px 56px;clip-path:polygon(0 0,calc(100% - 50px) 0,100% 50px,100% 100%,50px 100%,0 calc(100% - 50px))">{esc(d.get("pill", "AI"))}</div>'
                + panel(84, 1090, 912, 120, "#12E3F5", f'<div class="body" style="font-size:46px;padding:0 44px">{rich(d.get("sub", ""))}</div>'))
