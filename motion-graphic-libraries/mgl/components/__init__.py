"""Component registry. A component is one card on the stage (top half of the reel).

Interface (see base.Component): body(), js(), css(), timeline(ctx), sfx(ctx), scenes(ctx), prepare(ctx), pairings(), required(),
class attributes: type, needs (anchor names it reads), defaults (params), demo (anchor times for the gallery).

Two families:
  - the four original cards (hype_chart, terminal, page_card, compare_bars) have the fixed Studio look baked in;
  - base.Themed cards read the look variables (palette + font pairing) and time themselves from the card's entry or from
    spoken words (params.at). New cards should be Themed.
Add a component: new file here, subclass Themed, add it to REGISTRY, run the gallery build.
"""
from .compare_bars import CompareBars
from .hype_chart import HypeChart
from .page_card import PageCard
from .showcase import FontPair, PaletteStory
from .stats import BigNumber, Calendar, Gauge, Roadmap
from .story import Flow, Quote, SlotWords
from .terminal import Terminal
from .ui import Chat, Checklist, CodeDiff, Notifications, Receipt, Search

ORIGINAL = (HypeChart, Terminal, PageCard, CompareBars)
THEMED = (BigNumber, Gauge, Roadmap, Calendar, Receipt, Notifications, Chat, Search, Checklist, CodeDiff,
          Flow, SlotWords, Quote, FontPair, PaletteStory)
REGISTRY = {c.type: c for c in ORIGINAL + THEMED}
