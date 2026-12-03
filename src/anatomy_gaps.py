"""Exploratory, calibrated on reference texts: are the gaps a stable part of the spelling?
A  gap stability: for unit 6-grams (gaps ignored) that occur at least twice, share of junctions
   with a gap in some but not all occurrences ('unstable'), among junctions with a gap in at least
   one occurrence.
B  gap rate per junction type (x|y): P(gap | x directly followed by y); share of all gaps that
   fall on junction types with an intermediate rate (0.1-0.9).
Voynich: exploration part, ZL with ',' as gap and without, plus IT and GC from lines.parquet.
Output: results/anatomy_gaps.json"""
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import synth  # noqa: E402
import test_iter17 as T17  # noqa: E402
import test_linebreak as LB  # noqa: E402
import test_translit as TT  # noqa: E402
import voy_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
K = 6


def stream(lines):
    """per line: (units, gaps) with gaps[i] = True if a gap follows unit i."""
    out = []
    for ln in lines:
        u, g = [], []
        for w in ln:
            if not w:
                continue
            u.extend(w)
            g.extend([False] * (len(w) - 1) + [True])
        if u:
            out.append((u, g[:-1]))
    return out


def stability(lines):
    occ = defaultdict(list)
    for u, g in stream(lines):
        for i in range(len(u) - K + 1):
            occ[tuple(u[i:i + K])].append(tuple(g[i:i + K - 1]))
    sites = unstable = 0
    types = Counter()
    for seq, gs in occ.items():
        if len(gs) < 2:
            continue
        for j in range(K - 1):
            col = [x[j] for x in gs]
            if any(col):
                sites += 1
                if not all(col):
                    unstable += 1
                    types[(seq[j], seq[j + 1])] += 1
    return dict(repeated_6grams=sum(1 for v in occ.values() if len(v) >= 2), gap_sites=sites,
                unstable=unstable, unstable_share=unstable / sites if sites else None,
                top_unstable=[(f"{a}|{b}", n) for (a, b), n in types.most_common(8)])


def junctions(lines):
    tot, gap = Counter(), Counter()
    for u, g in stream(lines):
        for i, has in enumerate(g):
            tot[(u[i], u[i + 1])] += 1
            gap[(u[i], u[i + 1])] += has
    all_gaps = sum(gap.values())
    mid = sum(gap[k] for k in tot if tot[k] >= 20 and 0.1 <= gap[k] / tot[k] <= 0.9)
    rows = sorted(((gap[k], tot[k], gap[k] / tot[k], k) for k in tot if tot[k] >= 50 and 0.1 <= gap[k] / tot[k] <= 0.9), reverse=True)
    return dict(gaps=all_gaps, share_gaps_at_optional_junctions=mid / all_gaps,
                top_optional=[dict(pair=f"{k[0]}|{k[1]}", gaps=g, n=n, rate=round(r, 2)) for g, n, r, k in rows[:14]])


def nat(code, split=False):
    ws = synth.load_words(code)[:28566]
    if split:
        ws = ["".join(p) for w in ws for p in synth._syllable_parts(w)][:28566]
    return [[tuple(w) for w in ln] for ln in synth.reflow([list(w) for w in ws], code, random.Random(0)).lines]


def voy(scheme, comma):
    t = voy_text.build(scheme, comma_is_space=comma)
    return [[tuple(w) for w in ln] for ln in t.lines]


if __name__ == "__main__":
    texts = {}
    for c in ("lat", "ita", "gmh", "ita_north", "ces_old", "bar_early"):
        texts[f"{c}|words"] = nat(c)
        texts[f"{c}|syllables"] = nat(c, True)
    texts["lat_abbr (Handschriften)"] = [[tuple(w) for w in ln] for p in LB.load_paged("lat_abbr") for ln in p]
    texts["timm"] = [ln for p in T17.as_units(T17.timm_pages()) for ln in p]
    for sch in ("eva", "glyph"):
        texts[f"voynich ZL {sch}, Komma = Lücke"] = voy(sch, True)
        texts[f"voynich ZL {sch}, Komma = keine Lücke"] = voy(sch, False)
    for tid in ("IT", "GC"):
        pages, _ = TT.load(tid)
        texts[f"voynich {tid} eva"] = [ln for p in pages.values() for ln in p]
    out = {k: dict(stability=stability(v), junctions=junctions(v)) for k, v in texts.items()}
    (ROOT / "results/anatomy_gaps.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for k, v in out.items():
        s, j = v["stability"], v["junctions"]
        print(f"{k:40s} rep6={s['repeated_6grams']:5d} sites={s['gap_sites']:5d} unstable={s['unstable_share'] if s['unstable_share'] is None else round(s['unstable_share'], 3)}  optional-junction share of gaps={j['share_gaps_at_optional_junctions']:.3f}")
    for k in ("voynich ZL glyph, Komma = Lücke", "voynich ZL glyph, Komma = keine Lücke"):
        print(k, out[k]["stability"]["top_unstable"])
        for r in out[k]["junctions"]["top_optional"]:
            print("    ", r)
