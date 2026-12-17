"""Caption chunks: 1-3 words, one violet pill on the key word, never longer than ~17 characters."""
import html
import json
from pathlib import Path

from .util import FPS, fr, norm

esc = html.escape
LEXICON = json.loads((Path(__file__).parent / "lexicon.json").read_text(encoding="utf8"))


def display_rules(spec_rules):
    """Longest match first: spec rules (numbers etc.) then the shared English-word lexicon (single tokens)."""
    rules = [(tuple(k), v) for k, v in spec_rules]
    rules += [((k,), v) for k, v in LEXICON["english"].items()]
    return rules


def tokens_of(words, rules):
    out, i = [], 0
    while i < len(words):
        for key, disp in rules:
            n = len(key)
            if i + n <= len(words) and all(norm(words[i + k]["text"]) == key[k] for k in range(n)):
                out.append((disp, words[i]["start"], words[i + n - 1]["end"], list(range(i, i + n))))
                i += n
                break
        else:
            out.append((words[i]["text"], words[i]["start"], words[i]["end"], [i]))
            i += 1
    return out


def make_chunks(tokens, dur, strong_break=0.22):
    chunks, cur = [], []
    for k, (disp, s, e, _) in enumerate(tokens):
        cur.append((disp, s, e))
        gap = tokens[k + 1][1] - e if k + 1 < len(tokens) else 9
        chars = sum(len(x[0]) for x in cur) + len(cur) - 1
        if len(cur) >= 3 or chars >= 17 or gap >= strong_break or (len(cur) == 2 and chars >= 13):
            chunks.append({"tok": [x[0] for x in cur], "start": cur[0][1], "end": cur[-1][2]})
            cur = []
    if cur:
        chunks.append({"tok": [x[0] for x in cur], "start": cur[0][1], "end": cur[-1][2]})
    lead = 2 / FPS
    for a, b in zip(chunks, chunks[1:]):
        a["show_end"] = min(b["start"] - 1 / FPS, a["end"] + 0.22)
    chunks[-1]["show_end"] = min(dur, chunks[-1]["end"] + 0.4)
    prev_end = 0.0
    for c in chunks:
        c["show"] = fr(max(prev_end, c["start"] - lead))
        c["show_end"] = max(fr(c["show_end"]), fr(c["show"] + 3 / FPS))
        prev_end = c["show_end"]
    return chunks


def cap_html(c, pill, end_start):
    toks = c["tok"]
    plain_len = sum(len(t) for t in toks) + len(toks) - 1
    end = c["start"] >= end_start - 0.05
    size = min(96 if not end else 84, int(940 / (0.60 * plain_len + 1.2 + (0.9 if any(t in pill for t in toks) else 0))))
    out, used = [], False
    for t in toks:
        if t in pill and not used:
            out.append(f'<b class="pill">{esc(t)}</b>')
            used = True
        else:
            out.append(esc(t))
    return size, " ".join(out)
