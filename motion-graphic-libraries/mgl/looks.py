"""Looks = a colour palette + a font pairing. Any look can be put on any themed component.

A palette is 8 hand-picked colours; everything else (text on accent, paper, code panel) is derived, and the contrast ratios
shown in the gallery are computed here with the WCAG formula, not eyeballed.
A pairing is four font roles (display, body, accent, mono) plus a size factor per role, so a condensed face and a wide face
both land at the same visual size. Whether a pairing can set Mongolian is read from the font files (mgl/fonts.py).

Spec: "look": {"palette": "sunset", "pairing": "house"} at the top of spec.json, or per card in params.look.
"""
from . import fonts

PALETTES = {
    "studio":   dict(label="Studio violet", mood="cool paper, one violet accent",
                     bg="#F5F6F8", card="#FFFFFF", ink="#15171C", muted="#4B5262", line="#E4E7EE", accent="#5440F0",
                     accent2="#3FD9B2", soft="#DDD8FF", good="#1FA67A", bad="#E5484D"),
    "midnight": dict(label="Midnight", mood="dark navy, electric blue, cyan: night mode",
                     bg="#0B1020", card="#151B30", ink="#F2F4FF", muted="#9AA3C7", line="#262D4A", accent="#5B8CFF",
                     accent2="#35E0C2", soft="#1E2A55", good="#35E0A1", bad="#FF6B6B"),
    "sunset":   dict(label="Sunset", mood="warm cream, coral and amber: friendly, money-warm",
                     bg="#FFF1E3", card="#FFF9F2", ink="#2B1710", muted="#7A5A4A", line="#F0D9C4", accent="#E8472B",
                     accent2="#FFB627", soft="#FFD9CC", good="#2E9E6B", bad="#C81E3A"),
    "forest":   dict(label="Forest", mood="mint paper, deep green ink, one gold: growth and calm",
                     bg="#EAF3EC", card="#F8FCF9", ink="#0F2A1D", muted="#4F6B5B", line="#CFE3D5", accent="#0B8A5F",
                     accent2="#F2C94C", soft="#C9EBD9", good="#0B8A5F", bad="#D64545"),
    "paper":    dict(label="Paper & red", mood="newsprint cream, black ink, one signal red: editorial",
                     bg="#F3EEE3", card="#FBF8F1", ink="#111111", muted="#5E5A52", line="#DDD5C3", accent="#E63B2E",
                     accent2="#1F4FD8", soft="#F7D3CE", good="#2F7D4F", bad="#E63B2E"),
    "lime":     dict(label="Ink & lime", mood="near-black with acid lime: loud, techy, scroll-stopping",
                     bg="#0E0F0C", card="#181A15", ink="#F4F6EC", muted="#A3A895", line="#2A2D24", accent="#C6F135",
                     accent2="#FF6B3D", soft="#2C3510", good="#C6F135", bad="#FF6B6B"),
    "trigger":  dict(label="Trigger", mood="sampled from the Edgerunners 2 trailer frames: bone and charcoal base, hot orange and teal",
                     bg="#E4E8DD", card="#F4F3EC", ink="#181416", muted="#4D4E4E", line="#CABFA8", accent="#D9541F",
                     accent2="#43CAD4", soft="#F2D3C2", good="#1E9C8A", bad="#7F322A"),
    "bubblegum": dict(label="Bubblegum", mood="soft pink and violet: playful, lifestyle",
                      bg="#FFF0F7", card="#FFFFFF", ink="#2A1030", muted="#7C5A86", line="#F4D4E8", accent="#E6358A",
                      accent2="#7C5CFF", soft="#FFD1E8", good="#2E9E6B", bad="#D7263D"),
    "mono":     dict(label="Mono", mood="black, white, one red: the most serious look",
                     bg="#EDEDED", card="#FFFFFF", ink="#0A0A0A", muted="#5A5A5A", line="#D4D4D4", accent="#0A0A0A",
                     accent2="#E5242B", soft="#DADADA", good="#1F8A4C", bad="#E5242B"),
}


def _role(fam, w, style="normal", st=100, ls="0em", k=1.0, tt="none"):
    return dict(family=fam, weight=w, style=style, stretch=st, ls=ls, k=k, tt=tt)


PAIRINGS = {
    "studio":    dict(label="Studio", mood="Inter everywhere: the default look",
                      display=_role("Inter", 800, ls="-.025em"), body=_role("Inter", 500),
                      accent=_role("Inter", 700, ls=".09em", k=.9, tt="uppercase"), mono="JetBrains Mono"),
    "house":     dict(label="House", mood="your caption preset: Roboto Serif extra-condensed black over a serif italic kicker",
                      display=_role("Roboto Serif", 900, st=62.5, ls="-.005em", k=1.3, tt="uppercase"), body=_role("Inter Tight", 500),
                      accent=_role("Instrument Serif", 400, "italic", k=1.5), mono="JetBrains Mono"),
    "editorial": dict(label="Editorial", mood="high-contrast serif headlines, quiet sans body",
                      display=_role("Noto Serif Display", 800, ls="-.02em", k=.98), body=_role("Inter Tight", 500),
                      accent=_role("Noto Serif Display", 500, "italic", k=1.15), mono="JetBrains Mono"),
    "poster":    dict(label="Poster", mood="tall condensed caps: shouts, fits long words",
                      display=_role("Oswald", 700, ls=".005em", k=1.25, tt="uppercase"), body=_role("Inter Tight", 500),
                      accent=_role("Oswald", 500, ls=".14em", k=.95, tt="uppercase"), mono="JetBrains Mono"),
    "geometric": dict(label="Geometric", mood="wide geometric display, friendly sans: product launch energy",
                      display=_role("Montserrat", 800, ls="-.03em", k=.92), body=_role("Manrope", 600),
                      accent=_role("JetBrains Mono", 600, ls=".04em", k=.9, tt="uppercase"), mono="JetBrains Mono"),
    "terminal":  dict(label="Terminal", mood="monospace display, plex body: builder and dev content",
                      display=_role("JetBrains Mono", 800, ls="-.04em", k=.8), body=_role("IBM Plex Sans", 500),
                      accent=_role("JetBrains Mono", 500, ls=".02em", k=.95), mono="JetBrains Mono"),
    "warm":      dict(label="Warm serif", mood="soft wonky serif, round sans: cosy and human. Latin only, Mongolian falls back to Inter",
                      display=_role("Fraunces", 800, ls="-.02em"), body=_role("DM Sans", 500),
                      accent=_role("Fraunces", 500, "italic", k=1.2), mono="JetBrains Mono"),
    "hand":      dict(label="Handwritten", mood="chunky round sans with a pen script accent: playful",
                      display=_role("Nunito", 900, ls="-.01em"), body=_role("Nunito", 600),
                      accent=_role("Caveat", 700, k=1.5), mono="JetBrains Mono"),
    "luxe":      dict(label="Luxe", mood="tall garamond with airy sans: premium, calm",
                      display=_role("Cormorant Garamond", 700, ls="-.01em", k=1.25), body=_role("Manrope", 500),
                      accent=_role("Cormorant Garamond", 600, "italic", k=1.35), mono="JetBrains Mono"),
}


def all_families():
    fams = set()
    for p in PAIRINGS.values():
        fams |= families(p)
    return sorted(fams)


def families(p):
    return {p["display"]["family"], p["body"]["family"], p["accent"]["family"], p["mono"]} - {"Inter"}


# ---------- colour maths (WCAG 2.x) ----------
def _lin(c):
    c /= 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def lum(h):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def contrast(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def on_color(bg):
    return "#FFFFFF" if contrast("#FFFFFF", bg) >= contrast("#15171C", bg) else "#15171C"


def grade(r):
    return "AAA" if r >= 7 else "AA" if r >= 4.5 else "AA large" if r >= 3 else "fail"


def palette(name):
    p = dict(PALETTES[name])
    dark = lum(p["bg"]) < 0.18
    p["on"] = on_color(p["accent"])
    p["on2"] = on_color(p["accent2"])
    p["paper"], p["paper_ink"] = ("#F3F1EA", "#16140F") if dark else (p["card"], p["ink"])
    p["panel"], p["panel_ink"] = (p["bg"], p["ink"]) if dark else (p["ink"], p["bg"])
    p["dark"] = dark
    # the stamp colour has to read on the paper: the most vivid of the four that has the best contrast against it
    p["stamp"] = max((p["accent"], p["bad"], p["accent2"], p["good"]), key=lambda c: contrast(c, p["paper"]))
    return p


def palette_vars(name):
    p = palette(name)
    m = {"bg": p["bg"], "card": p["card"], "ink": p["ink"], "muted": p["muted"], "line": p["line"], "accent": p["accent"],
         "accent2": p["accent2"], "soft": p["soft"], "good": p["good"], "bad": p["bad"], "on": p["on"], "on2": p["on2"],
         "paper": p["paper"], "paper-ink": p["paper_ink"], "panel": p["panel"], "panel-ink": p["panel_ink"], "stamp": p["stamp"]}
    return "".join(f"--{k}:{v};" for k, v in m.items())


def _stack(fam):
    return f"'{fam}','Inter',sans-serif" if fam != "Inter" else "'Inter',sans-serif"


def pairing_vars(name):
    p = PAIRINGS[name]
    out = ""
    for role in ("display", "accent", "body"):
        r = p[role]
        out += (f"--f-{role}:{_stack(r['family'])};--w-{role}:{r['weight']};--s-{role}:{r['style']};--st-{role}:{r['stretch']}%;"
                f"--ls-{role}:{r['ls']};--k-{role}:{r['k']};--tt-{role}:{r['tt']};")
    return out + f"--f-mono:'{p['mono']}','Inter',monospace;"


def look_vars(look):
    look = look or {}
    return palette_vars(look.get("palette", "studio")) + pairing_vars(look.get("pairing", "studio"))


def root_css(look):
    """Appended to the page CSS when a spec sets "look" (or a themed component is used): the variables, plus the legacy
    brand variables (so the selection frame, hook pill, caption pill and closing pill follow the palette) and the hook /
    closing lockup font."""
    look = look or {}
    p = palette(look.get("palette", "studio"))
    legacy = (f"--violet:{p['accent']};--lilac:{p['soft']};--graphite:{p['ink']};--cloud:{p['bg']};--mist:{p['line']};"
              f"--slate:{p['muted']};--mint:{p['accent2']};")
    css = f":root{{{look_vars(look)}{legacy}}}"
    css += f"#reel{{background:{p['bg']}}}#hook .l2,.pill,#cta .b{{color:{p['on']}}}"
    if look.get("pairing"):
        css += ("#hook .l1,#hook .l2,#cta .a,#cta .b{font-family:var(--f-display);font-weight:var(--w-display);font-stretch:var(--st-display);"
                "text-transform:var(--tt-display)}#hook .l1{font-size:calc(84px*min(var(--k-display),1))}"
                "#hook .l2{font-size:calc(72px*min(var(--k-display),1))}#cta .a{font-size:calc(84px*min(var(--k-display),1))}"
                "#cta .b{font-size:calc(124px*min(var(--k-display),1))}")
    return css


def font_families(look, extra_pairings=()):
    names = {(look or {}).get("pairing", "studio")} | set(extra_pairings)
    fams = set()
    for n in names:
        fams |= families(PAIRINGS[n])
    return fams


def font_css(look, extra_pairings=()):
    fams = font_families(look, extra_pairings)
    return fonts.css(fams) if fams else ""


def pairing_coverage(name):
    """(cyrillic, mongolian) for the display role and for the whole pairing (worst case across roles)."""
    p = PAIRINGS[name]
    res = {}
    for role in ("display", "body", "accent"):
        res[role] = fonts.coverage(p[role]["family"])
    return res
