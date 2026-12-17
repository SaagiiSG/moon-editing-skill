"""Track the speaker's face in the A-roll so a framed crop can follow it.

usage: python3 track_face.py <aroll.mp4> <out.json> [step-seconds, default 0.25]

Writes {"fps":..,"w":..,"h":..,"samples":[{"t":..,"cx":..,"cy":..,"size":..,"found":bool}, ...]} in source pixels
(video size, e.g. 1080x1920). OpenCV Haar frontal face on half-size frames; missing samples are filled from neighbours.
Needs: pip install opencv-python-headless
"""
import json
import sys

import cv2
import numpy as np

src, out = sys.argv[1], sys.argv[2]
step = float(sys.argv[3]) if len(sys.argv) > 3 else 0.25
cap = cv2.VideoCapture(src)
fps = cap.get(cv2.CAP_PROP_FPS)
W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
prof = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_profileface.xml")
SC = 0.5
samples = []
t = 0.0
while t < n / fps:
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * fps)))
    ok, fr = cap.read()
    if not ok:
        break
    g = cv2.cvtColor(cv2.resize(fr, None, fx=SC, fy=SC), cv2.COLOR_BGR2GRAY)
    g = cv2.equalizeHist(g)
    boxes = det.detectMultiScale(g, scaleFactor=1.1, minNeighbors=6, minSize=(int(140 * SC), int(140 * SC)))
    if len(boxes) == 0:
        boxes = prof.detectMultiScale(g, scaleFactor=1.1, minNeighbors=6, minSize=(int(140 * SC), int(140 * SC)))
    if len(boxes):
        x, y, w, h = max(boxes, key=lambda b: b[2] * b[3])
        samples.append({"t": round(t, 3), "cx": (x + w / 2) / SC, "cy": (y + h / 2) / SC, "size": w / SC, "found": True})
    else:
        samples.append({"t": round(t, 3), "cx": None, "cy": None, "size": None, "found": False})
    t += step

# fill gaps linearly from neighbours (edges: nearest)
for key in ("cx", "cy", "size"):
    idx = [i for i, s in enumerate(samples) if s[key] is not None]
    xs = np.interp(range(len(samples)), idx, [samples[i][key] for i in idx])
    for i, s in enumerate(samples):
        s[key] = round(float(xs[i]), 1)
found = sum(s["found"] for s in samples)
json.dump({"fps": fps, "w": W, "h": H, "step": step, "samples": samples}, open(out, "w"), indent=1)
print(f"{found}/{len(samples)} samples with a face; cy range {min(s['cy'] for s in samples):.0f}-{max(s['cy'] for s in samples):.0f}")
