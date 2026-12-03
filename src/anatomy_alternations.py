"""Exploratory scan (exploration part only): which one-glyph alternations of word forms depend on
the neighbouring word? Initial: W vs g+W, context = last glyph of the previous word.
Final: S+x vs S+y (same stem, different last glyph), context = first glyph of the next word.
Statistic: conditional MI I(form; context | stem) minus permutation null within stem (100).
Output: results/anatomy_alternations.json"""
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import voy_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
rng = random.Random(7)
t = voy_text.build("glyph", comma_is_space=True)
L = [[tuple(w) for w in ln] for ln in t.lines]
voc = Counter(w for ln in L for w in ln)


def H(c):
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values())


def cmi(trip):
    return (H(Counter((g, a) for g, a, b in trip)) + H(Counter((g, b) for g, a, b in trip))
            - H(Counter(trip)) - H(Counter(g for g, a, b in trip)))


def excess(trip, n_perm=100):
    obs = cmi(trip)
    by = defaultdict(list)
    for i, (g, a, b) in enumerate(trip):
        by[g].append(i)
    bs = [b for _, _, b in trip]
    null = []
    for _ in range(n_perm):
        nb = list(bs)
        for idx in by.values():
            vals = [bs[i] for i in idx]
            rng.shuffle(vals)
            for i, v in zip(idx, vals):
                nb[i] = v
        null.append(cmi([(g, a, x) for (g, a, _), x in zip(trip, nb)]))
    return obs - float(np.mean(null)), (obs - float(np.mean(null))) / (float(np.std(null)) or 1)


rows = []
inits = [g for g, _ in Counter(w[0] for w in voc.elements()).most_common(12)]
for g in inits:                                   # initial: W vs (g,)+W
    stems = {w for w in voc if (g,) + w in voc and voc[w] + voc[(g,) + w] >= 20 and w[0] != g}
    trip = []
    for ln in L:
        for j in range(1, len(ln)):
            w = ln[j]
            s = w[1:] if (w[0] == g and w[1:] in stems) else (w if w in stems else None)
            if s is not None:
                trip.append((s, w[0] == g and w[1:] == s, ln[j - 1][-1]))
    if len(trip) >= 300:
        e, z = excess(trip)
        ctx = Counter(c for _, f, c in trip)
        best = sorted(((sum(1 for _, f, c in trip if c == k and f) / n, k, n) for k, n in ctx.items() if n >= 40), reverse=True)
        rows.append(dict(kind="initial", glyph=g, stems=len(stems), n=len(trip), bits=e, z=z, bits_total=e * len(trip),
                         rate_overall=sum(f for _, f, _ in trip) / len(trip),
                         highest=[(k, round(r, 2), n) for r, k, n in best[:2]], lowest=[(k, round(r, 2), n) for r, k, n in best[-2:]]))
fins = [g for g, _ in Counter(w[-1] for w in voc.elements()).most_common(10)]
for i, x in enumerate(fins):                      # final: S+x vs S+y
    for y in fins[i + 1:]:
        stems = {w[:-1] for w in voc if w[-1] == x and len(w) >= 2 and w[:-1] + (y,) in voc
                 and voc[w] + voc[w[:-1] + (y,)] >= 20}
        trip = []
        for ln in L:
            for j in range(len(ln) - 1):
                w = ln[j]
                if len(w) >= 2 and w[:-1] in stems and w[-1] in (x, y):
                    trip.append((w[:-1], w[-1] == x, ln[j + 1][0]))
        if len(trip) >= 300:
            e, z = excess(trip)
            ctx = Counter(c for _, f, c in trip)
            best = sorted(((sum(1 for _, f, c in trip if c == k and f) / n, k, n) for k, n in ctx.items() if n >= 40), reverse=True)
            rows.append(dict(kind="final", glyph=f"{x}/{y}", stems=len(stems), n=len(trip), bits=e, z=z, bits_total=e * len(trip),
                             rate_overall=sum(f for _, f, _ in trip) / len(trip),
                             highest=[(k, round(r, 2), n) for r, k, n in best[:2]], lowest=[(k, round(r, 2), n) for r, k, n in best[-2:]]))
# final: S vs S+g (suffix present or not)
for g in fins:
    stems = {w for w in voc if w + (g,) in voc and voc[w] + voc[w + (g,)] >= 20 and w[-1] != g}
    trip = []
    for ln in L:
        for j in range(len(ln) - 1):
            w = ln[j]
            s = w[:-1] if (w[-1] == g and w[:-1] in stems) else (w if w in stems else None)
            if s is not None:
                trip.append((s, w[-1] == g and w[:-1] == s, ln[j + 1][0]))
    if len(trip) >= 300:
        e, z = excess(trip)
        ctx = Counter(c for _, f, c in trip)
        best = sorted(((sum(1 for _, f, c in trip if c == k and f) / n, k, n) for k, n in ctx.items() if n >= 40), reverse=True)
        rows.append(dict(kind="suffix", glyph=g, stems=len(stems), n=len(trip), bits=e, z=z, bits_total=e * len(trip),
                         rate_overall=sum(f for _, f, _ in trip) / len(trip),
                         highest=[(k, round(r, 2), n) for r, k, n in best[:2]], lowest=[(k, round(r, 2), n) for r, k, n in best[-2:]]))
rows.sort(key=lambda r: -r["bits_total"])
(ROOT / "results/anatomy_alternations.json").write_text(json.dumps(rows, indent=1))
for r in rows[:22]:
    print(f"{r['kind']:8s} {r['glyph']:8s} stems={r['stems']:3d} n={r['n']:5d} bits={r['bits']:.4f} z={r['z']:6.1f} total={r['bits_total']:7.1f} rate={r['rate_overall']:.2f} hi={r['highest']} lo={r['lowest']}")
