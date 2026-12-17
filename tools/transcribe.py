"""Local faster-whisper transcription -> herk-edit-kit word-level JSON.

usage: [ASR_LANG=mn] python3 transcribe.py <audio.wav> <out.json> <source-duration-secs> [model]

ASR_LANG (default "en"). For Mongolian use ASR_LANG=mn; the model then defaults to the CT2 fine-tuned model
built by tools/setup_mn_asr.sh (stock large-v3 is not usable for Mongolian).
"""
import json
import os
import sys
import wave

import numpy as np
from faster_whisper import WhisperModel

audio, out, duration = sys.argv[1], sys.argv[2], float(sys.argv[3])
lang = os.environ.get("ASR_LANG", "en")
MN_MODEL = os.path.expanduser("~/.cache/ct2-whisper-mn")
model_name = sys.argv[4] if len(sys.argv) > 4 else (MN_MODEL if lang == "mn" and os.path.isdir(MN_MODEL) else "large-v3")

# Input is 16 kHz mono s16 WAV from ffmpeg; decode here to avoid PyAV version issues.
with wave.open(audio) as wf:
    assert wf.getframerate() == 16000 and wf.getnchannels() == 1 and wf.getsampwidth() == 2
    pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0

model = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=4)
segments, info = model.transcribe(
    pcm,
    language=lang,
    word_timestamps=True,
    vad_filter=False,
    condition_on_previous_text=False,
    beam_size=5,
    # Mongolian fine-tune: temperature fallback sends it into repeating loops (12 s clip: 5+ min, no result).
    # Greedy-first only (temperature=0) finished the same clip in about a minute.
    temperature=0.0 if lang == "mn" else [0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
)

words, seg_out = [], []
for seg in segments:
    seg_out.append({"start": round(seg.start, 3), "end": round(seg.end, 3), "text": seg.text.strip()})
    for w in seg.words or []:
        t = w.word.strip()
        if t:
            words.append({"text": t, "start": round(w.start, 3), "end": round(w.end, 3), "probability": round(w.probability, 3)})
    print(f"[{seg.start:6.2f} -> {seg.end:6.2f}] {seg.text.strip()}", flush=True)

doc = {
    "text": " ".join(w["text"] for w in words),
    "audio_duration_secs": duration,
    "language": info.language,
    "provider": f"faster-whisper/{model_name} (local)",
    "words": words,
    "segments": seg_out,
}
with open(out, "w") as f:
    json.dump(doc, f, indent=1)
print(f"wrote {out}: {len(words)} words")
