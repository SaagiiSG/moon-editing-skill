"""Google Fonts for the looks (OFL families), fetched on demand and cached in assets/fonts/ (not committed).

`ensure([...families])` downloads what is missing, writes assets/fonts/g-manifest.json, and returns it.
`css([...families])` returns @font-face rules (unicode-range split, same shape Inter already uses).
Per family the manifest records whether the files really cover Cyrillic and the Mongolian letters Ө ө Ү ү, read from the
font files themselves, so the gallery badges are measured, not assumed.

CLI:  python3 -m mgl.fonts            fetch every family used by a pairing
      python3 -m mgl.fonts report     print the Cyrillic / Mongolian coverage table
"""
import json
import re
import subprocess
import sys
from pathlib import Path

LIB = Path(__file__).resolve().parent.parent
DIR = LIB / "assets/fonts"
MANIFEST = DIR / "g-manifest.json"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
SUBSETS = {"latin", "latin-ext", "cyrillic", "cyrillic-ext"}   # Mongolian = cyrillic + cyrillic-ext (Ө Ү live in -ext)
MN_LETTERS = "ӨөҮү"

# family -> css2 query (axes trimmed to what the looks use, so the files stay small)
QUERY = {
    "Inter Tight": "Inter+Tight:wght@400..900",
    "Instrument Serif": "Instrument+Serif:ital@0;1",
    "Roboto Serif": "Roboto+Serif:wdth,wght@50..100,400..900",
    "Roboto Serif Italic": "Roboto+Serif:ital,wdth,wght@1,50..100,400..900",   # title small line in Cyrillic (Instrument Serif has none)
    "Noto Serif Display": "Noto+Serif+Display:ital,wght@0,400..900;1,400..900",
    "Oswald": "Oswald:wght@400..700",
    "Montserrat": "Montserrat:wght@400..900",
    "JetBrains Mono": "JetBrains+Mono:wght@400..800",
    "IBM Plex Sans": "IBM+Plex+Sans:wght@400..700",
    "Fraunces": "Fraunces:ital,wght@0,400..900;1,400..900",
    "DM Sans": "DM+Sans:wght@400..800",
    "Caveat": "Caveat:wght@400..700",
    "Nunito": "Nunito:wght@400..900",
    "Manrope": "Manrope:wght@400..800",
    "Cormorant Garamond": "Cormorant+Garamond:ital,wght@0,400..700;1,400..700",
    "Onest": "Onest:wght@400..900",
    "Source Code Pro": "Source+Code+Pro:wght@400..700",
    # carousel-libraries: techier display faces, each read from the font files for Ө ө Ү ү (Russo One, Jura, Unbounded failed)
    "Tektur": "Tektur:wght@400..900",
    "Exo 2": "Exo+2:wght@400..900",
    "Rubik": "Rubik:wght@400..900",
    "Rubik Glitch": "Rubik+Glitch",
    "Play": "Play:wght@400;700",
}


def _curl(url, out=None):
    cmd = ["curl", "-sSf", "-m", "90", "-A", UA, url] + (["-o", str(out)] if out else [])
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"fonts: download failed ({url[:90]}): {r.stderr.strip()[:200]}")
    return r.stdout


def load():
    return json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}


def _coverage(files):
    try:
        from fontTools.ttLib import TTFont
    except Exception:
        return None, None
    cps = set()
    for f in files:
        try:
            cps |= set(TTFont(str(DIR / f)).getBestCmap())
        except Exception:
            pass
    cyr = all(ord(c) in cps for c in "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдежзийклмнопрстуфхцчшщъыьэюя")
    mn = cyr and all(ord(c) in cps for c in MN_LETTERS)
    return cyr, mn


def fetch(family):
    css = _curl(f"https://fonts.googleapis.com/css2?family={QUERY[family]}&display=swap")
    rows = []
    for subset, block in re.findall(r"/\* ([a-z\-]+) \*/\s*@font-face\s*\{(.*?)\}", css, re.S):
        if subset not in SUBSETS:
            continue
        g = lambda k: (re.search(k + r":\s*([^;]+);", block) or [None, ""])[1].strip()  # noqa: E731
        style, weight, stretch = g("font-style"), g("font-weight").replace(" ", "-"), g("font-stretch").replace(" ", "-").replace("%", "")
        url = re.search(r"url\((https://[^)]+)\)", block).group(1)
        slug = re.sub(r"[^a-z0-9]+", "-", family.lower()).strip("-")
        name = f"g-{slug}-{style}-{weight}{'-w' + stretch if stretch else ''}-{subset}.woff2"
        if not (DIR / name).exists():
            _curl(url, DIR / name)
        rows.append({"file": name, "style": style, "weight": g("font-weight"), "stretch": g("font-stretch"),
                     "subset": subset, "range": g("unicode-range")})
    if not rows:
        raise SystemExit(f"fonts: no usable subsets returned for {family}")
    cyr, mn = _coverage([r["file"] for r in rows])
    return {"files": rows, "cyrillic": cyr, "mongolian": mn}


def ensure(families):
    DIR.mkdir(parents=True, exist_ok=True)
    man = load()
    changed = False
    for fam in sorted(set(families) - {"Inter"}):
        ok = fam in man and all((DIR / r["file"]).exists() for r in man[fam]["files"])
        if not ok:
            print(f"fonts: fetching {fam}", flush=True)
            man[fam] = fetch(fam)
            changed = True
    if changed:
        MANIFEST.write_text(json.dumps(man, indent=1, ensure_ascii=False))
    return man


def css(families):
    man = ensure(families)
    out = []
    for fam in sorted(set(families) - {"Inter"}):
        for r in man[fam]["files"]:
            st = f"font-stretch:{r['stretch']};" if r["stretch"] else ""
            out.append(f"@font-face{{font-family:'{fam}';src:url(assets/fonts/{r['file']}) format('woff2');font-style:{r['style']};"
                       f"font-weight:{r['weight']};{st}unicode-range:{r['range']}}}")
    return "\n".join(out)


def install(families, dest):
    """Copy the font files for these families into a project's assets/fonts/ (the page loads them by relative path)."""
    import shutil
    man = ensure(families)
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    for fam in sorted(set(families) - {"Inter"}):
        for r in man[fam]["files"]:
            if not (dest / r["file"]).exists():
                shutil.copy(DIR / r["file"], dest / r["file"])


def coverage(family):
    """(cyrillic, mongolian) for a family; Inter is known good (its three subsets are bundled)."""
    if family == "Inter":
        return True, True
    m = load().get(family)
    return (m["cyrillic"], m["mongolian"]) if m else (None, None)


if __name__ == "__main__":
    from .looks import all_families
    man = ensure(all_families())
    if sys.argv[1:] == ["report"]:
        for fam, m in sorted(man.items()):
            print(f"{fam:20s} cyrillic={m['cyrillic']}  mongolian(Ө Ү)={m['mongolian']}  files={len(m['files'])}")
    else:
        print(f"{len(man)} families ready in {DIR}")
