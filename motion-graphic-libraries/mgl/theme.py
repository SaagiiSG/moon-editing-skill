"""Look shared by every component: CSS, background arcs, selection handles, cursor, the card frame, label boxes.

Coordinates: canvas 1080x1920. Card slot (90,270) 900x650; speaker frame (90,1150) 900x600; captions top 990.
Palette (the "studio" look): Cloud, Graphite, Signal Violet, Lilac, Mist, Mint.
"""
CSS = """
@font-face{font-family:'Inter';src:url(assets/fonts/inter-cyrillic-ext.woff2) format('woff2');font-weight:100 900;unicode-range:U+0460-052F,U+1C80-1C8A,U+20B4,U+2DE0-2DFF,U+A640-A69F,U+FE2E-FE2F}
@font-face{font-family:'Inter';src:url(assets/fonts/inter-cyrillic.woff2) format('woff2');font-weight:100 900;unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}
@font-face{font-family:'Inter';src:url(assets/fonts/inter-latin.woff2) format('woff2');font-weight:100 900;unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
:root{--graphite:#15171C;--slate:#4B5262;--mist:#E4E7EE;--cloud:#F5F6F8;--white:#fff;--violet:#5440F0;--lilac:#DDD8FF;--mint:#3FD9B2}
*{box-sizing:border-box}
html,body{margin:0;width:1080px;height:1920px;overflow:hidden;background:#F5F6F8}
body{font-family:'Inter',sans-serif;color:var(--graphite)}
#reel{position:relative;width:1080px;height:1920px;overflow:hidden;background:var(--cloud)}
#paper{position:absolute;inset:0;background-image:linear-gradient(rgba(21,23,28,.055) 2px,transparent 2px),linear-gradient(90deg,rgba(21,23,28,.055) 2px,transparent 2px);background-size:72px 72px;background-position:-6px -6px}
#arcs{position:absolute;inset:0}
#hook{position:absolute;left:0;right:0;top:104px;text-align:center;z-index:3}
#hook .l1{font-weight:800;font-size:84px;line-height:1.05;letter-spacing:-.025em}
#hook .l2{display:inline-block;margin-top:8px;font-weight:800;font-size:72px;line-height:1.1;letter-spacing:-.02em;color:#fff;background:var(--violet);padding:6px 30px 12px;border-radius:20px}
.card{position:absolute;left:90px;top:270px;width:900px;height:650px;background:#fff;border:2px solid var(--mist);border-radius:30px;box-shadow:0 30px 70px rgba(21,23,28,.12),0 4px 12px rgba(21,23,28,.06);overflow:hidden}
/*CARDZ*/
.card .bar{height:64px;border-bottom:2px solid var(--mist);display:flex;align-items:center;padding:0 26px;gap:12px}
.card .bar i{width:15px;height:15px;border-radius:50%;background:#D3D8E3}
.card .bar b{margin-left:14px;font-weight:600;font-size:21px;letter-spacing:.09em;text-transform:uppercase;color:var(--slate)}
.card .bar em{margin-left:auto;font-style:normal;font-weight:700;font-size:18px;letter-spacing:.1em;color:var(--violet);background:var(--lilac);padding:5px 12px;border-radius:8px}
.card.dark{background:var(--graphite);border-color:#2B2F3A}
.card.dark .bar{border-color:#2B2F3A}.card.dark .bar i{background:#3A3F4C}.card.dark .bar b{color:#9AA1B2}
.card svg{display:block}
.cap{position:absolute;left:0;right:0;top:990px;text-align:center;font-weight:800;line-height:1.1;letter-spacing:-.025em;white-space:nowrap;z-index:7}
.cap.end{top:1600px;color:#fff;text-shadow:0 4px 28px rgba(21,23,28,.55)}
.pill{display:inline-block;color:#fff;background:var(--violet);padding:2px 26px 10px;border-radius:20px;margin:0 4px;font-weight:800}
#spk-frame{position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:hidden;z-index:4;background:#15171C;transform-origin:90px 1150px;clip-path:inset(1150px 90px 170px 90px)}
#spk-push{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0}
#spk{width:1080px;height:1920px;display:block}
#sel{position:absolute;left:90px;top:1150px;width:900px;height:600px;outline:4px solid var(--violet);z-index:5;pointer-events:none;transform-origin:0 0}
.hd{position:absolute;width:22px;height:22px;background:#fff;border:4px solid var(--violet);border-radius:3px}
#cur{position:absolute;left:0;top:0;width:56px;height:56px;z-index:9;pointer-events:none}
#grad{position:absolute;inset:0;z-index:6;opacity:0;background:linear-gradient(180deg,rgba(21,23,28,0) 55%,rgba(21,23,28,.55) 100%);pointer-events:none}
#cta{position:absolute;left:0;right:0;top:1230px;text-align:center;z-index:8;color:#fff;font-weight:800;text-shadow:0 4px 28px rgba(21,23,28,.55)}
#cta .a{font-size:84px;letter-spacing:-.02em;line-height:1}
#cta .b{display:inline-block;margin-top:14px;font-size:124px;line-height:1;background:var(--violet);padding:4px 40px 16px;border-radius:26px;text-shadow:none}
.t-line{font-weight:800;color:#F5F6F8;letter-spacing:-.02em}
#t-pill{display:inline-block}
.caret{display:inline-block;width:7px;background:var(--mint);margin-left:10px}
"""

ARCS = ('<svg id="arcs" width="1080" height="1920" viewBox="0 0 1080 1920" fill="none" stroke="rgba(21,23,28,.05)" stroke-width="3">'
        '<circle cx="1040" cy="260" r="470"/><circle cx="1040" cy="260" r="330"/><circle cx="40" cy="1500" r="520"/>'
        '<circle cx="40" cy="1500" r="360"/></svg>')

CURSOR = ('<svg id="cur" viewBox="0 0 24 24"><path d="M3 2l17 8.2-7.2 2.2-2.6 7.6z" fill="#15171C" stroke="#fff" '
          'stroke-width="1.6" stroke-linejoin="round"/></svg>')


def handles():
    pts = [(0, 0), (450, 0), (900, 0), (0, 300), (900, 300), (0, 600), (450, 600), (900, 600)]
    return "".join(f'<div class="hd" style="left:{x - 11}px;top:{y - 11}px"></div>' for x, y in pts)


def annot(aid, x, y, w, text, tx, ty, strong=False):
    """Label box (x,y) with a leader line to (tx,ty). Box width follows the text so white text never leaves its box."""
    h = 52
    fs = 26 if len(text) <= 20 else 22
    w = max(w, int(len(text) * fs * 0.575) + 44)
    bg, fg, bd = ("#5440F0", "#fff", "#5440F0") if strong else ("#fff", "#15171C", "#E4E7EE")
    cx, cy = x + w / 2, y + h / 2
    return (f'<g id="{aid}"><line x1="{cx}" y1="{cy}" x2="{tx}" y2="{ty}" stroke="#15171C" stroke-width="2.5"/>'
            f'<circle cx="{tx}" cy="{ty}" r="6" fill="#15171C"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{bg}" stroke="{bd}" stroke-width="2.5"/>'
            f'<text x="{cx}" y="{cy + 9}" text-anchor="middle" font-family="Inter" font-weight="700" font-size="{fs}" fill="{fg}">{text}</text></g>')


def card(cid, title, body, tag="ILLUSTRATIVE", dark=False, extra="", cls=""):
    em = f"<em>{tag}</em>" if tag else ""
    cls = "card clip" + (" dark" if dark else "") + (f" {cls}" if cls else "")
    return (f'<div id="{cid}" class="{cls}" {extra}><div class="bar"><i></i><i></i><i></i><b>{title}</b>{em}</div>{body}</div>')

