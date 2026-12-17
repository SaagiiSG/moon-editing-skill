"""Fetch the real images a project shows next to the speaker (logos, product screenshots), and record where each came from.

usage: python3 tools/fetch_photos.py projects/<slug> [--force]

Reads <project>/photos.json:
  {"items": [{"file": "openai.svg", "type": "url",  "url": "https://...", "what": "...", "license": "..."},
             {"file": "chatgpt.png", "type": "page", "url": "https://chatgpt.com/", "viewport": [1280, 800], "scale": 2, "wait_ms": 4000, "what": "..."}]}
Writes the files into <project>/assets/photos/ (git-ignored media) and fills in fetched / bytes / sha256 / size on each item,
so the committed photos.json says exactly which image came from where and when. "page" items are screenshots of a public page
made with Playwright (needs `npm root -g` to hold playwright). "crop" items cut a rectangle ("box": x0,y0,x1,y1 in pixels) out of an
earlier item ("from"). "raster" items turn an SVG fetched earlier into a transparent PNG cut-out ("width", optional "white": true for a white version
of a black mark, "drop_first_path": true to remove a background tile; the result is trimmed to the artwork). Nothing is generated or retouched: what the site served is what you get, cropped at most.
"""
import datetime
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
RASTER_JS = """
const { chromium } = require('playwright');
(async () => {
  const [html, out, w] = process.argv.slice(1);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +w, height: +w } });
  await p.goto('file://' + html);
  await p.waitForTimeout(500);
  await p.screenshot({ path: out, omitBackground: true, clip: { x: 0, y: 0, width: +w, height: +w } });
  await b.close();
})();
"""
PAGE_JS = """
const { chromium } = require('playwright');
(async () => {
  const [url, out, w, h, scale, wait] = process.argv.slice(1);
  const b = await chromium.launch();
  const c = await b.newContext({ viewport: { width: +w, height: +h }, deviceScaleFactor: +scale, userAgent: %r });
  const p = await c.newPage();
  const r = await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 45000 });
  await p.waitForTimeout(+wait);
  console.log(r.status(), await p.title());
  await p.screenshot({ path: out });
  await b.close();
})();
""" % UA


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    proj = Path(sys.argv[1])
    force = "--force" in sys.argv
    spec_path = proj / "photos.json"
    spec = json.loads(spec_path.read_text(encoding="utf8"))
    dest = proj / "assets/photos"
    dest.mkdir(parents=True, exist_ok=True)
    for it in spec["items"]:
        out = dest / it["file"]
        if out.exists() and not force and it.get("sha256"):
            print(f"  have  {it['file']}")
            continue
        if it.get("type") == "crop":                       # a plain rectangle cut out of an image fetched above (no other change)
            from PIL import Image
            Image.open(dest / it["from"]).convert("RGBA").crop(tuple(it["box"])).save(out)
        elif it.get("type") == "raster":
            import re
            from PIL import Image
            W = int(it.get("width", 600))
            svg = (dest / it["from"]).read_text(encoding="utf8")
            if it.get("drop_first_path"):
                svg = re.sub(r"<path\b[^>]*?(?:/>|>\s*</path>)", "", svg, count=1)
            tmp_svg, tmp_html = dest / "_r.svg", dest / "_r.html"
            tmp_svg.write_text(svg, encoding="utf8")
            tmp_html.write_text(f'<html><body style="margin:0;background:transparent"><img src="_r.svg" style="display:block;width:{W}px;height:{W}px;object-fit:contain"></body></html>')
            env = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
            r = subprocess.run(["node", "-e", RASTER_JS, str(tmp_html.resolve()), str(out), str(W)], capture_output=True, text=True, env=env, timeout=120)
            tmp_svg.unlink(missing_ok=True)
            tmp_html.unlink(missing_ok=True)
            if r.returncode:
                raise SystemExit(f"{it['file']}: raster failed: {r.stderr[-300:]}")
            im = Image.open(out).convert("RGBA")
            if it.get("white"):
                a = im.getchannel("A")
                im = Image.merge("RGBA", (Image.new("L", im.size, 255), Image.new("L", im.size, 255), Image.new("L", im.size, 255), a))
            bb = im.getchannel("A").getbbox()
            pad = 6
            im = im.crop((max(0, bb[0] - pad), max(0, bb[1] - pad), min(im.size[0], bb[2] + pad), min(im.size[1], bb[3] + pad)))
            im.save(out)
        elif it.get("type", "url") == "page":
            vp = it.get("viewport", [1280, 800])
            env = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
            r = subprocess.run(["node", "-e", PAGE_JS, it["url"], str(out), str(vp[0]), str(vp[1]), str(it.get("scale", 1)), str(it.get("wait_ms", 3000))],
                               capture_output=True, text=True, env=env, timeout=120)
            if r.returncode:
                raise SystemExit(f"{it['file']}: screenshot failed: {r.stderr[-300:]}")
            it["page_status"] = r.stdout.strip()
        else:
            r = subprocess.run(["curl", "-sSL", "-m", "60", "-A", UA, "-w", "%{http_code}", "-o", str(out), it["url"]], capture_output=True, text=True)
            if r.returncode or r.stdout.strip() != "200":
                out.unlink(missing_ok=True)
                raise SystemExit(f"{it['file']}: download failed (HTTP {r.stdout.strip() or r.stderr.strip()[:120]}) from {it['url']}")
        data = out.read_bytes()
        it["fetched"] = datetime.date.today().isoformat()
        it["bytes"] = len(data)
        it["sha256"] = hashlib.sha256(data).hexdigest()
        print(f"  got   {it['file']}  {len(data)} bytes  {it['sha256'][:12]}")
    spec_path.write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
