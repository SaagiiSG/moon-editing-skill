"""Core: load a spec, pick a theme, write one standalone HTML file per slide (fonts by relative path), preview page."""
import html
import importlib
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT.parent / "motion-graphic-libraries"))
from mgl import fonts  # noqa: E402  (Google Fonts loader + Mongolian coverage, shared with the reel library)

W, H = 1080, 1350                      # Instagram 4:5 portrait
KINDS = ("cover", "statement", "steps", "compare", "cta")
THEMES = ("night_city", "camcorder", "trigger_flat", "netrunner", "moon")


def esc(s):
    return html.escape(str(s), quote=True)


def rich(s):
    """Escape, newline -> <br>, *word* -> <em>word</em> (each theme styles <em> as its highlight)."""
    t = esc(s).replace("\n", "<br>")
    t = re.sub(r"(?<![\w-])(\w+(?:-\w+)+)(?![\w-])", r'<span class="nw">\1</span>', t)   # never break B-roll, no-nonsense...
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", t)


def theme(name):
    return importlib.import_module(f"cl.themes.{name}")


def scope(th):
    return f".th-{th.NAME.replace('_', '-')}"


def theme_css(th):
    base = ".sl{position:relative;width:%dpx;height:%dpx;overflow:hidden;flex:none}.sl *{box-sizing:border-box;margin:0}.sl .nw{white-space:nowrap}" % (W, H)
    return base + th.CSS.replace("@S", scope(th))


def slide_html(th, d, i, n, brand="MOON"):
    """Themes write @BRAND / @BRAND_SNAKE where the series name goes; the spec's top-level "brand" fills it."""
    if d["kind"] not in KINDS:
        raise SystemExit(f"unknown slide kind {d['kind']!r}; use one of {KINDS}")
    body = th.slide(d["kind"], d, i, n).replace("@BRAND_SNAKE", esc(brand).upper().replace(" ", "_")).replace("@BRAND", esc(brand))
    return f'<section class="sl {scope(th)[1:]}" data-kind="{d["kind"]}" data-i="{i + 1}">{body}</section>'


# Shrinks [data-fit] text until it fits (real fonts, in the browser): data-fit="<max right edge px>" measures the [data-m] boxes inside,
# without that it checks the element's own scrollWidth; data-fith="<px>" also caps its height. Keeps long Mongolian words inside the slide.
FIT_JS = """<script>(function(){function over(e){var R=parseFloat(e.dataset.fit),H=parseFloat(e.dataset.fith),bad=false,m=e.querySelectorAll('[data-m]');
if(m.length&&R){m.forEach(function(x){if(x.getBoundingClientRect().right>R+1)bad=true})}else if(e.scrollWidth>e.clientWidth+1)bad=true;
if(H&&e.scrollHeight>H+1)bad=true;return bad}
function run(){document.querySelectorAll('[data-fit],[data-fith]').forEach(function(e){var s=parseFloat(getComputedStyle(e).fontSize),min=s*.42;
while(s>min&&over(e)){s-=3;e.style.fontSize=s+'px'}});window.__fitDone=true}
(document.fonts&&document.fonts.ready?document.fonts.ready:Promise.resolve()).then(run)})();</script>"""


def font_css(families, prefix="fonts"):
    return fonts.css(families).replace("url(assets/fonts/", f"url({prefix}/")


def mongolian(th):
    """(ok, detail): do all fonts of this theme cover Ө ө Ү ү? Read from the font files."""
    man = fonts.ensure(th.FAMILIES)
    bad = [f for f in th.FAMILIES if f != "Inter" and not man[f]["mongolian"]]
    return (not bad), bad


def load_spec(path):
    spec = json.loads(Path(path).read_text())
    for k, s in enumerate(spec["slides"]):
        if s["kind"] not in KINDS:
            raise SystemExit(f"slide {k + 1}: unknown kind {s['kind']!r}")
    return spec


def build_theme(spec, name, out):
    """Write out/<name>/slide-NN.html (+ fonts/) for one theme; return the list of files."""
    th = theme(name)
    out = Path(out) / name
    out.mkdir(parents=True, exist_ok=True)
    fonts.install(th.FAMILIES, out / "fonts")
    n = len(spec["slides"])
    files = []
    for i, d in enumerate(spec["slides"]):
        doc = (f'<!DOCTYPE html><html lang="mn"><head><meta charset="utf-8"><title>{esc(spec["title"])} {i + 1}/{n}</title>'
               f"<style>{font_css(th.FAMILIES)}html,body{{margin:0;background:#000}}</style><style>{theme_css(th)}</style></head>"
               f"<body>{getattr(th, 'DEFS', '')}{slide_html(th, d, i, n, spec.get("brand", "MOON"))}{FIT_JS}</body></html>")
        f = out / f"slide-{i + 1:02d}.html"
        f.write_text(doc)
        files.append(f)
    return files
