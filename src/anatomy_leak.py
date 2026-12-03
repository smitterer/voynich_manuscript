"""Exploratory, calibrated first on reference texts: does the within-word transition grammar
continue across word spaces? C = weighted correlation between log2(obs/exp) of (last unit of
word i, first unit of word i+1) and log2(obs/exp) of the same unit pair as adjacent units inside
words. Also the share of cross-boundary MI carried by pairs that are 'word-internal-like'.
References: natural words (true boundaries), syllable-split words (spaces inside words),
Timm sample. Voynich: exploration part only, A and B separately.
Output: results/anatomy_leak.json"""
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import synth  # noqa: E402
import test_iter17 as T17  # noqa: E402
import voy_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def leak(lines, min_n=5):
    cross = Counter((a[-1], b[0]) for ln in lines if len(ln) >= 4 for a, b in zip(ln[1:-1], ln[2:-1]) if a and b)
    inner = Counter((w[i], w[i + 1]) for ln in lines for w in ln for i in range(len(w) - 1))
    def ratio(c):
        n = sum(c.values())
        cx, cy = Counter(), Counter()
        for (x, y), v in c.items():
            cx[x] += v
            cy[y] += v
        return {k: (v / n) / ((cx[k[0]] / n) * (cy[k[1]] / n)) for k, v in c.items()}, cx, cy, n
    rc, cx, cy, n = ratio(cross)
    ri, ix, iy, m = ratio(inner)
    keys, w, a, b = [], [], [], []
    for (x, y), v in cross.items():
        exp_c = cx[x] * cy[y] / n
        if exp_c < min_n or x not in ix or y not in iy:
            continue
        exp_i = ix[x] * iy[y] / m
        if exp_i < min_n:
            continue
        oi = (inner.get((x, y), 0) + 0.5) / (exp_i + 0.5)
        keys.append((x, y)); w.append(exp_c); a.append(math.log2((v + 0.5) / (exp_c + 0.5))); b.append(math.log2(oi))
    w, a, b = np.array(w), np.array(a), np.array(b)
    ma, mb = np.average(a, weights=w), np.average(b, weights=w)
    cov = np.average((a - ma) * (b - mb), weights=w)
    c = cov / math.sqrt(np.average((a - ma) ** 2, weights=w) * np.average((b - mb) ** 2, weights=w))
    return dict(C=float(c), pairs=len(keys), cross_pairs=int(n))


def nat(code, split=False):
    ws = synth.load_words(code)[:28566]
    if split:
        ws = ["".join(p) for w in ws for p in synth._syllable_parts(w)][:28566]
    return [[tuple(w) for w in ln] for ln in synth.reflow([list(w) for w in ws], code, random.Random(0)).lines]


def voy(scheme, cur=None, comma=True):
    t = voy_text.build(scheme, comma_is_space=comma)
    return [[tuple(w) for w in ln] for ln, m in zip(t.lines, t.meta) if cur is None or m["currier"] == cur]


out = {}
for code in ("lat", "ita", "gmh", "ita_north", "san_verse", "ces_old", "pro", "bar_early"):
    out[f"{code}|words"] = leak(nat(code))
    out[f"{code}|syllables"] = leak(nat(code, True))
out["timm"] = leak([ln for p in T17.as_units(T17.timm_pages()) for ln in p])
for scheme in ("eva", "glyph"):
    for cur in (None, "A", "B"):
        out[f"voynich|{scheme}|{cur}"] = leak(voy(scheme, cur))
    out[f"voynich|{scheme}|comma_merged"] = leak(voy(scheme, None, False))
(ROOT / "results/anatomy_leak.json").write_text(json.dumps(out, indent=1))
for k, v in out.items():
    print(f"{k:28s} C={v['C']:+.3f} pairs={v['pairs']}")
