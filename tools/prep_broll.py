"""Cut the B-roll (the creator's own footage) a project shows as full-bleed cutaways, and record where each clip came from.

usage: python3 tools/prep_broll.py projects/<slug> [--force]

Reads <project>/broll.json:
  {"items": [{"file": "terminal.mp4", "src": "IMG_0001.MOV", "in": 1.5, "dur": 2.4, "what": "..."}]}
Put each source clip in <project>/work/broll_src/<src> first. Then it cuts <project>/assets/broll/<file>: phone rotation applied, HLG/HDR tone-mapped to SDR bt709 (same chain as make_master.py), 1080x1920 cover,
30 fps, no audio. The cut files and sources are git-ignored media; broll.json (committed) is the record, with sizes and sha256 filled in.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

TONEMAP = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
           "tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    proj = Path(sys.argv[1])
    force = "--force" in sys.argv
    cfg_path = proj / "broll.json"
    cfg = json.loads(cfg_path.read_text())
    srcdir, outdir = proj / "work/broll_src", proj / "assets/broll"
    srcdir.mkdir(parents=True, exist_ok=True)
    outdir.mkdir(parents=True, exist_ok=True)
    for it in cfg["items"]:
        src, out = srcdir / it["src"], outdir / it["file"]
        if out.exists() and not force:
            print(f"{it['file']}: exists (use --force to recut)")
            continue
        if not src.exists():
            raise SystemExit(f"{it['file']}: put the source clip at {src} first")
        probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer",
                                           "-of", "json", str(src)], capture_output=True, text=True, check=True).stdout)
        trc = (probe["streams"][0].get("color_transfer") or "")
        hdr = trc in ("arib-std-b67", "smpte2084")
        vf = (TONEMAP + "," if hdr else "") + "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(it["in"]), "-t", str(it["dur"]), "-i", str(src), "-an", "-vf", vf,
                        "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-g", "30", "-pix_fmt", "yuv420p",
                        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", str(out)], check=True)
        it.update({"source_bytes": src.stat().st_size, "source_sha256": sha(src), "hdr_tonemapped": hdr, "out_bytes": out.stat().st_size})
        print(f"{it['file']}: {it['dur']}s from {it['src']} @ {it['in']}s, hdr={hdr}")
    cfg_path.write_text(json.dumps(cfg, indent=1, ensure_ascii=False) + "\n")


main()
