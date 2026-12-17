"""Netrunner: HUD schematic. Deep blue-black, cyan linework, red alerts, grid, reticle, terminal windows, barcode footer."""
from ..core import esc, rich

NAME = "netrunner"
TITLE = "Netrunner"
BLURB = "Interface schematic: cyan linework on blue-black, grid and ruler ticks, targeting reticle, red alert tags, terminal windows."
FAMILIES = ["Tektur", "JetBrains Mono", "IBM Plex Sans"]
PALETTE = [("void", "#060A12"), ("cyan", "#3DE6F5"), ("white", "#E8F7FA"), ("dim", "#5E7C86"), ("red", "#FF3B4E"), ("deep", "#0C1624")]
CSS = """
@S{background:#060A12;color:#E8F7FA;font-family:'IBM Plex Sans',sans-serif}
@S .g{position:absolute;inset:0;background-image:linear-gradient(rgba(61,230,245,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(61,230,245,.07) 1px,transparent 1px);background-size:60px 60px;background-position:0 30px}
@S .gl{position:absolute;inset:0;background:radial-gradient(760px 620px at 100% 0%,rgba(61,230,245,.16),transparent 62%),radial-gradient(700px 600px at 0% 100%,rgba(255,59,78,.13),transparent 62%)}
@S .ruler{position:absolute;left:28px;top:150px;bottom:150px;width:26px;background:repeating-linear-gradient(0deg,rgba(61,230,245,.55) 0 2px,transparent 2px 30px),repeating-linear-gradient(0deg,rgba(61,230,245,.3) 0 2px,transparent 2px 6px);-webkit-mask-image:linear-gradient(90deg,#000 0 100%);background-size:26px 100%,12px 100%;background-repeat:no-repeat}
@S .hd{position:absolute;left:84px;right:84px;top:58px;display:flex;justify-content:space-between;align-items:center;font:700 28px 'JetBrains Mono',monospace;letter-spacing:.12em;color:#3DE6F5;z-index:30}
@S .seg{display:flex;gap:8px}@S .seg i{display:block;width:62px;height:10px;background:rgba(61,230,245,.22)}@S .seg i.on{background:#3DE6F5;box-shadow:0 0 14px rgba(61,230,245,.8)}
@S .ft{position:absolute;left:84px;right:84px;bottom:54px;display:flex;justify-content:space-between;align-items:flex-end;font:700 26px 'JetBrains Mono',monospace;letter-spacing:.14em;color:#5E7C86;z-index:30}
@S .bc{width:300px;height:46px;background:repeating-linear-gradient(90deg,#3DE6F5 0 3px,transparent 3px 7px,#3DE6F5 7px 8px,transparent 8px 14px,#3DE6F5 14px 19px,transparent 19px 22px);opacity:.75}
@S .fr{position:absolute;left:60px;right:60px;top:112px;bottom:130px;border:2px solid rgba(61,230,245,.45);clip-path:polygon(0 0,calc(100% - 46px) 0,100% 46px,100% 100%,46px 100%,0 calc(100% - 46px));z-index:5}
@S .T{position:absolute;font-family:'Tektur',sans-serif;font-weight:700;text-transform:uppercase;line-height:.96;z-index:10;text-wrap:balance;letter-spacing:.01em}
@S .T em{font-style:normal;display:inline-block;line-height:.95;color:#FF3B4E;border:3px solid #FF3B4E;padding:0 12px;margin:0 2px;text-shadow:none;-webkit-box-decoration-break:clone;box-decoration-break:clone}
@S .m{font-family:'JetBrains Mono',monospace;font-weight:700;letter-spacing:.1em;text-transform:uppercase;position:absolute;z-index:10}
@S .tag{position:absolute;z-index:12;font:800 26px 'JetBrains Mono',monospace;letter-spacing:.12em;padding:5px 16px;background:#FF3B4E;color:#060A12}
@S .win{position:absolute;left:84px;right:84px;border:2px solid #3DE6F5;background:rgba(12,22,36,.88);z-index:10}
@S .win .tb{height:52px;border-bottom:2px solid #3DE6F5;display:flex;align-items:center;gap:10px;padding:0 20px;font:700 24px 'JetBrains Mono',monospace;letter-spacing:.1em;color:#3DE6F5}
@S .win .tb i{width:14px;height:14px;border-radius:50%;border:2px solid #3DE6F5}
@S .tx{font-family:'IBM Plex Sans',sans-serif;font-weight:600;line-height:1.2}
@S .cur{display:inline-block;width:.5em;height:.9em;background:#3DE6F5;vertical-align:-.08em;margin-left:10px;box-shadow:0 0 18px rgba(61,230,245,.9)}
"""

_RET = ('<svg style="position:absolute;z-index:3;left:%dpx;top:%dpx" data-bleed width="%d" height="%d" viewBox="-200 -200 400 400" fill="none" stroke="#3DE6F5" stroke-width="2" opacity="%s">'
       '<circle r="190"/><circle r="140" stroke-dasharray="6 10"/><circle r="70"/><path d="M-200 0H-90M90 0H200M0 -200V-90M0 90V200" stroke-width="3"/>'
       '<path d="M-190 -190l24 0 0 24M190 -190l-24 0 0 24M-190 190l24 0 0 -24M190 190l-24 0 0 -24" stroke-width="3"/><circle r="6" fill="#FF3B4E" stroke="none"/></svg>')


def ret(x, y, size, op):
    return _RET % (x, y, size, size, op)


def chrome(i, n):
    seg = "".join(f'<i class="{"on" if k <= i else ""}"></i>' for k in range(n))
    ft = "" if i == n - 1 else "SWIPE >>"
    return ('<div class="g"></div><div class="gl"></div><div class="ruler"></div><div class="fr"></div>'
            f'<div class="hd"><span>// @BRAND_SNAKE</span><span class="seg">{seg}</span><span>{i + 1:02d}/{n:02d}</span></div>'
            f'<div class="ft"><div class="bc"></div><span>{ft}</span></div>')


def slide(kind, d, i, n):
    c = chrome(i, n)
    kk = esc(d.get("kicker", "")).upper()
    if kind == "cover":
        lines = d["title"].split("\n")
        h = (len(lines) + 1) // 2
        a, b = "<br>".join(esc(x) for x in lines[:h]), "<br>".join(esc(x) for x in lines[h:])
        return (c + ret(300, 380, 900, ".55")
                + f'<div class="m" style="left:96px;top:176px;font-size:30px;color:#3DE6F5">[ {kk} ]</div>'
                '<div class="T" data-fit="1000" style="left:92px;top:240px;font-size:206px;white-space:nowrap">'
                f'<div data-m style="display:block;width:max-content;color:#3DE6F5;text-shadow:0 0 28px rgba(61,230,245,.55)">{a}</div>'
                f'<div data-m style="display:block;width:max-content;color:#E8F7FA;margin-top:14px">{b}</div></div>'
                f'<div class="tag" style="left:96px;top:1086px">{esc(d.get("sub", "")).upper()}</div>')
    if kind == "statement":
        tag = f'<div class="tag" style="right:96px;top:170px">{esc(d["tag"]).upper()}</div>' if d.get("tag") else ""
        return (c + f'<div class="m" style="left:96px;top:176px;font-size:30px;color:#3DE6F5">[ {kk} ]</div>{tag}'
                '<div style="position:absolute;left:96px;top:262px;width:10px;height:560px;background:#3DE6F5;box-shadow:0 0 18px rgba(61,230,245,.8);z-index:10"></div>'
                f'<div class="T" data-fit data-fith="610" style="left:140px;top:262px;width:860px;font-size:136px;color:#E8F7FA">{rich(d["title"])}</div>'
                f'<div class="win" style="top:900px"><div class="tb"><i></i><i></i><i></i><span style="margin-left:12px">{esc(d.get("note_label") or "note.txt")}</span></div>'
                f'<div class="tx" style="font-size:52px;padding:32px 36px 40px;color:#E8F7FA"><span style="color:#3DE6F5">&gt;</span> {rich(d.get("note", ""))}<span class="cur"></span></div></div>')
    if kind == "steps":
        nodes = ""
        for j, s in enumerate(d["steps"][:3]):
            y = 560 + j * 244
            nodes += (f'<div style="position:absolute;left:104px;top:{y}px;width:132px;height:132px;border:3px solid #3DE6F5;clip-path:polygon(24px 0,100% 0,100% calc(100% - 24px),calc(100% - 24px) 100%,0 100%,0 24px);'
                      f'background:rgba(61,230,245,.10);display:flex;align-items:center;justify-content:center;font:700 70px Tektur;color:#3DE6F5;z-index:10">{j + 1}</div>'
                      f'<div class="m" style="left:274px;top:{y + 2}px;font-size:26px;color:#5E7C86">STEP_{j + 1:02d}</div>'
                      f'<div class="tx" style="position:absolute;left:274px;top:{y + 40}px;width:700px;font-size:50px;z-index:10">{rich(s)}</div>')
            if j < 2:
                nodes += f'<svg style="position:absolute;left:156px;top:{y + 132}px;z-index:9" width="28" height="112" viewBox="0 0 28 112" fill="none" stroke="#3DE6F5" stroke-width="3"><path d="M14 0V98" stroke-dasharray="7 8"/><path d="M4 88l10 14 10-14"/></svg>'
        return (c + f'<div class="m" style="left:96px;top:176px;font-size:30px;color:#3DE6F5">[ {kk} ]</div>'
                f'<div class="T" data-fit data-fith="215" style="left:92px;top:236px;width:900px;font-size:110px;color:#E8F7FA">{rich(d["title"])}</div>'
                f'<div class="m" style="left:96px;top:468px;font-size:28px;color:#5E7C86;text-transform:none;letter-spacing:.04em">{rich(d.get("note", ""))}</div>' + nodes)
    if kind == "compare":
        L, R = d["left"], d["right"]
        return (c + f'<div class="m" style="left:96px;top:176px;font-size:30px;color:#3DE6F5">[ {kk} ]</div>'
                '<div class="win" style="top:250px;height:400px;border-color:#FF3B4E"><div class="tb" style="border-color:#FF3B4E;color:#FF3B4E"><i style="border-color:#FF3B4E"></i><i style="border-color:#FF3B4E"></i><i style="border-color:#FF3B4E"></i>'
                f'<span style="margin-left:12px">{esc(L["label"]).upper()}</span></div><div class="T" data-fit data-fith="340" style="position:static;padding:40px 40px;font-size:100px;color:#7C6A70;text-decoration:line-through;text-decoration-color:#FF3B4E;text-decoration-thickness:7px">{rich(L["text"])}</div></div>'
                '<svg style="position:absolute;left:480px;top:662px;z-index:12" width="120" height="70" viewBox="0 0 120 70" fill="none" stroke="#3DE6F5" stroke-width="5"><path d="M60 0V50M30 28l30 30 30-30"/></svg>'
                '<div class="win" style="top:750px;height:420px;box-shadow:0 0 40px rgba(61,230,245,.25)"><div class="tb"><i></i><i></i><i></i>'
                f'<span style="margin-left:12px">{esc(R["label"]).upper()}</span></div><div class="T" data-fit data-fith="355" style="position:static;padding:36px 40px;font-size:112px;color:#E8F7FA">{rich(R["text"])}</div></div>')
    return (c + f'<div class="m" style="left:96px;top:176px;font-size:30px;color:#3DE6F5">[ {kk} ]</div>'
            + ret(560, 760, 520, ".45")
            + f'<div class="T" style="left:92px;top:300px;font-size:150px;color:#3DE6F5;text-shadow:0 0 26px rgba(61,230,245,.5)"><span style="color:#5E7C86">&gt;</span> {rich(d["title"])}</div>'
            f'<div class="T" style="left:92px;top:470px;font-size:480px;color:#E8F7FA;line-height:1">{rich(d.get("pill", "AI"))}<span class="cur" style="width:.28em;height:.62em;vertical-align:0;margin-left:26px"></span></div>'
            f'<div class="win" style="top:1030px"><div class="tx" style="font-size:46px;padding:28px 36px"><span style="color:#3DE6F5">&gt;</span> {rich(d.get("sub", ""))}</div></div>')
