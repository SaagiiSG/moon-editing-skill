"""Anchors: script phrases -> seconds on the edited timeline. Scanned in order, each after the previous one."""
from .util import norm


def find_all(words, anchors):
    """anchors: [[name, phrase], ...]. Returns (idx, T) = word index and start time per name."""
    cur, idx, T = 0, {}, {}
    for name, phrase in anchors:
        toks = [norm(x) for x in phrase.split()]
        hit = None
        for i in range(cur, len(words) - len(toks) + 1):
            if all(norm(words[i + k]["text"]) == toks[k] for k in range(len(toks))):
                hit = i
                break
        if hit is None:
            raise SystemExit(f"anchor {name!r}: phrase {phrase!r} not found after word {cur}. "
                             f"Check spelling against assets/transcript.json (script.txt spelling).")
        idx[name] = hit
        T[name] = words[hit]["start"]
        cur = hit + 1
    return idx, T
