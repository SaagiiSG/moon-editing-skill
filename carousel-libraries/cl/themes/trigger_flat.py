"""Trigger flat: poster slabs. Flat orange, teal and cream with charcoal, halftone dots, speed lines, tilted blocks."""
import math

from ..core import esc, rich

NAME = "trigger_flat"
TITLE = "Trigger flat"
BLURB = "Studio-poster energy: flat orange, teal and cream slabs, halftone dots, speed lines, tilted blocks. Colours sampled from the trailer stills."
FAMILIES = ["Oswald", "IBM Plex Sans", "JetBrains Mono"]
PALETTE = [("orange", "#D9541F"), ("cream", "#F4F3EC"), ("charcoal", "#181416"), ("teal", "#43CAD4"), ("pink", "#F2D3C2"), ("rust", "#7F322A")]


def star(cx, cy, r1, r2, pts):
    out = []
    for k in range(pts * 2):
        r = r1 if k % 2 == 0 else r2
        a = math.pi * k / pts - math.pi / 2
        out.append(f"{cx + r * math.cos(a):.1f}px {cy + r * math.sin(a):.1f}px")
    return "polygon(" + ",".join(out) + ")"


CSS = """
@S{background:#D9541F;color:#181416;font-family:'IBM Plex Sans',sans-serif}
@S .rays{position:absolute;inset:-200px;background:repeating-conic-gradient(from 0deg at 100% 100%,rgba(244,243,236,.13) 0 3deg,transparent 3deg 8deg)}
@S .dots{position:absolute;background-image:radial-gradient(circle,#181416 34%,transparent 36%);background-size:26px 26px;opacity:.9}
@S .bar{position:absolute;left:0;right:0;top:0;height:136px;display:flex;justify-content:space-between;align-items:center;padding:0 64px;font:800 28px 'JetBrains Mono',monospace;letter-spacing:.14em;z-index:40}
@S .bar b{background:#181416;color:#F4F3EC;padding:6px 20px;font-weight:800}
@S .foot{position:absolute;left:64px;right:64px;bottom:50px;display:flex;justify-content:space-between;font:800 28px 'JetBrains Mono',monospace;letter-spacing:.14em;z-index:40}
@S .D{position:absolute;font-family:'Oswald',sans-serif;font-weight:700;text-transform:uppercase;line-height:.92;z-index:10;text-wrap:balance}
@S .D em{font-style:normal;display:inline-block;background:#D9541F;color:#F4F3EC;padding:0 18px 4px;transform:rotate(-2.5deg)}
@S .slab{position:absolute;z-index:10}
@S .tx{font-family:'IBM Plex Sans',sans-serif;font-weight:700;line-height:1.2}
@S .kick{position:absolute;font:800 32px 'JetBrains Mono',monospace;letter-spacing:.1em;text-transform:uppercase;z-index:20}
"""


def bar(i, n, fg="#181416"):
    return f'<div class="bar" style="color:{fg}"><b>@BRAND</b><span>{i + 1:02d} / {n:02d}</span></div>'


def foot(i, n, fg="#181416"):
    return "" if i == n - 1 else f'<div class="foot" style="color:{fg}"><span>SWIPE</span><span>▶▶▶</span></div>'


def slide(kind, d, i, n):
    kk = esc(d.get("kicker", ""))
    if kind == "cover":
        lines = d["title"].split("\n")
        h = (len(lines) + 1) // 2
        a, b = "<br>".join(esc(x) for x in lines[:h]), "<br>".join(esc(x) for x in lines[h:])
        return ('<div class="rays"></div><div class="dots" style="right:-210px;top:120px;width:520px;height:520px;border-radius:50%;background-color:#43CAD4;'
                'background-image:radial-gradient(circle,#181416 34%,transparent 36%);-webkit-mask-image:radial-gradient(circle at 30% 70%,#000 20%,transparent 75%)" data-bleed></div>'
                + bar(i, n)
                + f'<div class="kick" style="left:64px;top:146px;background:#181416;color:#F4F3EC;padding:6px 20px">{kk}</div>'
                + '<div data-fit="1030" style="position:absolute;left:0;top:228px;width:1080px;height:0;font-size:268px;white-space:nowrap">'
                f'<div class="D" data-m style="left:60px;top:0;color:#F4F3EC;z-index:12">{a}</div>'
                f'<div class="slab" style="left:-30px;top:{.92 * h + .09:.3f}em;width:1130px;height:{.92 * (len(lines) - h) + .26:.3f}em;background:#181416;transform:rotate(-3.5deg);transform-origin:0 0" data-bleed></div>'
                f'<div class="D" data-m style="left:60px;top:{.92 * h + .224:.3f}em;color:#F4F3EC;transform:rotate(-3.5deg);transform-origin:0 0">{b}</div></div>'
                + foot(i, n))
    if kind == "statement":
        return ('<div style="position:absolute;inset:0;background:#F4F3EC"></div>'
                '<div class="slab" style="right:0;top:0;width:430px;height:430px;background:#D9541F;clip-path:polygon(100% 0,0 0,100% 100%)" data-bleed></div>'
                '<div class="slab" style="left:0;bottom:0;width:1080px;height:230px;background:#43CAD4;clip-path:polygon(0 38%,100% 0,100% 100%,0 100%)" data-bleed></div>'
                '<div class="dots" style="left:0;bottom:0;width:420px;height:230px;opacity:.5;-webkit-mask-image:linear-gradient(90deg,#000,transparent)" data-bleed></div>'
                + bar(i, n) + f'<div class="kick" style="left:64px;top:146px;color:#D9541F">{kk}</div>'
                + f'<div class="D" data-fit data-fith="745" style="left:64px;top:222px;width:940px;font-size:176px;color:#181416">{rich(d["title"])}</div>'
                f'<div class="slab tx" style="left:64px;top:1000px;background:#181416;color:#F4F3EC;font-size:56px;padding:26px 44px 30px;border-radius:0 40px 0 40px;transform:rotate(-1.5deg)">{rich(d.get("note", ""))}</div>'
                + foot(i, n))
    if kind == "steps":
        cols = [("#F4F3EC", "#181416", "#D9541F"), ("#181416", "#F4F3EC", "#43CAD4"), ("#D9541F", "#F4F3EC", "#181416")]
        sl = ""
        for j, s in enumerate(d["steps"][:3]):
            bg, fg, nc = cols[j]
            sl += (f'<div class="slab" style="left:{64 + j * 36}px;top:{568 + j * 220}px;width:{880 - j * 36}px;height:200px;background:{bg};transform:rotate({(-1.2, 1, -1.2)[j]}deg);'
                   f'display:flex;align-items:center;gap:30px;padding:0 40px;box-shadow:12px 12px 0 #181416">'
                   f'<span style="font:700 150px/1 Oswald;color:{nc}">{j + 1}</span><span class="tx" style="font-size:50px;color:{fg}">{rich(s)}</span></div>')
        return ('<div style="position:absolute;inset:0;background:#43CAD4"></div><div class="dots" style="right:-40px;top:110px;width:460px;height:400px;opacity:.28" data-bleed></div>'
                + bar(i, n) + f'<div class="kick" style="left:64px;top:146px;color:#181416">{kk}</div>'
                + f'<div class="D" data-fit data-fith="262" style="left:64px;top:214px;width:940px;font-size:140px;color:#181416">{rich(d["title"])}</div>'
                f'<div class="kick" style="left:64px;top:488px;font-size:32px;color:#181416;opacity:.8;text-transform:none;letter-spacing:.02em">{rich(d.get("note", ""))}</div>' + sl + foot(i, n))
    if kind == "compare":
        L, R = d["left"], d["right"]
        return ('<div style="position:absolute;inset:0;background:#181416"></div>'
                '<div class="slab" style="inset:0;background:#D9541F;clip-path:polygon(100% 0,100% 100%,0 100%,0 62%);overflow:hidden" data-bleed><div class="rays"></div></div>'
                + bar(i, n, "#F4F3EC")
                + f'<div class="kick" style="left:64px;top:146px;color:#43CAD4">{kk}</div>'
                + f'<div class="kick" style="left:64px;top:232px;color:#D9541F;font-size:36px">{esc(L["label"])}</div>'
                f'<div class="D" data-fit data-fith="300" style="left:64px;top:282px;width:700px;font-size:128px;padding:14px 30px 22px;background:#181416;color:#A8A3AD;text-decoration:line-through;text-decoration-color:#D9541F;text-decoration-thickness:10px">{rich(L["text"])}</div>'
                f'<div class="kick" style="right:64px;top:716px;font-size:36px;color:#181416;text-align:right">{esc(R["label"])}</div>'
                f'<div class="D" data-fit data-fith="470" style="right:64px;top:774px;width:800px;font-size:156px;color:#F4F3EC;text-align:right">{rich(R["text"])}</div>'
                '<div style="position:absolute;left:64px;top:598px;width:200px;height:200px;border-radius:50%;background:#43CAD4;border:10px solid #181416;display:flex;align-items:center;justify-content:center;font:700 92px Oswald;color:#181416;z-index:30;transform:rotate(-8deg)">VS</div>'
                + foot(i, n, "#F4F3EC"))
    return ('<div class="rays"></div>' + bar(i, n)
            + f'<div class="kick" style="left:64px;top:146px;background:#181416;color:#F4F3EC;padding:6px 20px">{kk}</div>'
            + f'<div class="D" style="left:60px;top:236px;font-size:236px;color:#F4F3EC">{rich(d["title"])}</div>'
            f'<div style="position:absolute;left:150px;top:490px;width:780px;height:640px;background:#43CAD4;clip-path:{star(390, 320, 320, 252, 14)};z-index:9"></div>'
            f'<div class="D" style="left:150px;top:490px;width:780px;height:640px;display:flex;align-items:center;justify-content:center;font-size:470px;color:#181416;z-index:12">{rich(d.get("pill", "AI"))}</div>'
            f'<div class="slab tx" style="left:64px;top:1170px;background:#181416;color:#F4F3EC;font-size:48px;padding:16px 40px 20px;border-radius:0 34px 0 34px">{rich(d.get("sub", ""))}</div>')
