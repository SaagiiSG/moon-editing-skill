"""Print a loudness envelope (dB, with a bar) for a time range of any audio/video file: where speech starts and stops, where the real pauses are.
Use it to place pinned words (`word@start-end` in script.txt) and to choose cut points inside a dip instead of inside a word.

usage: python3 tools/envelope.py <file> <t0> <t1> [step=0.05]      (times in seconds of THAT file; for a cut use assets/aroll.mov or the delivered mp4)
Outdoors the wind floor is about -20 to -30 dB here, so look for the dip, not for silence. numpy only.
"""
import subprocess
import sys

import numpy as np

f, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
step = float(sys.argv[4]) if len(sys.argv) > 4 else 0.05
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(max(0, t0 - 0.1)), "-t", str(t1 - t0 + 0.2), "-i", f, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                     capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(float)
off = int((t0 - max(0, t0 - 0.1)) * 16000)
for t in np.arange(t0, t1, step):
    s = x[off + int((t - t0) * 16000): off + int((t - t0 + step) * 16000)]
    if len(s):
        d = 20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9) - 90.3
        print(f"{t:7.2f} {d:6.1f} " + "#" * int(max(0, (d + 32) * 2)))
