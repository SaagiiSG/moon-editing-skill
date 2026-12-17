"""The two look visualisers: a font-pairing card and a palette card. Both cycle through several looks inside one card,
so a single beat of the reel can say 'this font with that one' or 'this colour mood, then that one'."""
from .. import fonts, looks
from ..kit import TL, esc
from .base import Themed


def mongolian_badge(name):
    """What the pairing can really set, read from the font files: (label, ok). Display and body decide ok; a Latin-only accent font is named."""
    cov = looks.pairing_coverage(name)
    ok = [cov[r][1] for r in ("display", "body")]
    if all(ok):
        # the kicker (accent) font can be the odd one out: say so instead of a flat "ok"
        return ("Mongolian ok" if cov["accent"][1] else "Mongolian ok · kicker Latin"), True
    cyr = [cov[r][0] for r in ("display", "body")]
    if all(cyr) and not all(ok):
        return "Ө Ү missing", False
    return "Latin only", False


class FontPair(Themed):
    type = "font_pair"
    title = "Font pairing"
    group = "Looks"
    description = ("Shows a font pairing at work: the big Aa, a headline, a sentence, the accent kicker, and the spec of each role, "
                   "with a badge for whether the pairing can set Mongolian (read from the font files). It cycles through several pairings in one card.")
    min_dur = 6.0
    beats = ("p0", "p1", "p2", "p3")
    defaults = {"title": "Font pairing", "cycle": ["studio", "house", "editorial"], "hold": 2.2,
                "kicker": "the kicker line", "headline": "Build in public", "sample": "Edit a reel from one ramble. No B-roll, no timeline.",
                "glyphs": "Өдөр бүр бүтээ · Үнэ 1 234 &"}

    def pairings(self):
        return list(self.p["cycle"])

    def _pane(self, k, name):
        p, pr = self.p, looks.PAIRINGS[name]
        label, ok = mongolian_badge(name)
        spec = "".join(
            f'<div style="flex:1;min-width:0"><div class="t-m t-nw" style="font-size:17px;opacity:.55;font-weight:500">{role}</div>'
            f'<div class="t-nw" style="font-size:27px;margin-top:2px;overflow:hidden;text-overflow:ellipsis;font-family:var(--f-{role});font-weight:var(--w-{role});font-style:var(--s-{role});font-stretch:var(--st-{role})">{esc(pr[role]["family"])}</div>'
            f'<div class="t-m t-nw" style="font-size:17px;opacity:.55;font-weight:500">{pr[role]["weight"]}{" italic" if pr[role]["style"] == "italic" else ""}</div></div>'
            for role in ("display", "body", "accent"))
        words = "".join(f'<span class="w" style="display:inline-block;margin-right:.24em">{esc(w)}</span>' for w in p["headline"].split())
        return (f'<div id="{self.i(f"pane{k}")}" class="t-abs" style="inset:0;background:var(--card);padding:0;{looks.pairing_vars(name)}z-index:{k + 1}">'
                f'<div class="t-abs" style="left:44px;top:26px;right:44px;display:flex;justify-content:space-between;align-items:center">'
                f'<span class="t-chip soft" style="font-size:28px">{esc(pr["label"])}</span>'
                f'<span class="t-chip {"" if ok else "line"}" style="font-size:22px;{"background:var(--good);color:#fff" if ok else ""}">{esc(label)}</span></div>'
                f'<div id="{self.i(f"aa{k}")}" class="t-h t-abs t-nw" style="left:40px;top:84px;font-size:calc(250px*min(var(--k-display),1));color:var(--accent);text-transform:none;line-height:1">Aa</div>'
                f'<div class="t-abs t-nw" style="left:48px;top:352px;font-size:21px;font-family:var(--f-body);font-weight:var(--w-body);color:var(--muted)">{esc(p["glyphs"])}</div>'
                f'<div class="t-abs" style="left:420px;right:44px;top:92px">'
                f'<div class="t-k" id="{self.i(f"kk{k}")}">{esc(p["kicker"])}</div>'
                f'<div id="{self.i(f"hd{k}")}" class="t-h" style="font-size:calc(74px*min(var(--k-display),1.1));margin-top:6px">{words}</div>'
                f'<div id="{self.i(f"bd{k}")}" class="t-b" style="font-size:27px;margin-top:20px;color:var(--ink)">{esc(p["sample"])}</div></div>'
                f'<div class="t-abs" style="left:44px;right:44px;bottom:30px;display:flex;gap:26px;padding-top:18px;border-top:2px solid var(--line)">{spec}</div></div>')

    def body(self):
        return "".join(self._pane(k, n) for k, n in enumerate(self.p["cycle"][:4]))

    def times(self, ctx):
        n = len(self.p["cycle"][:4])
        return [self.beat(ctx, f"p{k}", 0.2 + float(self.p["hold"]) * k) for k in range(n)]

    def timeline(self, ctx):
        T, ts = TL(), self.times(ctx)
        for k, t in enumerate(ts):
            if k:
                T.fromto(self.q(f"pane{k}"), {"x": 70, "opacity": 0}, {"x": 0, "opacity": 1, "duration": .45, "ease": "power3.out"}, t)
            T.fromto(self.q(f"aa{k}"), {"scale": .7, "opacity": 0, "transformOrigin": "0% 100%"}, {"scale": 1, "opacity": 1, "duration": .5, "ease": "back.out(1.8)"}, t + .1)
            T.frm(self.q(f"kk{k}"), {"opacity": 0, "y": 10, "duration": .3}, t + .2)
            T.frm(self.q(f"hd{k}") + " .w", {"opacity": 0, "y": 30, "duration": .4, "ease": "power3.out", "stagger": .09}, t + .3)
            T.frm(self.q(f"bd{k}"), {"opacity": 0, "y": 14, "duration": .4}, t + .65)
        return T.lines

    def sfx(self, ctx):
        return [("pop", t, -28) for t in self.times(ctx)]


class PaletteStory(Themed):
    type = "palette_story"
    title = "Colour palette"
    group = "Looks"
    description = ("Shows a colour palette as six swatches that grow in with their hex codes, the contrast ratios that matter (computed, not guessed), "
                   "and a tiny UI wearing the colours. It cycles through several palettes in one card.")
    min_dur = 6.0
    beats = ("p0", "p1", "p2", "p3")
    defaults = {"title": "Colour palette", "cycle": ["studio", "sunset", "midnight"], "hold": 2.2}
    ROLES = (("bg", "bg"), ("card", "card"), ("ink", "ink"), ("accent", "accent"), ("accent2", "accent 2"), ("soft", "soft"))

    def _pane(self, k, name):
        p = looks.palette(name)
        sw = ""
        for j, (key, lab) in enumerate(self.ROLES):
            c = p[key]
            fg = looks.on_color(c)
            sw += (f'<div class="sw{k}" style="width:124px;height:236px;border-radius:26px;background:{c};border:2px solid var(--line);display:flex;flex-direction:column;'
                   f'justify-content:flex-end;padding:0 0 16px 16px;color:{fg};transform-origin:50% 100%">'
                   f'<div class="t-b t-nw" style="font-size:20px;font-weight:700;opacity:.85">{lab}</div><div class="t-m t-nw" style="font-size:20px;font-weight:600;margin-top:2px">{c}</div></div>')
        rows = (("ink on bg", looks.contrast(p["ink"], p["bg"])), (f"on-colour on accent", looks.contrast(p["on"], p["accent"])),
                ("accent on card", looks.contrast(p["accent"], p["card"])))
        chips = "".join(f'<div style="display:flex;align-items:center;gap:12px;height:50px"><span class="t-m" style="font-size:24px;min-width:74px">{r:.1f}:1</span>'
                        f'<span class="t-chip {"" if looks.grade(r) in ("AA", "AAA") else "line"}" style="font-size:19px;padding:3px 14px 5px;'
                        f'{"background:var(--good);color:#fff" if looks.grade(r) in ("AA", "AAA") else ""}">{looks.grade(r)}</span>'
                        f'<span class="t-b t-nw" style="font-size:22px;color:var(--muted)">{lab}</span></div>' for lab, r in rows)
        bars = "".join(f'<i class="bar{k}" style="width:46px;height:{h}px;border-radius:10px 10px 4px 4px;background:var({c});display:block;transform-origin:50% 100%"></i>'
                       for h, c in ((70, "--accent"), (110, "--accent2"), (50, "--soft"), (130, "--accent")))
        return (f'<div id="{self.i(f"pane{k}")}" class="t-abs" style="inset:0;background:var(--bg);color:var(--ink);{looks.palette_vars(name)}z-index:{k + 1}">'
                f'<div class="t-abs" style="left:44px;right:44px;top:24px;display:flex;align-items:center;gap:18px">'
                f'<span class="t-chip" style="font-size:28px">{esc(p["label"])}</span>'
                f'<span class="t-b t-nw" style="font-size:22px;color:var(--muted);overflow:hidden;text-overflow:ellipsis">{esc(p["mood"].split(":")[0])}</span></div>'
                f'<div class="t-abs" style="left:44px;top:82px;display:flex;gap:16px">{sw}</div>'
                f'<div id="{self.i(f"ch{k}")}" class="t-abs" style="left:44px;top:346px;width:520px">{chips}</div>'
                f'<div id="{self.i(f"ui{k}")}" class="t-abs" style="left:606px;top:344px;width:246px;height:212px;border-radius:22px;background:var(--card);border:2px solid var(--line);padding:18px 20px">'
                f'<div style="display:flex;gap:8px;align-items:flex-end;height:130px">{bars}</div>'
                f'<div class="t-chip" style="font-size:19px;margin-top:14px;padding:3px 16px 5px">Button</div></div></div>')

    def body(self):
        return "".join(self._pane(k, n) for k, n in enumerate(self.p["cycle"][:4]))

    def times(self, ctx):
        n = len(self.p["cycle"][:4])
        return [self.beat(ctx, f"p{k}", 0.2 + float(self.p["hold"]) * k) for k in range(n)]

    def timeline(self, ctx):
        T, ts = TL(), self.times(ctx)
        for k, t in enumerate(ts):
            if k:
                T.fromto(self.q(f"pane{k}"), {"opacity": 0}, {"opacity": 1, "duration": .35, "ease": "none"}, t)
            T.frm(f"{self.q(f'pane{k}')} .sw{k}", {"scaleY": 0, "opacity": 0, "duration": .5, "ease": "back.out(1.5)", "stagger": .07}, t + .1)
            T.frm(self.q(f"ch{k}"), {"opacity": 0, "x": -30, "duration": .4, "ease": "power3.out"}, t + .6)
            T.frm(self.q(f"ui{k}"), {"opacity": 0, "y": 30, "duration": .4, "ease": "power3.out"}, t + .75)
            T.frm(f"{self.q(f'pane{k}')} .bar{k}", {"scaleY": 0, "duration": .4, "ease": "back.out(1.6)", "stagger": .06}, t + .95)
        return T.lines

    def sfx(self, ctx):
        return [("pop", t, -28) for t in self.times(ctx)]
