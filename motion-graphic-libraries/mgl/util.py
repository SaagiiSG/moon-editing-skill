"""Small shared helpers."""
FPS = 30


def fr(t):
    """Snap a time to the 30 fps frame grid."""
    return round(round(t * FPS) / FPS, 6)


def r3(x):
    return round(x, 3)


def norm(t):
    """Compare words without case or punctuation (unicode-aware: keeps Cyrillic)."""
    return "".join(c for c in t.lower() if c.isalnum())


def merge(base, over):
    """Deep-merge dicts (over wins); lists and scalars are replaced."""
    out = dict(base)
    for k, v in (over or {}).items():
        out[k] = merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out
