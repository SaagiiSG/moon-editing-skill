"""Speech-burst map: every stretch of speech (> -50 dB, gaps under 0.25 s merged) with the ASR words that start inside it.
Why: Zoom's noise suppression gates pauses to about -88 dB, so bursts are exact, while ASR word times drift up to ~1.5 s across
drawing pauses. Pick segment boundaries at burst edges (silence), and only cut inside a burst at a dip from tools/envelope.py.
usage: python3 formats/ipad-board/speech_bursts.py <16k mono wav> <asr.json with "words"> <from_s> <to_s> [threshold_db=-50]
"""
import json, subprocess, sys
import numpy as np
wav, asr, lo, hi = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
thr = float(sys.argv[5]) if len(sys.argv) > 5 else -50.0
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                                 capture_output=True, check=True).stdout, np.int16).astype(np.float32) / 32768
hop = 160; n = len(x) // hop
db = 20 * np.log10(np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
sp = db > thr
bursts, i = [], 0
while i < n:
    if sp[i]:
        j = i
        while j < n and sp[j]: j += 1
        bursts.append([i / 100, j / 100]); i = j
    else:
        i += 1
merged = []
for s, e in bursts:
    if merged and s - merged[-1][1] < 0.25: merged[-1][1] = e
    else: merged.append([s, e])
W = sorted(json.load(open(asr))["words"], key=lambda w: w["start"])
for s, e in merged:
    if e - s <= 0.12 or e < lo or s > hi: continue
    print("%7.2f-%7.2f (%4.2f) %s" % (s, e, e - s, " ".join(w["text"] for w in W if s - 0.3 <= w["start"] < e)))
