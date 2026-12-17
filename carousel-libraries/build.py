#!/usr/bin/env python3
"""python3 carousel-libraries/build.py specs/sample.json [--theme night_city|all] [--out out]
Writes one standalone HTML per slide; then `node render.cjs out/<theme>` makes the 1080x1350 PNGs and an overflow report."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cl import core  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("spec")
ap.add_argument("--theme", default="all")
ap.add_argument("--out", default=str(Path(__file__).resolve().parent / "out"))
a = ap.parse_args()
spec = core.load_spec(a.spec)
for name in (core.THEMES if a.theme == "all" else [a.theme]):
    try:
        core.theme(name)
    except ModuleNotFoundError:
        print(f"[skip] theme {name} not written yet")
        continue
    files = core.build_theme(spec, name, Path(a.out) / spec["title"])
    ok, bad = core.mongolian(core.theme(name))
    print(f"[build] {name}: {len(files)} slides; Mongolian {'ok' if ok else 'NOT ok for ' + ', '.join(bad)}")
