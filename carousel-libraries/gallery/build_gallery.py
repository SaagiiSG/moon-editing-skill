#!/usr/bin/env python3
"""Builds gallery/site/: one page, five looks, the same five sample slides in each (rendered PNG -> WebP, so what you see is what gets exported).
   python3 carousel-libraries/gallery/build_gallery.py        (needs Playwright: NODE_PATH=$(npm root -g))"""
import html
import json
import os
import subprocess
import sys
from pathlib import Path

LIB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LIB))
from PIL import Image  # noqa: E402

from cl import core  # noqa: E402

SITE = LIB / "gallery/site"
spec = core.load_spec(LIB / "specs/sample.json")
env = dict(os.environ)
env.setdefault("NODE_PATH", subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())

cards = []
for name in core.THEMES:
    th = core.theme(name)
    out = LIB / "out" / spec["title"]
    core.build_theme(spec, name, out)
    subprocess.run(["node", str(LIB / "render.cjs"), str(out / name)], check=True, env=env, capture_output=True)
    (SITE / name).mkdir(parents=True, exist_ok=True)
    for k in range(len(spec["slides"])):
        Image.open(out / name / f"slide-{k + 1:02d}.png").convert("RGB").resize((720, 900), Image.LANCZOS).save(SITE / name / f"s{k + 1}.webp", quality=88, method=6)
    ok, bad = core.mongolian(th)
    def fg(h):
        r, g, b = (int(h[k:k + 2], 16) for k in (1, 3, 5))
        return "#111" if (0.2126 * r + 0.7152 * g + 0.0722 * b) > 140 else "#fff"
    sw = "".join(f'<span class="sw" style="background:{h};color:{fg(h)}" title="{html.escape(n)} {h}"><b>{h}</b></span>' for n, h in th.PALETTE)
    fam = " · ".join(html.escape(f) for f in th.FAMILIES)
    badge = '<span class="ok">Mongolian Ө Ү ok</span>' if ok else f'<span class="no">no Ө Ү: {html.escape(", ".join(bad))}</span>'
    imgs = "".join(f'<button class="sl" data-t="{name}" data-k="{k}"><img src="{name}/s{k + 1}.webp" alt="{html.escape(th.TITLE)} slide {k + 1}" width="360" height="450" loading="lazy"></button>' for k in range(len(spec["slides"])))
    cards.append(f'<section class="look" id="{name}"><header><div><h2>{html.escape(th.TITLE)}</h2><p>{html.escape(th.BLURB)}</p></div>'
                 f'<div class="meta"><div class="sws">{sw}</div><div class="fam">{fam} {badge}</div></div></header><div class="row">{imgs}</div></section>')

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Edgerunners carousels</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Oswald:wght@600;700&family=JetBrains+Mono:wght@500;700&family=IBM+Plex+Sans:wght@400;600&display=swap">
<style>
:root{{--bg:#0d0c12;--panel:#15141c;--line:#272534;--ink:#f1eff5;--muted:#9a96ab;--hot:#fcee0a;--cy:#12e3f5;--mg:#ff2d7a;--ok:#1fa67a;--no:#d6542a}}
*{{box-sizing:border-box;margin:0}}html{{background:var(--bg);color-scheme:dark}}
body{{background:var(--bg);color:var(--ink);font:400 16px/1.5 'IBM Plex Sans',system-ui,sans-serif;padding:48px 28px 80px;max-width:1900px;margin:0 auto}}
h1{{font:700 54px/1 Oswald,sans-serif;text-transform:uppercase;letter-spacing:.01em}}h1 em{{font-style:normal;color:var(--bg);background:var(--hot);padding:0 12px}}
.lead{{max-width:70ch;color:var(--muted);margin:14px 0 34px}}
.look{{margin:0 0 40px;padding:24px;border:1px solid var(--line);background:var(--panel);border-radius:18px}}
.look header{{display:flex;gap:28px;justify-content:space-between;flex-wrap:wrap;margin-bottom:18px}}
.look h2{{font:700 30px/1.1 Oswald,sans-serif;text-transform:uppercase;letter-spacing:.03em}}.look header p{{color:var(--muted);max-width:62ch;margin-top:6px}}
.meta{{display:flex;flex-direction:column;gap:10px;align-items:flex-start}}.sws{{display:flex;gap:6px;flex-wrap:wrap}}
.sw{{width:62px;height:34px;border-radius:6px;border:1px solid rgba(255,255,255,.14);display:flex;align-items:flex-end;padding:0 4px 2px}}
.sw b{{font:500 10px 'JetBrains Mono',monospace;color:inherit}}
.fam{{font:500 13px 'JetBrains Mono',monospace;color:var(--muted)}}.fam span{{margin-left:10px;padding:2px 10px;border-radius:99px;color:#fff;font:600 13px 'IBM Plex Sans',sans-serif}}.ok{{background:var(--ok)}}.no{{background:var(--no)}}
.row{{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:14px}}
.sl{{all:unset;cursor:zoom-in;display:block;border-radius:10px;overflow:hidden;outline:1px solid rgba(255,255,255,.08)}}.sl:focus-visible{{outline:3px solid var(--hot)}}
.sl img{{display:block;width:100%;height:auto;aspect-ratio:4/5;background:#000}}
.notes{{border-top:1px solid var(--line);padding-top:22px;color:var(--muted);max-width:90ch}}.notes h3{{font:700 18px Oswald,sans-serif;text-transform:uppercase;color:var(--ink);margin-bottom:8px;letter-spacing:.04em}}.notes li{{margin:6px 0 6px 18px}}
#lb{{position:fixed;inset:0;background:rgba(5,5,8,.94);display:none;align-items:center;justify-content:center;z-index:9;padding:16px}}#lb.on{{display:flex}}
#lb img{{max-height:calc(100vh - 80px);max-width:calc(100vw - 32px);width:auto;height:auto;aspect-ratio:4/5;border-radius:10px}}
#lb .x,#lb .p,#lb .n{{all:unset;position:absolute;cursor:pointer;color:#fff;font:700 26px 'JetBrains Mono',monospace;padding:14px 20px;background:rgba(255,255,255,.1);border-radius:10px}}
#lb .x{{top:14px;right:14px}}#lb .p{{left:14px;top:50%}}#lb .n{{right:14px;top:50%}}#lb .c{{position:absolute;bottom:14px;font:500 14px 'JetBrains Mono',monospace;color:var(--muted)}}
@media(max-width:900px){{.row{{grid-template-columns:repeat(2,minmax(0,1fr))}}h1{{font-size:38px}}}}
</style></head><body>
<h1>Edgerunners <em>carousels</em></h1>
<p class="lead">Five looks for swipe posts, each shown on the same five sample slides so you can compare them: cover, statement, steps, before and after, call to action. Every slide is 1080 by 1350. Click a slide to see it large.</p>
{"".join(cards)}
<div class="notes"><h3>What is solid and what is not</h3><ul>
<li>These are inspired by the look. No logos, characters or official art are used. I have not watched the show; the sequel details come from reviews and interviews, and the Trigger flat and Roman's camcorder colours come from my own colour sampling of official trailer stills.</li>
<li>Every font here was checked for the Mongolian letters Ө and Ү from the font files themselves. Playfair Display, Unbounded, Russo One, Jura and Anton failed or lack Cyrillic, so they are not used.</li>
<li>The slide text is sample copy. The two Mongolian lines were written by Claude, so check them before posting.</li>
<li>Each slide was rendered and checked for text running outside the safe area, with this sample text only. Much longer text can still overflow.</li>
</ul></div>
<div id="lb" role="dialog" aria-label="Slide viewer"><button class="x" aria-label="Close">×</button><button class="p" aria-label="Previous">‹</button><img alt=""><button class="n" aria-label="Next">›</button><div class="c"></div></div>
<script>
(function(){{
 var lb=document.getElementById('lb'),im=lb.querySelector('img'),c=lb.querySelector('.c'),cur=null;
 function slides(t){{return [].slice.call(document.querySelectorAll('.sl[data-t="'+t+'"]'));}}
 function show(t,k){{var s=slides(t);k=(k+s.length)%s.length;cur=[t,k];im.src=t+'/s'+(k+1)+'.webp';c.textContent=t.replace('_',' ')+'  '+(k+1)+' / '+s.length;lb.classList.add('on');}}
 document.addEventListener('click',function(e){{var b=e.target.closest('.sl');if(b)show(b.dataset.t,+b.dataset.k);}});
 lb.querySelector('.x').onclick=function(){{lb.classList.remove('on');}};
 lb.querySelector('.p').onclick=function(){{show(cur[0],cur[1]-1);}};lb.querySelector('.n').onclick=function(){{show(cur[0],cur[1]+1);}};
 lb.onclick=function(e){{if(e.target===lb)lb.classList.remove('on');}};
 document.addEventListener('keydown',function(e){{if(!lb.classList.contains('on'))return;if(e.key==='Escape')lb.classList.remove('on');if(e.key==='ArrowLeft')show(cur[0],cur[1]-1);if(e.key==='ArrowRight')show(cur[0],cur[1]+1);}});
}})();
</script></body></html>"""
(SITE / "index.html").write_text(page)
print(f"gallery: {len(core.THEMES)} looks x {len(spec['slides'])} slides -> {SITE / 'index.html'}")
