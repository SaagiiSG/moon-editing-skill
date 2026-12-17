"""Number-driven cards: a counting stat, a speedometer, a milestone line, a streak calendar."""
import math

from ..kit import TL, esc, icon, num
from .base import Themed


class BigNumber(Themed):
    type = "big_number"
    title = "Stat"
    group = "Numbers"
    description = ("One huge number that counts up, a delta chip that pops after it lands, and a row of growth bars underneath. "
                   "For 'it went from nothing to this'. Prefix and suffix make it money, percent or multiplier.")
    min_dur = 3.4
    beats = ("count", "delta")
    defaults = {"title": "Revenue", "kicker": "last 90 days", "value": 12400, "prefix": "$", "suffix": "", "decimals": 0,
                "caption": "from zero, one client at a time", "delta": "+340%", "bars": None, "icon": "trend"}

    def _bars(self):
        b = self.p["bars"]
        if b:
            return b
        n = 14
        return [round(0.14 + 0.82 * (i / (n - 1)) ** 1.7 + 0.05 * math.sin(i * 2.3), 3) for i in range(n)]

    def _final(self):
        p = self.p
        s = f"{float(p['value']):,.{int(p['decimals'])}f}"
        return p["prefix"] + s + p["suffix"]

    def body(self):
        p = self.p
        fin = self._final()
        size = min(220, int(800 / (max(len(fin), 3) * 0.6)))
        start = p["prefix"] + f"{0:.{int(p['decimals'])}f}" + p["suffix"]
        bars = "".join(f'<i style="flex:1;height:{int(150 * h)}px;border-radius:10px 10px 4px 4px;background:var({"--accent" if k == len(self._bars()) - 1 else "--soft"})"></i>'
                       for k, h in enumerate(self._bars()))
        top = 92 + int(size * 1.06) + 6
        return (f'<div class="t-abs" style="left:48px;right:48px;top:34px;display:flex;justify-content:space-between;align-items:center">'
                f'<div class="t-k" id="{self.i("kick")}">{esc(p["kicker"])}</div>'
                f'<div class="t-chip" id="{self.i("delta")}">{icon(p["icon"], 28, 2.6)}<span>{esc(p["delta"])}</span></div></div>'
                f'<div class="t-h t-nw t-abs" id="{self.i("num")}" style="left:44px;top:92px;font-size:calc({size}px*min(var(--k-display),1));">{esc(start)}</div>'
                f'<div class="t-b t-abs" id="{self.i("cap")}" style="left:48px;top:{top}px;font-size:36px;color:var(--muted)">{esc(p["caption"])}</div>'
                f'<div class="t-abs" id="{self.i("bars")}" style="left:48px;right:48px;bottom:34px;height:150px;display:flex;align-items:flex-end;gap:12px">{bars}</div>')

    def times(self, ctx):
        t = self.beat(ctx, "count", 0.15)
        return {"t": t, "delta": self.beat(ctx, "delta", 1.95), "land": t + 0.1 + 1.5 * self.pace}

    def timeline(self, ctx):
        p, T, k = self.p, TL(), self.times(ctx)
        t = k["t"]
        T.frm(self.q("kick"), {"y": -12, "opacity": 0, "duration": .3, "ease": "power2.out"}, t)
        T.frm(self.q("num"), {"opacity": 0, "y": 26, "duration": .35, "ease": "power3.out"}, t + .1)
        T.count(self.q("num"), 0, float(p["value"]), t + .1, 1.5 * self.pace, int(p["decimals"]), p["prefix"], p["suffix"], "power3.out")
        T.frm(self.q("cap"), {"opacity": 0, "y": 18, "duration": .4, "ease": "power3.out"}, t + .55)
        T.frm(self.q("bars") + " i", {"scaleY": 0, "transformOrigin": "50% 100%", "duration": .5, "ease": "back.out(1.4)", "stagger": .05}, t + .3)
        T.fromto(self.q("num"), {"scale": 1}, {"scale": 1.05, "transformOrigin": "0% 50%", "duration": .18, "ease": "power2.out", "yoyo": True, "repeat": 1}, k["land"])
        T.frm(self.q("delta"), {"opacity": 0, "scale": .6, "transformOrigin": "100% 50%", "duration": .35, "ease": "back.out(2)"}, k["delta"])
        return T.lines

    def sfx(self, ctx):
        k = self.times(ctx)
        return [("tick", k["t"] + 0.1 + 0.12 * j, -36) for j in range(0, 12)] + [("ding", k["land"], -26), ("pop", k["delta"], -26)]


class Gauge(Themed):
    type = "gauge"
    title = "Speed"
    group = "Numbers"
    description = ("A speedometer: the needle revs to the top, falls back and settles on the value while the arc fills and the readout counts. "
                   "For 'how fast / how much' with one number.")
    min_dur = 3.0
    beats = ("go",)
    defaults = {"title": "Speed", "value": 87, "max": 100, "decimals": 0, "suffix": "%", "label": "faster than before",
                "min_label": "slow", "max_label": "fast"}
    CX, CY, R = 448, 340, 270

    def own_js(self):
        return r"""function mgGauge(id,fromA,toA,t0,dur,ease,max,dec,suf,cx,cy){const g={a:fromA},n=$('#'+id+'-needle'),f=$('#'+id+'-fill'),r=$('#'+id+'-read');
  tl.to(g,{a:toA,duration:dur,ease:ease,onUpdate(){n.setAttribute('transform','rotate('+g.a+' '+cx+' '+cy+')');f.style.strokeDashoffset=String(1-(g.a+90)/180);
  r.textContent=Math.max(0,(max*(g.a+90)/180)).toFixed(dec)+suf}},t0)}
"""

    def body(self):
        p, cx, cy, R = self.p, self.CX, self.CY, self.R
        d = f"M{cx - R},{cy} A{R},{R} 0 0 1 {cx + R},{cy}"
        ticks = ""
        for k in range(21):
            a = math.pi * (1 - k / 20)
            r1, r2 = (R - 46, R - 70) if k % 5 == 0 else (R - 46, R - 58)
            ticks += (f'<line x1="{cx + r1 * math.cos(a):.1f}" y1="{cy - r1 * math.sin(a):.1f}" x2="{cx + r2 * math.cos(a):.1f}" '
                      f'y2="{cy - r2 * math.sin(a):.1f}" stroke="var(--muted)" stroke-width="{5 if k % 5 == 0 else 3}" stroke-linecap="round" opacity=".7"/>')
        return (f'<svg class="t-abs" style="left:0;top:0" width="896" height="582" viewBox="0 0 896 582" fill="none">'
                f'<path d="{d}" stroke="var(--line)" stroke-width="34" stroke-linecap="round"/>'
                f'<path id="{self.i("fill")}" d="{d}" pathLength="1" stroke="var(--accent)" stroke-width="34" stroke-linecap="round" style="stroke-dasharray:1;stroke-dashoffset:1"/>'
                f'<g id="{self.i("ticks")}">{ticks}</g>'
                f'<g id="{self.i("needle")}" transform="rotate(-90 {cx} {cy})"><path d="M{cx},{cy} L{cx},{cy - R + 92}" stroke="var(--ink)" stroke-width="12" stroke-linecap="round"/>'
                f'<circle cx="{cx}" cy="{cy}" r="30" fill="var(--ink)"/><circle cx="{cx}" cy="{cy}" r="11" fill="var(--card)"/></g></svg>'
                f'<div class="t-k t-abs" style="left:{cx - R - 60}px;top:{cy + 30}px;width:120px;text-align:center">{esc(p["min_label"])}</div>'
                f'<div class="t-k t-abs" style="left:{cx + R - 60}px;top:{cy + 30}px;width:120px;text-align:center">{esc(p["max_label"])}</div>'
                f'<div class="t-h t-nw t-abs" id="{self.i("read")}" style="left:0;right:0;top:{cy + 40}px;text-align:center;font-size:calc(112px*min(var(--k-display),1))">0{esc(p["suffix"])}</div>'
                f'<div class="t-b t-abs" style="left:0;right:0;top:{cy + 168}px;text-align:center;font-size:34px;color:var(--muted)">{esc(p["label"])}</div>')

    def times(self, ctx):
        return {"t": self.beat(ctx, "go", 0.3)}

    def timeline(self, ctx):
        p, T, t = self.p, TL(), self.times(ctx)["t"]
        ang = -90 + 180 * min(1.0, float(p["value"]) / float(p["max"]))
        T.frm(self.q("ticks") + " line", {"opacity": 0, "duration": .2, "stagger": .025}, t - 0.1)
        T.raw(f"mgGauge('{self.id}',-90,90,{num(t)},{num(.55 * self.pace)},'power2.in',{num(p['max'])},{int(p['decimals'])},{_q(p['suffix'])},{self.CX},{self.CY});")
        T.raw(f"mgGauge('{self.id}',90,{num(ang)},{num(t + .55 * self.pace)},{num(1.0 * self.pace)},'back.out(1.5)',{num(p['max'])},{int(p['decimals'])},{_q(p['suffix'])},{self.CX},{self.CY});")
        return T.lines

    def sfx(self, ctx):
        t = self.times(ctx)["t"]
        return [("tick", t + 0.05 * j, -36) for j in range(0, 10)] + [("ding", t + 1.35 * self.pace, -26)]


def _q(s):
    return "'" + str(s).replace("\\", "\\\\").replace("'", "\\'") + "'"


class Roadmap(Themed):
    type = "roadmap"
    title = "Journey"
    group = "Numbers"
    description = ("A milestone line: the line fills left to right and each dot pops with a big label above and a caption below. "
                   "The last stop is the accent one. For 'day 1 to now' stories.")
    min_dur = 4.2
    beats = ("m0", "m1", "m2", "m3", "m4")
    defaults = {"title": "Journey", "kicker": "how it went",
                "stops": [{"when": "Day 1", "what": "first prompt"}, {"when": "Month 3", "what": "first client"},
                          {"when": "Year 1", "what": "real business"}, {"when": "Now", "what": "building in public"}]}

    LX0, LX1, LY = 124, 772, 292

    def _xs(self):
        n = len(self.p["stops"])
        return [self.LX0 + (self.LX1 - self.LX0) * (i / (n - 1) if n > 1 else 0.5) for i in range(n)]

    def body(self):
        p, xs = self.p, self._xs()
        n = len(xs)
        fs = {2: 80, 3: 74, 4: 62, 5: 50}.get(n, 44)
        cw = int((self.LX1 - self.LX0) / max(n - 1, 1)) - 14
        fs = min(fs, int(max(cw, 200) / (max(len(st["when"]) for st in p["stops"]) * 0.62)))  # the longest label must fit its slot
        edge = lambda x: int(min(max(cw, 200), 2 * (x - 14), 2 * (896 - 14 - x)))  # noqa: E731  label boxes never leave the card
        s = (f'<div class="t-k t-abs" style="left:48px;top:34px" id="{self.i("kick")}">{esc(p["kicker"])}</div>'
             f'<div class="t-abs" style="left:{self.LX0}px;top:{self.LY - 4}px;width:{self.LX1 - self.LX0}px;height:8px;border-radius:4px;background:var(--line)"></div>'
             f'<div class="t-abs" id="{self.i("fill")}" style="left:{self.LX0}px;top:{self.LY - 4}px;width:{self.LX1 - self.LX0}px;height:8px;border-radius:4px;background:var(--accent);transform-origin:0 50%"></div>')
        for k, (x, st) in enumerate(zip(xs, p["stops"])):
            last = k == n - 1
            d = 66 if last else 46
            s += (f'<div class="t-abs" id="{self.i(f"s{k}")}" style="left:0;top:0;width:896px;height:582px">'
                  f'<div class="t-h t-nw t-abs" style="left:{x - edge(x) / 2:.0f}px;width:{edge(x)}px;top:{self.LY - 112}px;text-align:center;text-transform:none;font-size:calc({fs}px*min(var(--k-display),1));'
                  f'color:var({"--accent" if last else "--ink"})">{esc(st["when"])}</div>'
                  f'<div class="t-abs" style="left:{x - d / 2:.0f}px;top:{self.LY - d / 2:.0f}px;width:{d}px;height:{d}px;border-radius:50%;'
                  f'background:var({"--accent" if last else "--card"});border:8px solid var(--accent)"></div>'
                  f'<div class="t-b t-abs" style="left:{x - min(cw, edge(x)) / 2:.0f}px;width:{min(cw, edge(x))}px;top:{self.LY + 56}px;text-align:center;font-size:30px;line-height:1.25;color:var(--muted)">{esc(st["what"])}</div></div>')
        return s

    def times(self, ctx):
        n = len(self.p["stops"])
        return [self.beat(ctx, f"m{k}", 0.3 + 0.95 * k) for k in range(n)]

    def timeline(self, ctx):
        T, ts, n = TL(), self.times(ctx), len(self.p["stops"])
        T.frm(self.q("kick"), {"opacity": 0, "y": -10, "duration": .3}, ts[0])
        for k, t in enumerate(ts):
            T.fromto(self.q(f"s{k}"), {"opacity": 0, "y": 18}, {"opacity": 1, "y": 0, "duration": .4, "ease": "back.out(1.6)"}, t)
            if k:
                (T.fromto if k == 1 else T.to)(self.q("fill"), *([{"scaleX": 0}] if k == 1 else []), {"scaleX": round(k / (n - 1), 4), "duration": max(.3, ts[k] - ts[k - 1] - .1), "ease": "power2.inOut"}, ts[k - 1] + .1)
        return T.lines

    def sfx(self, ctx):
        return [("pop", t, -28) for t in self.times(ctx)[:-1]] + [("ding", self.times(ctx)[-1], -26)]


class Calendar(Themed):
    type = "calendar"
    title = "Streak"
    group = "Numbers"
    description = ("A month grid where the days fill in faster and faster while a counter ticks up beside it. "
                   "For consistency: 'every single day for N days'.")
    min_dur = 3.6
    beats = ("go",)
    defaults = {"title": "Streak", "month": "March", "first_weekday": 5, "days": 31, "from": 3, "to": 23, "label": "day streak"}

    def body(self):
        p = self.p
        wd = "".join(f'<div class="t-k" style="width:56px;text-align:center;font-size:20px">{c}</div>' for c in "MTWTFSS")
        cells = ""
        fills = ""
        for d in range(1, int(p["days"]) + 1):
            idx = int(p["first_weekday"]) + d - 1
            x, y = (idx % 7) * 64, (idx // 7) * 64
            cells += (f'<div class="t-abs t-b" style="left:{x}px;top:{y}px;width:56px;height:56px;border-radius:50%;display:flex;align-items:center;justify-content:center;'
                      f'font-size:22px;font-weight:600;color:var(--muted)">{d}</div>')
            if p["from"] <= d <= p["to"]:
                last = d == p["to"]
                fills += (f'<b id="{self.i(f"d{d}")}" class="t-abs t-b" style="left:{x}px;top:{y}px;width:56px;height:56px;border-radius:50%;display:flex;align-items:center;'
                          f'justify-content:center;font-size:22px;font-weight:800;background:var({"--accent2" if last else "--accent"});color:var({"--on2" if last else "--on"})">{d}</b>')
        return (f'<div class="t-abs" style="left:48px;top:30px;width:448px">'
                f'<div class="t-h t-nw" id="{self.i("month")}" style="font-size:calc(54px*min(var(--k-display),1));margin-bottom:14px">{esc(p["month"])}</div>'
                f'<div style="display:flex;gap:8px;margin-bottom:6px">{wd}</div>'
                f'<div style="position:relative;height:{6 * 64}px">{cells}{fills}</div></div>'
                f'<div class="t-abs" style="left:536px;top:100px;width:330px;text-align:left">'
                f'<div class="t-h t-nw" id="{self.i("count")}" style="font-size:calc(210px*min(var(--k-display),1));color:var(--accent);line-height:1">0</div>'
                f'<div class="t-k" style="margin-top:12px;font-size:calc(30px*var(--k-accent))">{esc(p["label"])}</div></div>')

    def times(self, ctx):
        p = self.p
        t = self.beat(ctx, "go", 0.3)
        days = list(range(p["from"], p["to"] + 1))
        amount = 1.8 * self.pace
        starts = [t + amount * (i / max(len(days) - 1, 1)) ** 1.8 for i in range(len(days))]
        return {"t": t, "days": days, "starts": starts, "amount": amount}

    def timeline(self, ctx):
        T, k = TL(), self.times(ctx)
        T.frm(self.q("month"), {"opacity": 0, "x": -20, "duration": .35}, k["t"] - 0.15)
        for d, s in zip(k["days"], k["starts"]):
            T.frm(self.q(f"d{d}"), {"scale": 0, "opacity": 0, "duration": .22, "ease": "back.out(2.2)"}, round(s, 3))
        T.raw(f"mgSteps($('{self.q('count')}'),{[round(s - k['t'] + 0.12, 3) for s in k['starts']]},{num(k['t'])},{num(k['amount'] + 0.4)},'');")
        T.fromto(self.q("count"), {"scale": 1}, {"scale": 1.07, "transformOrigin": "0% 50%", "duration": .2, "yoyo": True, "repeat": 1, "ease": "power2.out"}, k["t"] + k["amount"] + 0.2)
        return T.lines

    def sfx(self, ctx):
        k = self.times(ctx)
        return [("tick", s, -38) for s in k["starts"][::2]] + [("ding", k["t"] + k["amount"] + 0.2, -26)]
