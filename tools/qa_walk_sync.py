"""Picture + audio sync check for a WALK-mode reel (full-bleed face). `qa_framed_sync.py` only handles framed reels and samples nothing here.

usage: python3 tools/qa_walk_sync.py <project-dir> <delivered.mp4> [n-samples=12]

Picture: decodes the delivered file and assets/aroll.mp4 (the cut) once, crops the face region (y 100-1000), and for n sample times reports the frame
offset -3..+3 with the smallest mean absolute difference (expected +0). Times under a dim overlay (spec "gfx" items with "dim") or a B-roll cutaway ("broll") are skipped.
Audio: envelope cross-correlation (10 ms steps) of the delivered audio against assets/aroll.mov (expected lag 0, correlation about 0.9).
Prints lines like "t= 12.0s best offset +0 ..." (run.py counts them) and "audio lag 0 corr 0.900". numpy only. About 1 minute for a 70 s reel.
"""
import json
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

proj, video = Path(sys.argv[1]), sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 12
W, H = 270, 225


def load(path):
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"crop=1080:900:0:100,scale={W}:{H},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    return np.frombuffer(out, np.uint8).reshape(-1, W * H)


def dim_windows():
    try:
        spec = json.loads((proj / "spec.json").read_text())
        T = json.loads((proj / "assets/plan.json").read_text())["anchors"]
    except Exception:
        return []
    win = []
    ref = lambda x: float(x) if isinstance(x, (int, float)) else T[x]      # anchor name or plain seconds
    for g in spec.get("gfx", []):
        if g.get("dim") or g["kind"] == "broll":                          # dimmed picture, or a full-bleed cutaway: the face is not there to compare
            win.append((ref(g["in"]) + g.get("in_off", 0) - 0.5, ref(g["out"][0]) + g["out"][1] + 0.5))
    return win


a, b = load(video), load(proj / "assets/aroll.mp4")
dur = min(len(a), len(b)) / 30
win = dim_windows()
times = []
for k in range(N):
    t = 1.0 + k * (dur - 2.5) / max(1, N - 1)
    while any(lo <= t <= hi for lo, hi in win) and t < dur - 1:
        t += 0.5
    times.append(round(t, 1))
print(f"frames: delivered {len(a)}, cut {len(b)}; skipping dim windows {[(round(x, 1), round(y, 1)) for x, y in win]}")
exact = 0
for t in times:
    n = int(round(t * 30))
    errs = {o: float(np.mean(np.abs(a[n].astype(np.int16) - b[n + o].astype(np.int16)))) for o in range(-3, 4) if 0 <= n + o < len(b)}
    best = min(errs, key=errs.get)
    exact += best == 0
    print(f"t={t:5.1f}s best offset {best:+d}  +0:{errs[0]:5.1f}  -1:{errs.get(-1, 0):5.1f}  +1:{errs.get(1, 0):5.1f}")
print(f"picture sync: {exact} of {len(times)} exact")

cut_audio = proj / "assets/aroll.mov"
if cut_audio.exists():
    with tempfile.TemporaryDirectory() as d:
        def rd(src):
            p = Path(d) / (Path(src).stem + ".wav")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(p)], check=True)
            w = wave.open(str(p))
            return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)

        def env(x):
            n = len(x) // 160
            e = np.log1p(np.sqrt((x[:n * 160].reshape(n, 160) ** 2).mean(1)))
            return e - e.mean()
        e1, e2 = env(rd(video)), env(rd(cut_audio))
        n = min(len(e1), len(e2))
        e1, e2 = e1[:n], e2[:n]
        cc = [(lag, float(np.corrcoef(e1[max(0, lag):n + min(0, lag)], e2[max(0, -lag):n - max(0, lag)])[0, 1])) for lag in range(-20, 21)]
        lag, c = max(cc, key=lambda x: x[1])
        print(f"audio lag {lag} corr {c:.3f}  (lag in 10 ms steps; expected 0)")
