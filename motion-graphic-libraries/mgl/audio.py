"""Voice chain (highpass, light compression, two-pass loudnorm to -16 LUFS / -1.5 dBTP) plus quiet UI sounds.

Sounds only on visible actions, peaks -20 to -30 dBFS. No music, no whoosh.
"""
import json
import subprocess
import wave

import numpy as np

SR = 48000


def synth(name):
    n = lambda d: np.arange(int(SR * d)) / SR  # noqa: E731
    rng = np.random.default_rng(7)
    if name == "pop":
        t = n(0.22)
        f = 90 + 700 * np.exp(-t * 38)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 22)
        x += rng.standard_normal(len(t)) * np.exp(-t * 70) * 0.35
    elif name == "tick":
        t = n(0.06)
        x = np.sin(2 * np.pi * 2100 * t) * np.exp(-t * 90) + np.sin(2 * np.pi * 3150 * t) * np.exp(-t * 120) * 0.4
    elif name == "key":
        t = n(0.04)
        x = rng.standard_normal(len(t)) * np.exp(-t * 130)
        x = np.convolve(x, np.ones(6) / 6, mode="same") + np.sin(2 * np.pi * 900 * t) * np.exp(-t * 110) * 0.3
    elif name == "tap":
        t = n(0.14)
        x = np.sin(2 * np.pi * 180 * t) * np.exp(-t * 36) + rng.standard_normal(len(t)) * np.exp(-t * 160) * 0.3
    else:  # ding
        t = n(0.7)
        x = np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 6.5) + 0.35 * np.sin(2 * np.pi * 1980 * t) * np.exp(-t * 9)
    return x.astype(np.float32)


def write_wav(path, x):
    data = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    if data.ndim == 1:
        data = np.stack([data, data], axis=1)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(data.tobytes())


# voice chains before the two-pass loudnorm. "b" (picked on an A/B test against the default): de-noise, -3 dB mud at 280 Hz, +3.5 dB presence
# at 3.8 kHz, a little air, de-esser, compressor, limiter. Measured on a test reel: +3 dB at 2-4 kHz vs the default.
CHAINS = {
    "b": ("highpass=f=85:poles=2,afftdn=nr=12:nf=-50:tn=1,equalizer=f=280:t=q:w=1.2:g=-3,equalizer=f=150:t=q:w=1:g=1,"
          "equalizer=f=3800:t=q:w=1.0:g=3.5,highshelf=f=9000:g=1.5,deesser=i=0.4:m=0.5:f=0.5,"
          "acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=2,alimiter=limit=0.89:level=false"),
}


def build_mix(proj, sfx, dur, chain=None):
    """sfx: [(name, time_s, peak_dbfs)]. Writes assets/mix.wav and assets/sfx-cues.json. chain: a key of CHAINS (spec "audio": {"chain": "b"})."""
    voice = proj / "work/voice-processed.wav"
    voice.parent.mkdir(exist_ok=True)
    pre = CHAINS[chain] if chain else "highpass=f=80,lowpass=f=15000,acompressor=threshold=-24dB:ratio=2.5:attack=8:release=150:makeup=2"
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(proj / "assets/aroll.mov"), "-af",
                        pre + ",loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    js = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    ln = (f"loudnorm=I=-16:TP=-1.5:LRA=9:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(proj / "assets/aroll.mov"), "-af", pre + "," + ln,
                    "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(voice)], check=True)
    with wave.open(str(voice)) as wf:
        v = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32).reshape(-1, 2) / 32768
    if chain:    # afftdn and alimiter delay the voice (chain b: 29.9 ms measured); measure it against the cut and pull the voice back
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(proj / "assets/aroll.mov"), "-t", "30", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                             capture_output=True, check=True).stdout
        r = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
        n = min(len(r), len(v))
        cc = np.fft.irfft(np.fft.rfft(v[:n, 0], 2 * n) * np.conj(np.fft.rfft(r[:n], 2 * n)))
        lag = int(np.argmax(np.concatenate([cc[:SR // 10], np.full(2 * n - SR // 10, -np.inf)])))    # only a delay of 0-100 ms is plausible
        if lag:
            v = np.concatenate([v[lag:], np.zeros((lag, 2), np.float32)])
        print(f"voice chain {chain}: delay {lag / SR * 1000:.1f} ms removed")
    total = int(round(dur * SR))
    mix = np.zeros((total, 2), dtype=np.float32)
    mix[:min(total, len(v))] = v[:total]
    cues = []
    for name, t, db in sfx:
        x = synth(name)
        x = x / (np.max(np.abs(x)) + 1e-9) * (10 ** (db / 20))
        i0 = int(round(t * SR))
        seg = x[:max(0, min(len(x), total - i0))]
        mix[i0:i0 + len(seg)] += seg[:, None]
        cues.append({"name": name, "time": round(t, 3), "peak_dbfs": db})
    peak = float(np.max(np.abs(mix)))
    if peak > 0.84:
        mix *= 0.84 / peak
    write_wav(proj / "assets/mix.wav", mix)
    (proj / "assets/sfx-cues.json").write_text(json.dumps(cues, indent=1))
    print(f"mix.wav written ({len(cues)} cues, peak {peak:.2f})")
