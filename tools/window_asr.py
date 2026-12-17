"""Overlapping short-window transcription (Mongolian CT2 model) with word timestamps on one timeline.

Why: a 30 s Whisper window drops or time-stretches speech near its edges (in one test the key sentence of a reel fell
exactly on a window boundary, and one word got 10 s). Short windows that overlap give every stretch of speech a window
where it sits away from the edges; each window owns the middle of its overlaps.

usage: [ASR_LANG=mn] python3 window_asr.py <audio16k.wav> <out.json> [window=14] [hop=10]
Writes {"words":[{text,start,end,probability,win}], "windows":[{start,end,text}]}. Slow (about 1x real time on 4 cores).
"""
import json
import os
import sys
import wave

import numpy as np
from faster_whisper import WhisperModel

wav, out = sys.argv[1], sys.argv[2]
WIN = float(sys.argv[3]) if len(sys.argv) > 3 else 14.0
HOP = float(sys.argv[4]) if len(sys.argv) > 4 else 10.0
lang = os.environ.get("ASR_LANG", "mn")
model_dir = os.path.expanduser("~/.cache/ct2-whisper-mn") if lang == "mn" else "large-v3"
with wave.open(wav) as wf:
    assert wf.getframerate() == 16000 and wf.getnchannels() == 1
    pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
total = len(pcm) / 16000
model = WhisperModel(model_dir, device="cpu", compute_type="int8", cpu_threads=4)

starts, t = [], 0.0
while True:
    starts.append(round(t, 3))
    if t + WIN >= total:
        break
    t += HOP
wins = []
for a in starts:
    b = min(a + WIN, total)
    segs, _ = model.transcribe(pcm[int(a * 16000):int(b * 16000)], language=lang, word_timestamps=True, beam_size=5,
                               condition_on_previous_text=False, vad_filter=False, temperature=0.0)
    words = []
    for s in segs:
        for w in s.words or []:
            tx = w.word.strip()
            if tx and set(tx) != {"а"}:  # the model babbles "аааа" over silence
                words.append({"text": tx, "start": round(a + w.start, 3), "end": round(a + w.end, 3),
                              "probability": round(w.probability, 3)})
    wins.append({"start": a, "end": b, "words": words, "text": " ".join(w["text"] for w in words)})
    print(f"[{a:6.2f} -> {b:6.2f}] {wins[-1]['text']}", flush=True)

# ownership: window k owns [mid of overlap(k-1,k), mid of overlap(k,k+1)]
bounds = [0.0] + [(wins[k + 1]["start"] + wins[k]["end"]) / 2 for k in range(len(wins) - 1)] + [total + 1]
merged = []
for k, w in enumerate(wins):
    for x in w["words"]:
        mid = (x["start"] + x["end"]) / 2
        if bounds[k] <= mid < bounds[k + 1]:
            merged.append({**x, "win": k})
merged.sort(key=lambda x: x["start"])
json.dump({"audio_duration_secs": total, "language": lang, "provider": f"faster-whisper/{model_dir} windows {WIN}/{HOP}",
           "words": merged, "windows": [{k: v for k, v in w.items() if k != "words"} for w in wins]},
          open(out, "w"), ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(merged)} words from {len(wins)} windows")
