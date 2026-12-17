"""Lip-sync check for a reel where the speaker sits in a scaled, panning frame (not full-bleed).

For frames inside the framed scenes it takes the rendered frame, crops the speaker frame (default 900x600 at 90,1150),
rebuilds the same view from assets/aroll.mp4 (scale K, pan y from plan.json "pan") at frame offsets -3..+3 and reports
the offset with the smallest mean absolute difference. Expected best offset: +0.

usage: python3 qa_framed_sync.py <project-dir> <delivered.mp4> [n-samples=10]
Needs plan.json with: fps, faceCrop.scale, pan: [[t, y_source_px], ...], framedUntil (seconds), framedFrom (seconds).
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

proj, video = Path(sys.argv[1]), sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 10
plan = json.loads((proj / "assets/plan.json").read_text())
fps, K = plan["fps"], plan["faceCrop"]["scale"]
pan = np.array(plan["pan"], dtype=float)
t0, t1 = plan["framedFrom"], plan["framedUntil"]
X0, Y0, W, H = 90, 1150, 900, 600


def grab(path, n, vf):
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"select='eq(n\\,{n})',{vf}", "-vsync", "0",
                          "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    return out


ok = True
for k in range(N):
    t = t0 + (t1 - t0) * (k + 0.5) / N
    n = int(round(t * fps))
    ref = np.frombuffer(grab(video, n, f"crop={W}:{H}:{X0}:{Y0},scale=300:200"), dtype=np.uint8).astype(float)
    errs = []
    for d in range(-3, 4):
        m = n + d
        y = float(np.interp(m / fps, pan[:, 0], pan[:, 1]))
        # the page applies the pan tween per second; evaluate at the candidate frame time
        a = np.frombuffer(grab(proj / "assets/aroll.mp4", m,
                               f"scale={round(1080 * K)}:{round(1920 * K)},crop={W}:{H}:0:{max(0, round(y * K))},scale=300:200"),
                          dtype=np.uint8).astype(float)
        if a.shape == ref.shape:
            errs.append((float(np.abs(ref - a).mean()), d))
    best = min(errs)
    ok &= best[1] == 0
    print(f"  frame {n:5d} ({t:6.2f}s): best offset {best[1]:+d}  err {best[0]:.2f}  (others {', '.join(f'{d:+d}:{e:.1f}' for e, d in sorted(errs, key=lambda x: x[1]))})")
print("lip sync (framed):", "PASS" if ok else "CHECK")
