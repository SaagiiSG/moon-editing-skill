"""UI mock-ups that tell a story: a printed receipt, stacking notifications, a chat, a search, a checklist, a code diff."""
import re

from ..kit import TL, esc, icon
from .base import Themed

RULE = "border-top:3px dashed var(--paper-ink);opacity:.3"


class Receipt(Themed):
    type = "receipt"
    title = "Receipt"
    group = "Money and proof"
    description = ("A paper receipt that prints line by line, the total counts up, and a PAID stamp slams down with a little shake. "
                   "For 'here is what it cost / what I made'.")
    min_dur = 3.8
    beats = ("print", "stamp")
    defaults = {"title": "Receipt", "store": "Moon studio", "no": "0042", "currency": "$", "stamp": "PAID",
                "items": [{"n": "Claude", "p": 20}, {"n": "Editor", "p": 30}, {"n": "Fonts", "p": 0}, {"n": "Coffee", "p": 4.5}]}

    def _total(self):
        return sum(float(i["p"]) for i in self.p["items"])

    def _money(self, v):
        return f"{self.p['currency']}{v:,.2f}"

    def body(self):
        p = self.p
        if len(p["items"]) > 5:
            raise SystemExit(f"{self.id}: receipt holds at most 5 items")
        rh = 46 if len(p["items"]) <= 4 else 38
        rows = "".join(f'<div class="t-m" style="display:flex;align-items:flex-end;font-size:27px;height:{rh}px;line-height:{rh}px"><span>{esc(i["n"])}</span>'
                       f'<span style="flex:1;border-bottom:3px dotted var(--paper-ink);opacity:.3;margin:0 10px {rh // 4 + 1}px"></span><span>{esc(self._money(float(i["p"])))}</span></div>'
                       for i in p["items"])
        w, teeth = 540, 27
        zig = "M0,0 H540 " + " ".join(f"L{w - 20 * k - 10},14 L{w - 20 * (k + 1)},0" for k in range(teeth)) + " Z"
        return (f'<div class="t-abs" id="{self.i("paper")}" style="left:178px;top:18px;width:{w}px;filter:drop-shadow(0 16px 26px rgba(0,0,0,.18))">'
                f'<div id="{self.i("sheet")}"><div style="background:var(--paper);color:var(--paper-ink);padding:28px 36px 30px">'
                f'<div class="t-k" style="text-align:center;color:var(--paper-ink);opacity:.65;font-size:calc(22px*var(--k-accent))">receipt · no. {esc(p["no"])}</div>'
                f'<div class="t-h t-nw" style="text-align:center;font-size:calc(46px*min(var(--k-display),1));margin:6px 0 14px">{esc(p["store"])}</div>'
                f'<div style="{RULE}"></div><div style="padding:10px 0 4px">{rows}</div><div style="{RULE}"></div>'
                f'<div style="display:flex;align-items:baseline;justify-content:space-between;margin-top:16px">'
                f'<span class="t-h" style="font-size:calc(38px*min(var(--k-display),1))">total</span>'
                f'<span class="t-h t-nw" id="{self.i("tot")}" style="font-size:calc(60px*min(var(--k-display),1))">{esc(self._money(0))}</span></div><div style="height:84px"></div></div>'
                f'<svg width="{w}" height="14" viewBox="0 0 {w} 14" style="display:block"><path d="{zig}" style="fill:var(--paper)"/></svg></div>'
                f'<div id="{self.i("stamp")}" class="t-h t-nw t-abs" style="right:40px;bottom:30px;border:7px solid var(--stamp);color:var(--stamp);border-radius:14px;'
                f'padding:2px 24px 6px;font-size:calc(58px*min(var(--k-display),1));transform:rotate(-10deg);background:transparent">{esc(p["stamp"])}</div></div>')

    def times(self, ctx):
        t = self.beat(ctx, "print", 0.3)
        d = 1.5 * self.pace
        return {"t": t, "d": d, "stamp": self.beat(ctx, "stamp", 0.3 + d + 0.7 * self.pace)}

    def timeline(self, ctx):
        T, k = TL(), self.times(ctx)
        n = 26
        T.fromto(self.q("sheet"), {"clipPath": "inset(0px 0px 100% 0px)"}, {"clipPath": "inset(0px 0px 0% 0px)", "duration": k["d"], "ease": f"steps({n})"}, k["t"])
        T.count(self.q("tot"), 0, self._total(), k["t"] + k["d"] - 0.1, 0.6, 2, self.p["currency"], "", "power2.out")
        T.fromto(self.q("stamp"), {"scale": 2.6, "opacity": 0}, {"scale": 1, "opacity": 1, "duration": .16, "ease": "power4.in"}, k["stamp"])
        T.fromto(self.q("paper"), {"x": 0}, {"x": 7, "duration": .045, "yoyo": True, "repeat": 3, "ease": "none"}, k["stamp"] + .16)
        return T.lines

    def sfx(self, ctx):
        k = self.times(ctx)
        return [("key", k["t"] + k["d"] * j / 13, -33) for j in range(13)] + [("tap", k["stamp"] + .14, -22)]


class Notifications(Themed):
    type = "notifications"
    title = "Notifications"
    group = "Money and proof"
    description = ("Phone-style banners drop in one after another and push the older ones down into a stack. "
                   "For social proof, money coming in, replies piling up.")
    min_dur = 4.0
    beats = ("n0", "n1", "n2", "n3")
    defaults = {"title": "Today", "items": [
        {"icon": "dollar", "app": "stripe", "title": "Payment received", "text": "+$497.00 from a new client", "time": "now"},
        {"icon": "user", "app": "instagram", "title": "12 new followers", "text": "your last reel is moving", "time": "1m"},
        {"icon": "mail", "app": "inbox", "title": "Can we work together?", "text": "saw your video this morning", "time": "4m"},
        {"icon": "heart", "app": "youtube", "title": "Someone liked your comment", "text": "and 38 others", "time": "9m"}]}
    SLOT, H = 124, 112

    def body(self):
        s = ""
        for k, it in enumerate(self.p["items"][:4]):
            col, on = ("--accent", "--on") if k % 2 == 0 else ("--accent2", "--on2")
            s += (f'<div id="{self.i(f"b{k}")}" class="t-abs" style="left:48px;top:30px;width:800px;height:{self.H}px;border-radius:28px;background:var(--card);'
                  f'border:2px solid var(--line);box-shadow:0 16px 36px rgba(0,0,0,.14);display:flex;align-items:center;gap:22px;padding:0 24px;'
                  f'transform-origin:50% 0%;z-index:{10 - k}">'
                  f'<div style="width:68px;height:68px;border-radius:20px;background:var({col});color:var({on});display:flex;align-items:center;justify-content:center;flex:none">{icon(it["icon"], 38, 2.4)}</div>'
                  f'<div style="flex:1;min-width:0"><div style="display:flex;justify-content:space-between"><span class="t-k" style="font-size:calc(22px*var(--k-accent))">{esc(it["app"])}</span>'
                  f'<span class="t-k" style="font-size:calc(22px*var(--k-accent))">{esc(it["time"])}</span></div>'
                  f'<div class="t-b t-nw" style="font-weight:800;font-size:31px;overflow:hidden;text-overflow:ellipsis;margin-top:2px">{esc(it["title"])}</div>'
                  f'<div class="t-b t-nw" style="font-size:25px;color:var(--muted);overflow:hidden;text-overflow:ellipsis">{esc(it["text"])}</div></div></div>')
        return s

    def times(self, ctx):
        return [self.beat(ctx, f"n{k}", 0.3 + 0.95 * k) for k in range(min(4, len(self.p["items"])))]

    def timeline(self, ctx):
        T, ts = TL(), self.times(ctx)
        for k, t in enumerate(ts):
            T.fromto(self.q(f"b{k}"), {"y": -160, "opacity": 0}, {"y": 0, "opacity": 1, "duration": .5, "ease": "back.out(1.25)"}, t)
            for j in range(k):
                age = k - j
                T.to(self.q(f"b{j}"), {"y": self.SLOT * age, "scale": round(max(1 - .025 * age, .9), 3), "opacity": round(max(1 - .1 * age, .55), 2),
                                       "duration": .45, "ease": "power3.out"}, t)
        return T.lines

    def sfx(self, ctx):
        return [("ding" if k == 0 else "pop", t, -26) for k, t in enumerate(self.times(ctx))]


class Chat(Themed):
    type = "chat"
    title = "Chat"
    group = "Money and proof"
    description = ("A two-sided chat: the typing dots bounce, then the bubble pops in. Question on the left, the answer in the accent colour on the right. "
                   "For 'someone asked me...' or a before/after conversation.")
    min_dur = 5.2
    beats = ("m0", "m1", "m2", "m3")
    defaults = {"title": "Messages", "msgs": [{"s": "l", "t": "Is AI just hype?"}, {"s": "r", "t": "Hype fades. The skill stays."},
                                              {"s": "l", "t": "So what do I do?"}, {"s": "r", "t": "Start today. Ship something small."}]}

    def body(self):
        s = '<div style="position:absolute;left:40px;right:40px;top:26px">'
        for k, m in enumerate(self.p["msgs"][:4]):
            left = m["s"] == "l"
            bub = ('background:var(--bg);border:2px solid var(--line);color:var(--ink);border-bottom-left-radius:10px' if left
                   else 'background:var(--accent);color:var(--on);border-bottom-right-radius:10px')
            dots = "".join(f'<i id="{self.i(f"d{k}{d}")}" style="width:14px;height:14px;border-radius:50%;background:var(--muted);display:block"></i>' for d in range(3))
            s += (f'<div style="position:relative;display:flex;justify-content:{"flex-start" if left else "flex-end"};margin-bottom:20px">'
                  f'<div id="{self.i(f"ty{k}")}" class="t-abs" style="{"left" if left else "right"}:0;top:0;height:64px;padding:0 24px;border-radius:30px;background:var(--bg);'
                  f'border:2px solid var(--line);display:flex;align-items:center;gap:8px">{dots}</div>'
                  f'<div id="{self.i(f"m{k}")}" class="t-b" style="max-width:620px;padding:16px 30px 19px;border-radius:32px;font-size:36px;font-weight:600;line-height:1.26;{bub}">{esc(m["t"])}</div></div>')
        return s + "</div>"

    def times(self, ctx):
        return [self.beat(ctx, f"m{k}", 0.9 + 1.3 * k) for k in range(min(4, len(self.p["msgs"])))]

    def timeline(self, ctx):
        T, ts = TL(), self.times(ctx)
        for k, t in enumerate(ts):
            left = self.p["msgs"][k]["s"] == "l"
            ty = t - 0.8 * self.pace
            T.fromto(self.q(f"ty{k}"), {"opacity": 0, "scale": .8, "transformOrigin": "0% 100%" if left else "100% 100%"}, {"opacity": 1, "scale": 1, "duration": .2, "ease": "back.out(2)"}, ty)
            for d in range(3):
                T.to(self.q(f"d{k}{d}"), {"y": -9, "duration": .22, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, ty + .1 + .11 * d)
            T.set(self.q(f"ty{k}"), {"opacity": 0}, t)
            T.fromto(self.q(f"m{k}"), {"opacity": 0, "y": 22, "scale": .9, "transformOrigin": "0% 100%" if left else "100% 100%"},
                     {"opacity": 1, "y": 0, "scale": 1, "duration": .3, "ease": "back.out(1.7)"}, t)
        return T.lines

    def sfx(self, ctx):
        return [("pop" if self.p["msgs"][k]["s"] == "l" else "tap", t, -28) for k, t in enumerate(self.times(ctx))]


class Search(Themed):
    type = "search"
    title = "Search"
    group = "Money and proof"
    description = ("A search bar types a query, three results slide in, and the first one gets the accent outline and a #1 badge. "
                   "For 'people are searching for this' or 'be the answer'.")
    min_dur = 4.0
    beats = ("type", "hit")
    defaults = {"title": "Search", "query": "how to edit videos with AI",
                "results": [{"site": "example.com", "title": "Edit a reel in one command", "snippet": "Talking head in, motion graphics out. No B-roll."},
                            {"site": "reelwiki.org", "title": "What is motion design?", "snippet": "A short history of moving type and charts."},
                            {"site": "toolshop.dev", "title": "10 editing apps compared", "snippet": "Prices, limits, and what they leave out."}]}

    def own_css(self):
        return ".t-caret{display:inline-block;width:5px;height:1.05em;background:var(--accent);margin-left:4px;vertical-align:-.15em}"

    def body(self):
        p = self.p
        s = (f'<div id="{self.i("bar")}" class="t-abs" style="left:48px;top:30px;width:800px;height:92px;border-radius:46px;background:var(--bg);border:3px solid var(--line);'
             f'display:flex;align-items:center;gap:20px;padding:0 34px;color:var(--accent)">{icon("search", 40, 2.6)}'
             f'<div class="t-b t-nw" style="font-size:38px;font-weight:600;color:var(--ink)"><span id="{self.i("q")}"></span><i class="t-caret"></i></div></div>')
        for k, r in enumerate(p["results"][:3]):
            top = 152 + k * 132
            s += (f'<div id="{self.i(f"r{k}")}" class="t-abs" style="left:48px;top:{top}px;width:800px;height:118px;border-radius:24px;padding:14px 26px;display:flex;gap:22px;align-items:center;'
                  f'background:{"var(--soft)" if k == 0 else "transparent"}">'
                  f'<div style="width:54px;height:54px;border-radius:50%;background:var({"--accent" if k == 0 else "--line"});flex:none"></div>'
                  f'<div style="min-width:0;flex:1"><div class="t-m t-nw" style="font-size:21px;color:var(--muted);font-weight:500">{esc(r["site"])}</div>'
                  f'<div class="t-b t-nw" style="font-size:33px;font-weight:800;color:var({"--ink" if k == 0 else "--accent"});overflow:hidden;text-overflow:ellipsis">{esc(r["title"])}</div>'
                  f'<div class="t-b t-nw" style="font-size:24px;color:var(--muted);overflow:hidden;text-overflow:ellipsis">{esc(r["snippet"])}</div></div></div>')
        s += (f'<div id="{self.i("hl")}" class="t-abs" style="left:42px;top:146px;width:812px;height:130px;border-radius:28px;border:5px solid var(--accent)"></div>'
              f'<div id="{self.i("badge")}" class="t-chip t-abs" style="right:62px;top:166px;font-size:26px">#1</div>')
        return s

    def times(self, ctx):
        t = self.beat(ctx, "type", 0.3)
        d = max(0.9, 0.07 * len(self.p["query"])) * self.pace
        return {"t": t, "d": d, "res": t + d + 0.25, "hit": self.beat(ctx, "hit", 0.3 + max(0.9, 0.07 * len(self.p["query"])) * self.pace + 1.45 * self.pace)}

    def timeline(self, ctx):
        T, k = TL(), self.times(ctx)
        T.frm(self.q("bar"), {"opacity": 0, "y": -22, "duration": .4, "ease": "power3.out"}, k["t"] - 0.15)
        T.type(self.q("q"), self.p["query"], k["t"] + 0.1, k["d"])
        n = len(self.p["results"][:3])
        for j in range(n):
            T.frm(self.q(f"r{j}"), {"opacity": 0, "y": 34, "duration": .4, "ease": "power3.out"}, round(k["res"] + .14 * j, 3))
        T.fromto(self.q("hl"), {"opacity": 0, "scale": 1.05}, {"opacity": 1, "scale": 1, "duration": .3, "ease": "power3.out"}, k["hit"])
        T.frm(self.q("badge"), {"opacity": 0, "scale": .4, "duration": .35, "ease": "back.out(2.4)"}, k["hit"] + .1)
        return T.lines

    def sfx(self, ctx):
        k = self.times(ctx)
        return [("key", k["t"] + 0.1 + 0.07 * j, -31) for j in range(0, len(self.p["query"]), 2)] + [("pop", k["res"], -28), ("ding", k["hit"] + .1, -26)]


class Checklist(Themed):
    type = "checklist"
    title = "Steps"
    group = "Money and proof"
    description = ("A short checklist where each box fills, the check draws itself, the item dims and a counter and progress bar advance. "
                   "For 'three steps' and 'what I did'.")
    min_dur = 4.0
    beats = ("c0", "c1", "c2", "c3")
    defaults = {"title": "3 steps", "kicker": "do this", "items": ["Pick one idea", "Record it raw", "Let AI edit it"]}

    def body(self):
        its = self.p["items"][:4]
        s = (f'<div class="t-k t-abs" style="left:48px;top:30px">{esc(self.p["kicker"])}</div>'
             f'<div class="t-chip soft t-abs" style="right:48px;top:24px;font-size:28px"><span id="{self.i("cnt")}">0</span><span>/{len(its)}</span></div>')
        for k, it in enumerate(its):
            top = 96 + k * 108
            s += (f'<div class="t-abs" style="left:48px;right:48px;top:{top}px;height:92px;display:flex;align-items:center;gap:30px">'
                  f'<div style="position:relative;width:64px;height:64px;flex:none;border-radius:20px;border:4px solid var(--muted);opacity:.9">'
                  f'<div id="{self.i(f"f{k}")}" class="t-abs" style="inset:-4px;border-radius:20px;background:var(--accent)"></div>'
                  f'<svg class="t-abs" style="left:-4px;top:-4px" width="64" height="64" viewBox="0 0 24 24" fill="none"><path id="{self.i(f"c{k}")}" d="M6 12.5l4 4 8-9" pathLength="1" '
                  f'stroke="var(--on)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" style="stroke-dasharray:1;stroke-dashoffset:1"/></svg></div>'
                  f'<div style="position:relative"><div id="{self.i(f"x{k}")}" class="t-b t-nw" style="font-size:45px;font-weight:700">{esc(it)}</div>'
                  f'<div id="{self.i(f"s{k}")}" class="t-abs" style="left:-6px;right:-6px;top:54%;height:4px;border-radius:2px;background:var(--muted);transform-origin:0 50%"></div></div></div>')
        s += (f'<div class="t-abs" style="left:48px;right:48px;bottom:34px;height:14px;border-radius:7px;background:var(--line)"></div>'
              f'<div id="{self.i("bar")}" class="t-abs" style="left:48px;right:48px;bottom:34px;height:14px;border-radius:7px;background:var(--accent);transform-origin:0 50%"></div>')
        return s

    def times(self, ctx):
        return [self.beat(ctx, f"c{k}", 0.5 + 1.0 * k) for k in range(min(4, len(self.p["items"])))]

    def timeline(self, ctx):
        T, ts = TL(), self.times(ctx)
        n = len(ts)
        for k, t in enumerate(ts):
            T.fromto(self.q(f"f{k}"), {"scale": 0}, {"scale": 1, "duration": .25, "ease": "back.out(2)"}, t)
            T.fromto(self.q(f"c{k}"), {"strokeDashoffset": 1, "opacity": 0}, {"strokeDashoffset": 0, "opacity": 1, "duration": .3, "ease": "power2.out"}, t + .1)
            T.fromto(self.q(f"s{k}"), {"scaleX": 0}, {"scaleX": 1, "duration": .3, "ease": "power3.out"}, t + .3)
            T.to(self.q(f"x{k}"), {"opacity": .45, "duration": .3, "ease": "none"}, t + .3)
            (T.fromto if k == 0 else T.to)(self.q("bar"), *([{"scaleX": 0}] if k == 0 else []), {"scaleX": round((k + 1) / n, 4), "duration": .4, "ease": "power2.out"}, t + .1)
        T.raw(f"mgSteps($('{self.q('cnt')}'),{[round(t + .2 - ts[0] + .0, 3) for t in ts]},{ts[0]:.3f},{round(ts[-1] - ts[0] + .5, 3)},'');")
        return T.lines

    def sfx(self, ctx):
        return [("pop", t, -28) for t in self.times(ctx)] + [("ding", self.times(ctx)[-1] + .3, -26)]


class CodeDiff(Themed):
    type = "code_diff"
    title = "Diff"
    group = "Money and proof"
    description = ("A code panel: the old lines type in, the removed line is struck and tinted, then the new lines type in with a green tint, "
                   "and a +/- chip lands. For 'I changed one thing and it got better'.")
    min_dur = 4.8
    beats = ("go", "add")
    defaults = {"title": "prompt.py", "file": "prompt.py",
                "lines": [[" ", "prompt = ("], ["-", '  "write a post"'], ["+", '  "write a post in my voice,"'], ["+", '  "3 hooks, no emojis"'],
                          [" ", ")"], [" ", "result = ai.run(prompt)"]]}
    LH, TOP = 52, 84

    def _hl(self, text):
        out = esc(text)
        out = re.sub(r"(&quot;.*?&quot;)", r'<span style="color:var(--accent2)">\1</span>', out)
        return re.sub(r"\b(\d+)\b", r'<span style="color:var(--accent)">\1</span>', out)

    def body(self):
        p = self.p
        lines = p["lines"][:8]
        s = (f'<div class="t-abs" style="left:28px;right:28px;top:20px;bottom:26px;border-radius:22px;background:var(--panel);color:var(--panel-ink);overflow:hidden">'
             f'<div style="height:60px;display:flex;align-items:center;gap:10px;padding:0 24px;border-bottom:2px solid rgba(128,128,128,.28)">'
             f'<i style="width:14px;height:14px;border-radius:50%;background:var(--bad)"></i><i style="width:14px;height:14px;border-radius:50%;background:var(--accent2)"></i>'
             f'<i style="width:14px;height:14px;border-radius:50%;background:var(--good)"></i><span class="t-m" style="margin-left:14px;font-size:22px;opacity:.7">{esc(p["file"])}</span>'
             f'<span id="{self.i("sum")}" class="t-chip t-m" style="margin-left:auto;font-size:22px;padding:3px 16px 5px;background:var(--accent);color:var(--on)">+{sum(1 for k, _ in lines if k == "+")} −{sum(1 for k, _ in lines if k == "-")}</span></div>')
        for k, (kind, text) in enumerate(lines):
            y = self.TOP - 60 + k * self.LH
            tint = {"-": "var(--bad)", "+": "var(--good)"}.get(kind)
            s += (f'<div class="t-abs" style="left:0;right:0;top:{y + 60}px;height:{self.LH}px">'
                  + (f'<div id="{self.i(f"bg{k}")}" class="t-abs" style="inset:0;background:{tint};opacity:.24;transform-origin:0 50%"></div>' if tint else "")
                  + f'<span class="t-m t-abs" style="left:22px;top:0;line-height:{self.LH}px;font-size:22px;opacity:.4">{k + 1}</span>'
                  f'<span id="{self.i(f"sg{k}")}" class="t-m t-abs" style="left:72px;top:0;line-height:{self.LH}px;font-size:28px;color:{tint or "inherit"}">{"+" if kind == "+" else "−" if kind == "-" else ""}</span>'
                  f'<span id="{self.i(f"t{k}")}" class="t-m t-abs t-nw" style="left:106px;top:0;line-height:{self.LH}px;font-size:28px;font-weight:500;{"opacity:.95" if kind != "-" else ""}">{self._hl(text)}</span>'
                  + (f'<div id="{self.i(f"st{k}")}" class="t-abs" style="left:100px;width:{int(len(text) * 17 + 14)}px;top:{self.LH // 2}px;height:4px;background:var(--bad);transform-origin:0 50%"></div>' if kind == "-" else "")
                  + '</div>')
        return s + "</div>"

    def times(self, ctx):
        lines = self.p["lines"][:8]
        t = self.beat(ctx, "go", 0.3)
        old = [k for k, (kind, _) in enumerate(lines) if kind != "+"]
        new = [k for k, (kind, _) in enumerate(lines) if kind == "+"]
        step = 0.42 * self.pace
        old_t = {k: t + step * j for j, k in enumerate(old)}
        end_old = t + step * len(old)
        add_t0 = self.beat(ctx, "add", end_old - t + 0.55 * self.pace)
        new_t = {k: add_t0 + 0.55 * self.pace * j for j, k in enumerate(new)}
        return {"t": t, "old": old_t, "new": new_t, "strike": end_old + 0.1, "end": add_t0 + 0.55 * self.pace * len(new)}

    def timeline(self, ctx):
        T, k, lines = TL(), self.times(ctx), self.p["lines"][:8]
        for idx, t in list(k["old"].items()) + list(k["new"].items()):
            n = max(len(lines[idx][1]), 1)
            if lines[idx][0] != " ":
                T.frm(self.q(f"sg{idx}"), {"opacity": 0, "duration": .12}, round(t, 3))
            T.fromto(self.q(f"t{idx}"), {"clipPath": "inset(0px 100% 0px 0px)"}, {"clipPath": "inset(0px 0% 0px 0px)", "duration": round(0.3 * self.pace, 3), "ease": f"steps({min(n, 28)})"}, round(t, 3))
            if lines[idx][0] == "-":
                T.fromto(self.q(f"bg{idx}"), {"scaleX": 0}, {"scaleX": 1, "duration": .3, "ease": "power2.out"}, round(k["strike"], 3))
                T.fromto(self.q(f"st{idx}"), {"scaleX": 0}, {"scaleX": 1, "duration": .3, "ease": "power3.out"}, round(k["strike"], 3))
                T.to(self.q(f"t{idx}"), {"opacity": .5, "duration": .3, "ease": "none"}, round(k["strike"], 3))
            if lines[idx][0] == "+":
                T.fromto(self.q(f"bg{idx}"), {"scaleX": 0}, {"scaleX": 1, "duration": .3, "ease": "power2.out"}, round(t, 3))
        T.frm(self.q("sum"), {"opacity": 0, "scale": .5, "transformOrigin": "100% 50%", "duration": .35, "ease": "back.out(2.2)"}, round(k["end"] + 0.05, 3))
        return T.lines

    def sfx(self, ctx):
        k = self.times(ctx)
        return ([("key", t + .06 * j, -32) for t in list(k["old"].values()) + list(k["new"].values()) for j in (0, 2, 4)]
                + [("tap", k["strike"], -26), ("ding", k["end"] + .05, -26)])
