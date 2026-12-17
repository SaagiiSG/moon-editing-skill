from .. import kit, looks
from ..theme import card
from ..util import merge


class Component:
    type = ""
    title = ""
    description = ""
    needs = []        # anchor names the spec must define (the card enters on the first one)
    defaults = {}     # spec params (deep-merged)
    demo = {}         # anchor name -> seconds, for the gallery preview
    dark = False
    tag = "ILLUSTRATIVE"

    def __init__(self, cid, params=None):
        self.id = cid
        self.p = merge(self.defaults, params or {})

    def required(self):
        """Anchor names that must exist in the spec for this card."""
        return list(self.needs)

    def body(self):
        raise NotImplementedError

    def html(self, extra):
        return card(self.id, self.p.get("title", self.title), self.body(), tag=self.p.get("tag", self.tag),
                    dark=self.dark, extra=extra)

    def js(self):
        return ""

    def css(self):
        return ""

    def pairings(self):
        """Font pairings this card uses beyond the spec-wide look (their @font-face rules get emitted)."""
        return []

    def prepare(self, ctx):
        pass

    def timeline(self, ctx):
        return []

    def sfx(self, ctx):
        return []

    def scenes(self, ctx):
        return []


class Themed(Component):
    """A card that reads the look variables (palette + font pairing). Beats are relative to the card's entry, or synced to
    spoken words through params.at = {"beat name": "anchor name"}; a named anchor that does not exist stops the build."""
    themed = True
    tag = ""
    group = ""            # gallery section
    min_dur = 3.0         # seconds the animation needs to play out fully (the build warns when a slot is shorter)
    beats = ()            # beat names this card accepts in params.at

    def __init__(self, cid, params=None):
        super().__init__(cid, params)
        self.pace = float(self.p.get("pace", 1.0))

    # ---- ids / selectors scoped to this card, so two of the same card can share a page
    def i(self, name):
        return f"{self.id}-{name}"

    def q(self, name):
        return f"#{self.id}-{name}"

    def required(self):
        return list(self.needs) + [a for a in (self.p.get("at") or {}).values()]

    def t0(self, ctx):
        """Entry time of the card's own animation (after the hook title when it is the first card)."""
        return max(ctx.start + 0.35, getattr(ctx, "hook_end", 0))

    def beat(self, ctx, name, rel):
        at = (self.p.get("at") or {}).get(name)
        if at:
            if at not in ctx.T:
                raise SystemExit(f'{self.id}: params.at["{name}"] names anchor "{at}", which the spec does not define')
            return ctx.T[at]
        return self.t0(ctx) + rel * self.pace

    def look_style(self):
        lk = self.p.get("look")
        return f'style="{looks.look_vars(lk)}"' if lk else ""

    def html(self, extra):
        return card(self.id, self.p.get("title", self.title), self.tbody(), tag=self.p.get("tag", self.tag), dark=False,
                    extra=(extra + " " + self.look_style()).strip(), cls="t")

    def tbody(self):
        return f'<div class="tb">{self.body()}</div>'

    def js(self):
        return self.own_js()

    def own_js(self):
        return ""

    def css(self):
        return self.own_css()

    def own_css(self):
        return ""

    def pairings(self):
        lk = self.p.get("look") or {}
        return [lk["pairing"]] if lk.get("pairing") else []

    def scenes(self, ctx):
        return [(self.id, ctx.start, ctx.end)]
