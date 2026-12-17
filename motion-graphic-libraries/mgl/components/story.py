"""Idea-shaped cards: a pipeline, a slot machine that lands on the word, a pull quote."""
from ..kit import TL, esc, icon
from .base import Themed


class Flow(Themed):
    type = "flow"
    title = "Flow"
    group = "Ideas"
    description = ("Three or four steps as nodes: each pops in, an arrow draws to the next with a pulse running along it, "
                   "and the last node fills with the accent and gets a check. For 'how it works' and 'idea to result'.")
    min_dur = 4.4
    beats = ("n0", "n1", "n2", "n3")
    defaults = {"title": "How it works", "nodes": [{"icon": "mic", "label": "Ramble", "sub": "5 min"},
                                                     {"icon": "scissors", "label": "AI edit", "sub": "1 command"},
                                                     {"icon": "rocket", "label": "Post", "sub": "today"}]}
    CY = 262

    def _geo(self):
        n = len(self.p["nodes"])
        w = 214 if n <= 3 else 156
        g = (800 - n * w) / (n - 1)
        return n, w, g, [48 + k * (w + g) for k in range(n)]

    def body(self):
        n, w, g, xs = self._geo()
        fs = 31 if n <= 3 else 25
        s = ""
        for k, nd in enumerate(self.p["nodes"][:4]):
            last = k == n - 1
            bg, fg, bd = ("var(--accent)", "var(--on)", "var(--accent)") if last else ("var(--card)", "var(--ink)", "var(--line)")
            s += (f'<div id="{self.i(f"n{k}")}" class="t-abs" style="left:{xs[k]:.0f}px;top:{self.CY - 112}px;width:{w}px;height:224px;border-radius:38px;background:{bg};color:{fg};'
                  f'border:3px solid {bd};box-shadow:0 14px 30px rgba(0,0,0,.1);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px">'
                  f'<span style="color:var({"--on" if last else "--accent"})">{icon(nd["icon"], 78, 2.1)}</span>'
                  f'<span class="t-b t-nw" style="font-weight:800;font-size:{fs}px">{esc(nd["label"])}</span>'
                  + (f'<span id="{self.i("ck")}" class="t-abs" style="right:-18px;top:-18px;width:48px;height:48px;border-radius:50%;background:var(--good);color:#fff;border:4px solid var(--card);display:flex;align-items:center;justify-content:center">{icon("check", 26, 3.4)}</span>' if last else "")
                  + '</div>'
                  f'<div id="{self.i(f"sub{k}")}" class="t-b t-abs t-nw" style="left:{xs[k] - 20:.0f}px;width:{w + 40}px;top:{self.CY + 128}px;text-align:center;font-size:27px;color:var(--muted)">{esc(nd.get("sub", ""))}</div>')
        for k in range(n - 1):
            x1, x2 = xs[k] + w + 10, xs[k + 1] - 10
            s += (f'<svg class="t-abs" style="left:0;top:0" width="896" height="582" viewBox="0 0 896 582" fill="none">'
                  f'<path id="{self.i(f"l{k}")}" d="M{x1:.0f},{self.CY} L{x2 - 6:.0f},{self.CY}" pathLength="1" stroke="var(--ink)" stroke-width="6" stroke-linecap="butt" style="stroke-dasharray:1;stroke-dashoffset:1"/>'
                  f'<path id="{self.i(f"h{k}")}" d="M{x2 - 20:.0f},{self.CY - 14} L{x2:.0f},{self.CY} L{x2 - 20:.0f},{self.CY + 14}" stroke="var(--ink)" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" opacity="0"/>'
                  f'<circle id="{self.i(f"p{k}")}" cx="{x1:.0f}" cy="{self.CY}" r="10" fill="var(--accent2)" opacity="0"/></svg>')
        return s

    def times(self, ctx):
        return [self.beat(ctx, f"n{k}", 0.3 + 1.1 * k) for k in range(len(self.p["nodes"][:4]))]

    def timeline(self, ctx):
        T, ts = TL(), self.times(ctx)
        n, w, g, xs = self._geo()
        for k, t in enumerate(ts):
            T.fromto(self.q(f"n{k}"), {"scale": .65, "opacity": 0, "y": 20}, {"scale": 1, "opacity": 1, "y": 0, "duration": .45, "ease": "back.out(1.7)"}, t)
            T.frm(self.q(f"sub{k}"), {"opacity": 0, "y": 10, "duration": .3}, t + .25)
            if k < n - 1:
                d = ts[k + 1] - t if k + 1 < len(ts) else 1.0
                dl = max(.35, min(.55, d - .45))
                T.to(self.q(f"l{k}"), {"strokeDashoffset": 0, "duration": round(dl, 3), "ease": "power2.inOut"}, t + .4)
                T.set(self.q(f"p{k}"), {"opacity": 1, "x": 0}, round(t + .4, 3))
                T.to(self.q(f"p{k}"), {"x": round(g - 20, 1), "duration": round(dl, 3), "ease": "power2.inOut"}, round(t + .4, 3))
                T.set(self.q(f"p{k}"), {"opacity": 0}, round(t + .4 + dl, 3))
                T.to(self.q(f"h{k}"), {"opacity": 1, "duration": .12}, round(t + .4 + dl - .1, 3))
        T.frm(self.q("ck"), {"scale": 0, "duration": .35, "ease": "back.out(2.6)"}, ts[-1] + .35)
        T.fromto(self.q(f"n{n - 1}"), {"scale": 1}, {"scale": 1.06, "duration": .2, "yoyo": True, "repeat": 1, "ease": "power2.out"}, ts[-1] + .5)
        return T.lines

    def sfx(self, ctx):
        ts = self.times(ctx)
        return [("pop", t, -28) for t in ts[:-1]] + [("tick", t + .45, -34) for t in ts[:-1]] + [("ding", ts[-1] + .3, -26)]


class SlotWords(Themed):
    type = "slot_words"
    title = "Slot"
    group = "Ideas"
    description = ("A slot machine for words: a strip of options spins and lands on the one that matters, which fills with the accent colour. "
                   "For 'not this, THIS' and 'I am a ___'.")
    min_dur = 4.0
    beats = ("spin",)
    defaults = {"title": "Slot", "prefix": "I'm not an editor, I'm a", "words": ["editor", "designer", "analyst", "coder", "creator"], "suffix": "every single day"}
    H = 190

    def body(self):
        p = self.p
        cells = ""
        n = len(p["words"])
        for k, wd in enumerate(p["words"]):
            last = k == n - 1
            cells += (f'<div style="height:{self.H}px;display:flex;align-items:center;justify-content:center;'
                      f'{"background:var(--accent);color:var(--on)" if last else ""}"><span class="t-h t-nw" style="font-size:calc(110px*min(var(--k-display),1))">{esc(wd)}</span></div>')
        return (f'<div class="t-b t-abs" style="left:56px;right:56px;top:106px;font-size:46px;font-weight:600;color:var(--muted)" id="{self.i("pre")}">{esc(p["prefix"])}</div>'
                f'<div class="t-abs" style="left:56px;top:196px;width:784px;height:{self.H}px;border-radius:36px;background:var(--bg);border:4px solid var(--line);overflow:hidden">'
                f'<div id="{self.i("strip")}" class="t-abs" style="left:0;right:0;top:0">{cells}</div>'
                f'<div id="{self.i("sh1")}" class="t-abs" style="left:0;right:0;top:0;height:54px;background:linear-gradient(var(--bg),transparent);pointer-events:none"></div>'
                f'<div id="{self.i("sh2")}" class="t-abs" style="left:0;right:0;bottom:0;height:54px;background:linear-gradient(transparent,var(--bg));pointer-events:none"></div></div>'
                f'<div id="{self.i("suf")}" class="t-b t-abs" style="left:56px;right:56px;top:450px;font-size:48px;font-weight:700">{esc(p["suffix"])}</div>')

    def times(self, ctx):
        t = self.beat(ctx, "spin", 0.4)
        d = 2.3 * self.pace
        n = len(self.p["words"])
        ticks = []
        for i in range(1, n):
            f = (i - 0.5) / (n - 1)
            tau = 1 - (1 - f) ** (1 / 3)
            ticks.append(t + d * tau)
        return {"t": t, "d": d, "ticks": ticks}

    def timeline(self, ctx):
        T, k, n = TL(), self.times(ctx), len(self.p["words"])
        T.frm(self.q("pre"), {"opacity": 0, "y": 16, "duration": .35}, k["t"] - .2)
        T.fromto(self.q("strip"), {"y": 0}, {"y": -(n - 1) * self.H, "duration": round(k["d"], 3), "ease": "power3.out"}, k["t"])
        T.to(self.q("sh1"), {"opacity": 0, "duration": .25}, round(k["t"] + k["d"] - .1, 3))
        T.to(self.q("sh2"), {"opacity": 0, "duration": .25}, round(k["t"] + k["d"] - .1, 3))
        T.frm(self.q("suf"), {"opacity": 0, "y": 18, "duration": .4, "ease": "power3.out"}, round(k["t"] + k["d"] + .1, 3))
        return T.lines

    def sfx(self, ctx):
        k = self.times(ctx)
        return [("tick", t, -32) for t in k["ticks"]] + [("ding", k["t"] + k["d"], -26)]


class Quote(Themed):
    type = "quote"
    title = "Quote"
    group = "Ideas"
    description = ("A pull quote: the quote mark pops, the words come up one by one, a highlighter sweeps under the key phrase, "
                   "and the speaker line slides in. For one sentence you want people to remember.")
    min_dur = 4.2
    beats = ("say",)
    defaults = {"title": "Quote", "text": "Hype fades. The skill stays. Start before you feel ready.", "mark": "The skill stays.",
                "who": "Your name", "role": "creator"}

    def body(self):
        p = self.p
        words = p["text"].split()
        mk = p["mark"].split()
        a = next((i for i in range(len(words)) if words[i:i + len(mk)] == mk), -1)
        out = ""
        for i, wd in enumerate(words):
            sp = f'<span class="w" style="display:inline-block;margin-right:.26em">{esc(wd)}</span>'
            if i == a:
                out += f'<span style="position:relative;display:inline-block;isolation:isolate"><i id="{self.i("mk")}" class="t-abs" style="left:-8px;right:-4px;bottom:2px;height:46%;background:var(--accent2);opacity:.55;border-radius:6px;z-index:-1;transform-origin:0 50%"></i>'
            out += sp
            if i == a + len(mk) - 1 and a >= 0:
                out += "</span>"
        return (f'<div id="{self.i("q")}" class="t-h t-abs" style="left:44px;top:26px;font-size:calc(190px*min(var(--k-display),1));line-height:1;color:var(--accent);text-transform:none">“</div>'
                f'<div id="{self.i("txt")}" class="t-h t-abs" style="left:56px;right:56px;top:160px;font-size:calc(64px*min(var(--k-display),1));line-height:1.1;text-transform:none">{out}</div>'
                f'<div id="{self.i("who")}" class="t-abs" style="left:56px;bottom:36px;display:flex;align-items:center;gap:20px">'
                f'<div style="width:66px;height:66px;border-radius:50%;background:var(--accent);color:var(--on);display:flex;align-items:center;justify-content:center;font-weight:800;font-size:30px">{esc(p["who"][:1])}</div>'
                f'<div><div class="t-b" style="font-weight:800;font-size:31px;line-height:1.1">{esc(p["who"])}</div><div class="t-b" style="font-size:25px;color:var(--muted)">{esc(p["role"])}</div></div></div>')

    def times(self, ctx):
        t = self.beat(ctx, "say", 0.3)
        n = len(self.p["text"].split())
        return {"t": t, "words": t + .3, "end": t + .3 + .11 * n * self.pace}

    def timeline(self, ctx):
        T, k = TL(), self.times(ctx)
        T.fromto(self.q("q"), {"scale": .5, "rotation": -12, "opacity": 0, "transformOrigin": "0% 100%"}, {"scale": 1, "rotation": 0, "opacity": 1, "duration": .45, "ease": "back.out(2)"}, k["t"])
        T.frm(self.q("txt") + " .w", {"opacity": .12, "y": 14, "duration": .3, "ease": "power2.out", "stagger": round(.11 * self.pace, 3)}, k["words"])
        T.fromto(self.q("mk"), {"scaleX": 0}, {"scaleX": 1, "duration": .55, "ease": "power3.inOut"}, round(k["end"] + .1, 3))
        T.frm(self.q("who"), {"opacity": 0, "x": -24, "duration": .4, "ease": "power3.out"}, round(k["end"] + .3, 3))
        return T.lines

    def sfx(self, ctx):
        k = self.times(ctx)
        return [("pop", k["t"], -28), ("tap", k["end"] + .1, -28)]
