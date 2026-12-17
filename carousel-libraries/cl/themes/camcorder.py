"""Roman's camcorder: the sequel's found-footage look. Bone paper, a smaller viewfinder frame, grain, scanlines, colour fringing, REC dot."""
from ..core import esc, rich

NAME = "camcorder"
TITLE = "Roman's camcorder"
BLURB = "Sequel found-footage: a smaller viewfinder frame on bone paper, grain, scanlines, colour fringe, REC dot. Headlines in your caption face."
FAMILIES = ["Roboto Serif", "Inter Tight", "JetBrains Mono"]
PALETTE = [("bone", "#E4E8DD"), ("tape", "#181416"), ("light", "#F4F3EC"), ("orange", "#D9541F"), ("teal", "#43CAD4"), ("steel", "#697484")]
DEFS = ('<svg width="0" height="0" style="position:absolute"><filter id="g-cam" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="7" stitchTiles="stitch"/>'
        '<feColorMatrix values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  0 0 0 1.5 -.25"/></filter></svg>')
CSS = """
@S{background:#E4E8DD;color:#F4F3EC;font-family:'Inter Tight',sans-serif}
@S .paper{position:absolute;inset:0;background:radial-gradient(900px 700px at 20% 10%,rgba(255,255,255,.55),transparent 70%)}
@S .lbl{position:absolute;font:700 28px 'JetBrains Mono',monospace;letter-spacing:.16em;color:#697484;text-transform:uppercase}
@S .tape{position:absolute;left:48px;top:104px;width:984px;height:1120px;border-radius:36px;background:#181416;border:12px solid #0d0b0c;overflow:hidden;box-shadow:0 22px 50px rgba(24,20,22,.35),inset 0 0 0 2px rgba(255,255,255,.06)}
@S .fo{position:absolute;inset:0;background:linear-gradient(170deg,#2c2522 0%,#171211 65%,#0f0c0c 100%)}
@S .leak{position:absolute;inset:0;background:radial-gradient(560px 460px at 108% -6%,rgba(255,122,40,.62),transparent 70%),radial-gradient(520px 420px at -8% 108%,rgba(67,202,212,.32),transparent 70%);mix-blend-mode:screen}
@S .gr{position:absolute;inset:0;width:100%;height:100%;opacity:.55;mix-blend-mode:overlay;z-index:30}
@S .ln{position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(0,0,0,.16) 0 2px,transparent 2px 5px);z-index:31}
@S .vg{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 50%,transparent 45%,rgba(0,0,0,.55) 100%);z-index:32}
@S .vf{position:absolute;width:62px;height:62px;border:0 solid rgba(244,243,236,.85);z-index:20}
@S .a{left:34px;top:34px;border-left-width:5px;border-top-width:5px}@S .b{right:34px;top:34px;border-right-width:5px;border-top-width:5px}
@S .c{left:34px;bottom:34px;border-left-width:5px;border-bottom-width:5px}@S .e{right:34px;bottom:34px;border-right-width:5px;border-bottom-width:5px}
@S .osd{position:absolute;font:600 32px 'JetBrains Mono',monospace;letter-spacing:.1em;color:#F4F3EC;text-shadow:2px 0 rgba(217,84,31,.8),-2px 0 rgba(67,202,212,.8);z-index:20}
@S .rec i{display:inline-block;width:24px;height:24px;border-radius:50%;background:#E5361B;margin-right:14px;vertical-align:-2px;box-shadow:0 0 14px rgba(229,54,27,.8)}
@S .bat{display:inline-block;width:52px;height:24px;border:3px solid #F4F3EC;border-radius:5px;margin-right:16px;vertical-align:-3px;position:relative}
@S .bat:before{content:"";position:absolute;left:3px;top:3px;bottom:3px;width:60%;background:#F4F3EC}
@S .h{position:absolute;font-family:'Roboto Serif',serif;font-weight:900;font-stretch:62.5%;text-transform:uppercase;line-height:.92;color:#F4F3EC;text-shadow:3px 0 rgba(217,84,31,.75),-3px 0 rgba(67,202,212,.75);z-index:10;text-wrap:balance}
@S .h em{font-style:normal;color:#E8622B}
@S .o{color:#E8622B}
@S .ta{position:absolute}
@S .t{font-family:'Inter Tight',sans-serif;font-weight:600;line-height:1.2;text-shadow:2px 0 rgba(217,84,31,.55),-2px 0 rgba(67,202,212,.55);z-index:10}
@S .pill{display:inline-block;background:#D9541F;color:#F4F3EC;border-radius:18px;padding:6px 26px 10px;font-weight:700;text-shadow:none}
@S .row{position:absolute;left:70px;right:70px;display:flex;align-items:center;gap:34px;padding-bottom:26px;border-bottom:2px solid rgba(244,243,236,.22);z-index:10}
@S .num{font:700 40px 'JetBrains Mono',monospace;color:#181416;background:#E8622B;padding:12px 18px;border-radius:12px;flex:none}
"""


def slide(kind, d, i, n):
    chrome = ('<div class="paper"></div>'
              '<div class="lbl" style="left:60px;top:46px">@BRAND · tape</div>' + ("" if i == n - 1 else '<div class="lbl" style="right:60px;top:46px">swipe ▸</div>')
              + '<div class="tape"><div class="fo"></div><div class="leak"></div>')
    osd = ('<i class="vf a"></i><i class="vf b"></i><i class="vf c"></i><i class="vf e"></i>'
           '<div class="osd rec" style="left:84px;top:78px"><i></i>REC</div><div class="osd" style="right:84px;top:78px"><span class="bat"></span>SP</div>'
           f'<div class="osd" style="left:84px;bottom:76px;font-size:28px">@BRAND</div><div class="osd" style="right:84px;bottom:76px;font-size:28px">{i + 1:02d}/{n:02d}</div>'
           '<svg class="gr"><rect width="100%" height="100%" filter="url(#g-cam)"/></svg><div class="ln"></div><div class="vg"></div></div>')
    k = f'<div class="osd" style="left:84px;top:150px;font-size:30px;color:#E8622B;text-shadow:none">▸ {esc(d.get("kicker", "")).upper()}</div>'
    if kind == "cover":
        lines = d["title"].split("\n")
        h = (len(lines) + 1) // 2
        a, b = "<br>".join(esc(x) for x in lines[:h]), "<br>".join(esc(x) for x in lines[h:])
        body = (k + '<div class="h" data-fit="990" style="left:84px;top:208px;font-size:184px;white-space:nowrap">'
                f'<div data-m style="display:block;width:max-content">{a}</div>'
                f'<div data-m style="display:block;width:max-content;color:#E8622B;margin-top:.03em">{b}</div></div>'
                f'<div class="t ta" style="left:84px;bottom:136px;font-size:40px;color:#F4F3EC">▶ {rich(d.get("sub", ""))}</div>')
    elif kind == "statement":
        body = (k + f'<div class="h" data-fit data-fith="372" style="left:84px;top:224px;width:860px;font-size:118px">{rich(d["title"])}</div>'
                f'<div class="t ta" style="left:84px;top:612px;font-size:54px"><span class="pill">{rich(d.get("note", ""))}</span></div>')
    elif kind == "steps":
        rows = "".join(f'<div class="row" style="top:{512 + j * 182}px"><span class="num">{j + 1:02d}</span><span class="t" data-fit data-fith="72" style="font-size:56px;text-shadow:2px 0 rgba(217,84,31,.55),-2px 0 rgba(67,202,212,.55)">{rich(s)}</span></div>'
                       for j, s in enumerate(d["steps"][:3]))
        body = (k + f'<div class="h" data-fit data-fith="205" style="left:84px;top:208px;width:840px;font-size:104px">{rich(d["title"])}</div>'
                f'<div class="t ta" style="left:84px;top:428px;font-size:34px;opacity:.7;font-weight:500">{rich(d.get("note", ""))}</div>' + rows)
    elif kind == "compare":
        L, R = d["left"], d["right"]
        body = (k + '<div style="position:absolute;left:70px;right:70px;top:236px;height:318px;border:3px dashed rgba(244,243,236,.35);border-radius:20px;filter:grayscale(1) contrast(.9);opacity:.75;z-index:10">'
                f'<div class="osd" style="left:28px;top:20px;font-size:28px">■ STBY · {esc(L["label"]).upper()}</div>'
                f'<div class="h" data-fit data-fith="218" style="left:28px;top:80px;width:800px;font-size:88px;text-shadow:none;color:#c9c9c4;text-decoration:line-through;text-decoration-thickness:7px">{rich(L["text"])}</div></div>'
                '<div style="position:absolute;left:70px;right:70px;top:590px;height:372px;border:4px solid #E8622B;border-radius:20px;background:rgba(217,84,31,.14);z-index:10">'
                f'<div class="osd" style="left:28px;top:20px;font-size:28px;color:#E8622B">▶ PLAY · {esc(R["label"]).upper()}</div>'
                f'<div class="h" data-fit data-fith="272" style="left:28px;top:80px;width:830px;font-size:96px">{rich(R["text"])}</div></div>')
    else:
        body = (k + f'<div class="h" style="left:84px;top:230px;font-size:158px">{rich(d["title"])}</div>'
                f'<div class="h" style="left:84px;top:430px;font-size:380px;background:#D9541F;color:#F4F3EC;padding:0 56px 22px;border-radius:70px;text-shadow:none;line-height:.95">{rich(d.get("pill", "AI"))}</div>'
                f'<div class="t ta" style="left:84px;bottom:150px;font-size:50px;max-width:820px">{rich(d.get("sub", ""))}</div>')
    return chrome + body + osd
