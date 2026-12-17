#!/usr/bin/env python3
"""One command for the whole edit pipeline. Prints one short line per stage and a QA table at the end.

usage: python3 motion-graphic-libraries/run.py <project-dir> <stage|preset> [more stages] [options]

presets (the human steps are marked):
  prep   edl asr                      then: write projects/<slug>/script.txt (fix the ASR text) and spec.json
  make   align face build lint render encode qa
  all    prep make                    (stops with a clear message if script.txt / spec.json are missing)
stages:
  master   join raw takes into assets/source.mov        needs --takes <file> [<file> ...]
  edl      assets/edit-decisions.json + assets/aroll.mov + assets/aroll.mp4   needs edl-plan.json
  asr      Mongolian short-window ASR of the kept cut -> work/aroll.asr.json (ASR_LANG=en for English)
  align    script.txt + ASR -> assets/transcript.json
  face     face track -> assets/face-track.json
  build    spec.json -> index.html, assets/mix.wav, assets/plan.json     (add --skip-audio to keep the old mix)
  lint     hyperframes lint (fails on errors)
  render   hyperframes render -> renders/draft-vN.mp4
  encode   share copy renders/<slug>-draft-vN.mp4 (two-pass x264, audio copied)
  qa       loudness, true peak, black/frozen frames  [--sync N picture+audio sync samples (walk mode: tools/qa_walk_sync.py), --asr word check]  -> qa.json
  peek     snapshots at --at t1,t2,... -> snapshots/contact-sheet.jpg (look at it with the Read tool)
  ship     copy the newest share copy to exports/<slug>/ and print its sha256
options: --force (redo stages whose outputs exist)  --version N  --skip-audio  --sync N  --asr  --at T1,T2  --takes ...
A stage is skipped when its output is newer than its inputs, unless --force.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

PRESETS = {"prep": ["edl", "asr"], "make": ["align", "face", "build", "lint", "render", "encode", "qa"]}
PRESETS["all"] = PRESETS["prep"] + PRESETS["make"]


def env():
    e = dict(os.environ)
    e.setdefault("MOON_KIT", str(ROOT / "vendor/herk-edit-kit"))
    e.setdefault("HYPERFRAMES_NO_TELEMETRY", "1")
    if not e.get("HYPERFRAMES_BROWSER_PATH"):
        hits = glob.glob("/opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell")
        if hits:
            e["HYPERFRAMES_BROWSER_PATH"] = sorted(hits)[-1]
    return e


def sh(cmd, log=None, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env(), **kw)
    if log:
        Path(log).parent.mkdir(exist_ok=True)
        Path(log).write_text((r.stdout or "") + (r.stderr or ""))
    return r


def fresh(out, *ins):
    """True when `out` exists and is newer than every existing input."""
    out = Path(out)
    return out.exists() and all(out.stat().st_mtime >= Path(i).stat().st_mtime for i in ins if Path(i).exists())


def say(stage, msg):
    print(f"[{stage:6s}] {msg}", flush=True)


def need(path, why):
    if not Path(path).exists():
        raise SystemExit(f"missing {path}: {why}")


class Run:
    def __init__(self, proj, opt):
        self.p, self.o = Path(proj).resolve(), opt
        self.slug = self.p.name
        self.hf = Path(env()["MOON_KIT"]) / "node_modules/.bin/hyperframes"
        self.version = opt.get("version") or self._next_version()

    def _next_version(self):
        r = self.p / "renders"
        nums = [int(m.group(1)) for f in r.glob("draft-v*.mp4") if (m := re.match(r"draft-v(\d+)\.mp4", f.name))] if r.exists() else []
        return max(nums + [0]) + 1 if not self.o.get("reuse") else max(nums + [1])

    @property
    def raw(self):
        return self.p / f"renders/draft-v{self.version}.mp4"

    @property
    def share(self):
        return self.p / f"renders/{self.slug}-draft-v{self.version}.mp4"

    # ---------------------------------------------------------------- stages
    def master(self):
        takes = self.o.get("takes") or []
        if not takes:
            raise SystemExit("master needs --takes <file> [<file> ...]")
        r = sh([sys.executable, str(ROOT / "tools/make_master.py"), str(self.p), *takes])
        say("master", "ok" if r.returncode == 0 else r.stderr[-300:])

    def edl(self):
        need(self.p / "edl-plan.json", "write the keep/cut plan first (see tools/build_edl.py)")
        a = self.p / "assets"
        if not self.o["force"] and fresh(a / "aroll.mov", self.p / "edl-plan.json") and (a / "aroll.mp4").exists():
            return say("edl", "up to date")
        r = sh([sys.executable, str(ROOT / "tools/build_edl.py"), str(self.p), "--render"], log=self.p / "work/edl_render.log")
        if r.returncode:
            raise SystemExit("edl failed:\n" + r.stderr[-600:])
        sh(["ffmpeg", "-v", "error", "-y", "-i", str(a / "aroll.mov"), "-an", "-c:v", "libx264", "-crf", "12", "-preset", "medium",
            "-g", "15", "-keyint_min", "15", "-pix_fmt", "yuv420p", str(a / "aroll.mp4")], check=True)
        d = json.loads((a / "edit-decisions.json").read_text())
        say("edl", f"{d['duration']:.2f} s kept ({len(d['keeps'])} keeps)")

    def asr(self):
        w = self.p / "work"
        out = w / "aroll.asr.json"
        if not self.o["force"] and fresh(out, self.p / "assets/aroll.mov"):
            return say("asr", "up to date")
        w.mkdir(exist_ok=True)
        wav = w / "aroll.16k.wav"
        sh(["ffmpeg", "-v", "error", "-y", "-i", str(self.p / "assets/aroll.mov"), "-vn", "-ac", "1", "-ar", "16000",
            "-c:a", "pcm_s16le", str(wav)], check=True)
        t0 = time.time()
        r = sh([sys.executable, str(ROOT / "tools/window_asr.py"), str(wav), str(w / "aroll.win.json"), "14", "10"],
               log=w / "aroll_win.log")
        if r.returncode:
            raise SystemExit("asr failed: see work/aroll_win.log")
        d = json.loads((w / "aroll.win.json").read_text())
        words = [x for x in d["words"] if len(re.sub(r"\W", "", x["text"])) > 1]  # drop single-letter babble
        out.write_text(json.dumps({"words": words}, ensure_ascii=False, indent=1))
        draft = " ".join(x["text"] for x in words)
        (self.p / "transcript-draft.md").write_text(draft + "\n", encoding="utf8")
        say("asr", f"{len(words)} words in {time.time() - t0:.0f}s -> transcript-draft.md. NEXT: write script.txt (fix the text) and spec.json")

    def align(self):
        need(self.p / "script.txt", "write the reviewed script (exactly what is said, in edited order)")
        need(self.p / "work/aroll.asr.json", "run the asr stage")
        out = self.p / "assets/transcript.json"
        if not self.o["force"] and fresh(out, self.p / "script.txt", self.p / "work/aroll.asr.json"):
            return say("align", "up to date")
        r = sh([sys.executable, str(ROOT / "tools/align_words.py"), str(self.p)])
        if r.returncode:
            raise SystemExit("align failed:\n" + r.stderr[-600:])
        n = len(json.loads(out.read_text())["words"])
        say("align", f"{n} words aligned")

    def face(self):
        out = self.p / "assets/face-track.json"
        if not self.o["force"] and fresh(out, self.p / "assets/aroll.mp4"):
            return say("face", "up to date")
        r = sh([sys.executable, str(ROOT / "tools/track_face.py"), str(self.p / "assets/aroll.mp4"), str(out)])
        if r.returncode:
            raise SystemExit("face tracking failed:\n" + (r.stderr or r.stdout)[-600:])
        say("face", (r.stdout.strip().splitlines() or ["ok"])[-1])

    def build(self):
        need(self.p / "spec.json", "write the spec (see motion-graphic-libraries/README.md)")
        need(self.p / "assets/transcript.json", "run the align stage")
        for f in ("gsap.min.js", "fonts"):
            if not (self.p / "assets" / f).exists():
                src = ROOT / "motion-graphic-libraries/assets" / f
                if src.exists():
                    (shutil.copytree if src.is_dir() else shutil.copy)(src, self.p / "assets" / f)
        from mgl.build import build
        plan = build(self.p, skip_audio=bool(self.o.get("skip_audio")))
        say("build", f"{len(plan['scenes'])} scenes, {plan['captionChunks']} caption chunks, {plan['duration']} s")

    def lint(self):
        r = sh([str(self.hf), "lint"], cwd=self.p)
        m = re.search(r"(\d+) error\(s\), (\d+) warning\(s\)", r.stdout + r.stderr)
        if not m or int(m.group(1)):
            raise SystemExit("lint errors:\n" + (r.stdout + r.stderr)[-1200:])
        say("lint", f"{m.group(1)} errors, {m.group(2)} warnings")

    def render(self):
        (self.p / "renders").mkdir(exist_ok=True)
        t0 = time.time()
        r = sh([str(self.hf), "render", "--quality", "standard", "--output", str(self.raw.relative_to(self.p))], cwd=self.p,
               log=self.p / "work/render.log")
        if r.returncode or not self.raw.exists():
            raise SystemExit("render failed: see work/render.log")
        say("render", f"{self.raw.name} {self.raw.stat().st_size / 1e6:.1f} MB in {time.time() - t0:.0f}s")

    def encode(self):
        need(self.raw, "run the render stage")
        # keep the share copy under 50 MB (easy to upload or send): bitrate for about 47 MB in all, never above the old 5 Mbps
        pr = json.loads(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,bit_rate", "-of", "json", str(self.raw)]).stdout)
        dur = float(pr["format"]["duration"])
        abr = sum(int(x.get("bit_rate", 0)) for x in pr["streams"] if x["codec_type"] == "audio")
        vbr = min(5_000_000, int((47e6 * 8 / dur - abr) * 0.97))
        r = sh([str(ROOT / "tools/encode_share.sh"), str(self.raw), str(self.share), f"{vbr // 1000}k"])
        if r.returncode:
            raise SystemExit("encode failed:\n" + r.stderr[-600:])
        say("encode", f"{self.share.name} {self.share.stat().st_size / 1e6:.1f} MB, sha256 {r.stdout.split()[-2][:16]}...")

    def _loud(self, f):
        r = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", str(f), "-af", "ebur128=peak=true", "-f", "null", "-"])
        s = r.stderr[r.stderr.rindex("Summary"):]
        return (float(re.search(r"I:\s+(-?[\d.]+) LUFS", s).group(1)), float(re.search(r"LRA:\s+([\d.]+) LU", s).group(1)),
                float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", s).group(1)))

    def qa(self):
        f = self.share if self.share.exists() else self.raw
        need(f, "run render and encode first")
        I, lra, tp = self._loud(f)
        r = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", str(f), "-vf", "blackdetect=d=0.05:pix_th=0.1,freezedetect=n=-60dB:d=1.5",
                "-an", "-f", "null", "-"])
        flashes = len(re.findall(r"black_start|freeze_start", r.stderr))
        dur = float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)]).stdout)
        res = {"file": f.name, "duration_s": round(dur, 3), "lufs": I, "lra": lra, "true_peak_dbfs": tp, "black_or_frozen": flashes,
               "loudness_ok": abs(I + 16) <= 0.5, "peak_ok": tp <= -1.5 + 0.05, "sha256": sh(["sha256sum", str(f)]).stdout.split()[0]}
        if self.o.get("sync"):
            walk = False
            try:
                walk = json.loads((self.p / "assets/plan.json").read_text()).get("mode") == "walk"
            except Exception:
                pass
            r = sh([sys.executable, str(ROOT / ("tools/qa_walk_sync.py" if walk else "tools/qa_framed_sync.py")), str(self.p), str(f), str(self.o["sync"])])
            offs = re.findall(r"best offset ([+-]\d)", r.stdout)
            res["sync_samples"], res["sync_exact"] = len(offs), sum(o == "+0" for o in offs)
            m = re.search(r"audio lag (-?\d+) corr ([\d.]+)", r.stdout)
            if m:
                res["audio_lag_10ms"], res["audio_corr"] = int(m.group(1)), float(m.group(2))
        if self.o.get("asr"):
            res["asr_check"] = self._asr_check(f)
        (self.p / "qa.json").write_text(json.dumps(res, indent=1))
        rows = [("duration", f"{dur:.2f} s", "-"), ("loudness", f"{I} LUFS (LRA {lra})", "pass" if res["loudness_ok"] else "FAIL"),
                ("true peak", f"{tp} dBFS", "pass" if res["peak_ok"] else "FAIL"),
                ("black/frozen frames", str(flashes), "pass" if not flashes else "FAIL")]
        if "sync_samples" in res:
            rows.append(("picture sync", f"{res['sync_exact']}/{res['sync_samples']} exact", "pass" if res["sync_exact"] == res["sync_samples"] else "CHECK"))
        else:
            rows.append(("picture sync", "not run (--sync N)", "-"))
        if "audio_lag_10ms" in res:
            rows.append(("audio vs cut", f"lag {res['audio_lag_10ms']} x10 ms, corr {res['audio_corr']}", "pass" if res["audio_lag_10ms"] == 0 else "CHECK"))
        rows.append(("audio vs script", res.get("asr_check", "not run (--asr)"), "-"))
        say("qa", f.name)
        for a, b, c in rows:
            print(f"         {a:20s} {b:34s} {c}")

    def _asr_check(self, f):
        import difflib
        w = self.p / "work"
        sh(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(w / "final.16k.wav")], check=True)
        sh([sys.executable, str(ROOT / "tools/window_asr.py"), str(w / "final.16k.wav"), str(w / "final.win.json"), "14", "10"], log=w / "final_win.log")
        norm = lambda t: re.sub(r"[^\w-]", "", t.lower())  # noqa: E731
        a = [norm(x) for x in (self.p / "script.txt").read_text(encoding="utf8").split()]
        b = [x for x in (norm(w_["text"]) for w_ in json.loads((w / "final.win.json").read_text())["words"]) if x]
        return f"{100 * difflib.SequenceMatcher(None, a, b, autojunk=False).ratio():.0f}% word match (ASR noise included)"

    def peek(self):
        at = self.o.get("at") or "1,10,30,50,70"
        shutil.rmtree(self.p / "snapshots", ignore_errors=True)
        r = sh([str(self.hf), "snapshot", "--at", at, "--no-end"], cwd=self.p)
        sheet = sorted((self.p / "snapshots").glob("contact-sheet*.jpg"))
        say("peek", f"{len(sheet)} contact sheet(s): " + ", ".join(str(s.relative_to(ROOT)) for s in sheet) if sheet else r.stderr[-300:])

    def ship(self):
        need(self.share, "run encode first")
        dst = ROOT / "exports" / self.slug
        dst.mkdir(parents=True, exist_ok=True)
        shutil.copy(self.share, dst / self.share.name)
        h = sh(["sha256sum", str(dst / self.share.name)]).stdout.split()[0]
        say("ship", f"{dst.relative_to(ROOT)}/{self.share.name} sha256 {h}")


def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0] in ("-h", "--help"):
        raise SystemExit(__doc__)
    proj, rest = a[0], a[1:]
    opt = {"force": "--force" in rest, "skip_audio": "--skip-audio" in rest, "asr": "--asr" in rest}
    stages, i = [], 0
    while i < len(rest):
        t = rest[i]
        if t in ("--version", "--sync", "--at") and i + 1 < len(rest):
            opt[t[2:]] = int(rest[i + 1]) if t != "--at" else rest[i + 1]
            i += 2
        elif t == "--takes":
            opt["takes"] = [x for x in rest[i + 1:] if not x.startswith("--")]
            i += 1 + len(opt["takes"])
        elif t.startswith("--"):
            i += 1
        else:
            stages += PRESETS.get(t, [t])
            i += 1
    if any(s in ("qa", "encode", "peek", "ship") for s in stages) and not any(s == "render" for s in stages):
        opt["reuse"] = True  # act on the newest existing render instead of a new version
    r = Run(proj, opt)
    for s in stages:
        if not hasattr(r, s) or s.startswith("_"):
            raise SystemExit(f"unknown stage {s!r}\n{__doc__}")
        getattr(r, s)()


if __name__ == "__main__":
    main()
