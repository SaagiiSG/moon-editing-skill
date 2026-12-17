"""Does the audio around a cut point really say these words? Scores candidate texts by forced-decoding likelihood (Mongolian CT2 model).

Why: the Mongolian ASR invents and drops words around restarts (in one test it kept inserting "сургалтын" next to a restarted phrase, and a quiet "ерөөсөө"
sat right before the cut). The decoder's log-probability of each candidate text on a 3 s slice tells which reading fits: higher (closer to 0) = better.
Only compare candidates on the SAME slice; absolute values are low for Mongolian.

usage: python3 tools/join_check.py <audio-or-video file> <tests.json>
tests.json: [{"name": "join at 12.07", "s": 10.8, "dur": 3.0, "hyps": ["text with the suspect word", "text without it"]}, ...]   (s = seconds in THAT file)
Start a slice just before a whole word. Use it to (1) decide which of two repeated words is the false start, (2) check that no leftover word survives a cut,
(3) find where a word begins: score the same two texts on slices that start a little later each time; the winner flips where the word starts.
"""
import json
import os
import subprocess
import sys

import numpy as np
from faster_whisper import WhisperModel
from faster_whisper.tokenizer import Tokenizer

F, TESTS = sys.argv[1], sys.argv[2]
m = WhisperModel(os.path.expanduser("~/.cache/ct2-whisper-mn"), device="cpu", compute_type="int8", cpu_threads=4)
tok = Tokenizer(m.hf_tokenizer, m.model.is_multilingual, task="transcribe", language="mn")
start = list(tok.sot_sequence) + [tok.no_timestamps]


def score(s, dur, text):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(s), "-t", str(dur), "-i", F, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    feat = m.feature_extractor(audio)
    feat = np.pad(feat, ((0, 0), (0, max(0, 3000 - feat.shape[1]))))[:, :3000]
    enc = m.encode(feat[None])
    r = m.model.align(enc, start, [tok.encode(" " + text)], int(len(audio) / 16000 * 50))[0]
    return float(np.log(np.array(r.text_token_probs) + 1e-9).sum())


for t in json.load(open(TESTS)):
    print(f"-- {t['name']}  (audio {t['s']}-{t['s'] + t['dur']})")
    for h in t["hyps"]:
        print(f"   {score(t['s'], t['dur'], h):7.2f}  {h}")
