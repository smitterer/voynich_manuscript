"""Iteration 3: H-070 (word-boundary glyph dependency within the line, Voynich vs. families) and
H-073 (counter-check on real Latin manuscript lines). Registered in hypotheses.md (41eaf08).

B = MI(last unit of word i ; first unit of word i+1) over mid words of the same line (lines >= 4
words) minus the mean under N-line (first units of the successors permuted within the line).
Usage: test_boundary.py            -> H-070 exploration
       test_boundary.py --holdout  -> H-070 holdout (instances truncated to holdout size)
       test_boundary.py --h073     -> H-073
"""
from __future__ import annotations

import json
import math
import random
import sys
import zlib
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import synth  # noqa: E402
import test_families as TF  # noqa: E402
import voy_text  # noqa: E402
from voytok import units  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
HOLDOUT = "--holdout" in sys.argv
SCHEMES = ("eva", "glyph", "glyph2")
EVA_OUT = {"verbose", "verbose_random", "naibbe", "codebook"}
N_PERM, N_BOOT, N_PERM_BOOT = 200, 100, 30


def mi(pairs):
    n = len(pairs)
    cxy, cx, cy = Counter(pairs), Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    return sum(c / n * math.log2((c / n) / ((cx[x] / n) * (cy[y] / n))) for (x, y), c in cxy.items())


def boundary_B(lines, rng, n_perm):
    """lines: list of lists of unit-tuples."""
    seqs = [ln[1:-1] for ln in lines if len(ln) >= 4]
    seqs = [s for s in seqs if len(s) >= 2 and all(len(w) for w in s)]
    obs = mi([(a[-1], b[0]) for s in seqs for a, b in zip(s, s[1:])])
    null = []
    for _ in range(n_perm):
        ps = []
        for s in seqs:
            firsts = [w[0] for w in s[1:]]
            rng.shuffle(firsts)
            ps.extend((a[-1], f) for a, f in zip(s, firsts))
        null.append(mi(ps))
    return obs - float(np.mean(null))


def n_words():
    return len(voy_text.build("eva", only_holdout=HOLDOUT).words)


def gen_words(spec, n):
    fam, gen, lang, seed, param = spec
    rng = random.Random(1000 * seed + zlib.crc32(lang.encode()) % 997)
    ws = [list(w) for w in synth.load_words(lang)[:n]]
    if gen == "natural":
        out = ws
    elif gen == "homophonic":
        out = synth.homophonic(ws, rng, factor=param)
    elif gen == "naibbe":
        out = synth.naibbe(ws, rng, deck_size=param)[:n]
    elif gen == "codebook":
        out = synth.codebook(ws, rng, shuffle_block=param)
    elif gen == "abbreviated":
        out = synth.abbreviated(ws)
    else:
        out = getattr(synth, gen)(ws, rng)
    return out, rng


def run_instance(spec):
    n = n_words()
    out, rng = gen_words(spec, n)
    t = synth.reflow(out, "x", rng)          # same pseudo-line layout for every scheme
    res = dict(family=spec[0], generator=spec[1], lang=spec[2], seed=spec[3], param=spec[4])
    for sch in SCHEMES:
        if spec[1] in EVA_OUT:
            lines = [[tuple(units("".join(w), sch)) for w in ln] for ln in t.lines]
        else:
            lines = [[tuple(w) for w in ln] for ln in t.lines]
        res[f"B_{sch}"] = boundary_B(lines, random.Random(spec[3]), N_PERM)
    return res


def voy_lines(scheme, comma):
    t = voy_text.build(scheme, comma_is_space=comma, only_holdout=HOLDOUT)
    return t


def run_voy(v):
    t = voy_lines(*v)
    return dict(scheme=v[0], comma_split=v[1], B=boundary_B(t.lines, random.Random(7), N_PERM))


def run_boot(args):
    v, b = args
    t = voy_lines(*v)
    rng = random.Random(10_000 + b)
    by_page = {}
    for ln, m in zip(t.lines, t.meta):
        by_page.setdefault(m["page"], []).append(ln)
    pages = sorted(by_page)
    lines = [ln for p in rng.choices(pages, k=len(pages)) for ln in by_page[p]]
    return dict(scheme=v[0], comma_split=v[1], B=boundary_B(lines, rng, N_PERM_BOOT))


def h070():
    variants = [(s, c) for s in SCHEMES for c in (True, False)]
    with ProcessPoolExecutor() as ex:
        inst = pd.DataFrame(list(ex.map(run_instance, TF.specs())))
        vp = pd.DataFrame(list(ex.map(run_voy, variants)))
        bs = pd.DataFrame(list(ex.map(run_boot, [(v, b) for v in variants for b in range(N_BOOT)])))
    sig = bs.groupby(["scheme", "comma_split"]).B.std().rename("sigma")
    vp = vp.merge(sig, left_on=["scheme", "comma_split"], right_index=True)
    rows = []
    for fam in TF.FAMILIES:
        sub = inst[inst.family == fam]
        dists = []
        for _, v in vp.iterrows():
            hi = sub[f"B_{v.scheme}"].max()
            dists.append((v.B - hi) / v.sigma)
        rows.append(dict(family=fam, n=len(sub), env_max_eva=sub.B_eva.max(), env_max_glyph=sub.B_glyph.max(),
                         env_max_glyph2=sub.B_glyph2.max(), min_sigma_above=min(dists), excluded=min(dists) > 3))
    ver = pd.DataFrame(rows)
    sfx = "_holdout" if HOLDOUT else ""
    inst.to_csv(ROOT / f"results/boundary_instances{sfx}.csv", index=False)
    vp.to_csv(ROOT / f"results/boundary_voynich{sfx}.csv", index=False)
    ver.to_csv(ROOT / f"results/boundary_verdicts{sfx}.csv", index=False)
    print(vp.round(4).to_string(index=False))
    print(ver.round(4).to_string(index=False))
    print(inst.groupby("family")[["B_eva", "B_glyph", "B_glyph2"]].agg(["min", "max"]).round(4).to_string())


def h073():
    rows = [l.rstrip("\n").split("\t", 1) for l in (ROOT / "data/corpora/lat_abbr_pages.tsv").read_text(encoding="utf-8").splitlines()]
    pages = {}
    for pid, text in rows:
        ws = [tuple(x) for x in (synth.normalise_word(w) for w in text.split()) if x]
        pages.setdefault(pid, []).append(ws)
    rng = random.Random(20261202)
    all_lines = [ln for p in pages.values() for ln in p]
    seqs = [ln[1:-1] for ln in all_lines if len(ln) >= 4]
    in_pairs = [(a[-1], b[0]) for s in seqs for a, b in zip(s, s[1:])]
    obs_in = mi(in_pairs)
    null_in = []
    for _ in range(1000):
        ps = []
        for s in seqs:
            fs = [w[0] for w in s[1:]]
            rng.shuffle(fs)
            ps.extend((a[-1], f) for a, f in zip(s, fs))
        null_in.append(mi(ps))
    trans = [(pid, ln[-1][-1], nx[0][0]) for pid, p in pages.items() for ln, nx in zip(p, p[1:]) if ln and nx]
    obs_lb = mi([(a, b) for _, a, b in trans])
    byp = {}
    for i, (pid, _, _) in enumerate(trans):
        byp.setdefault(pid, []).append(i)
    null_lb = []
    for _ in range(1000):
        fs = [b for _, _, b in trans]
        for idx in byp.values():
            vals = [fs[i] for i in idx]
            rng.shuffle(vals)
            for i, v in zip(idx, vals):
                fs[i] = v
        null_lb.append(mi([(a, f) for (_, a, _), f in zip(trans, fs)]))
    B_in = obs_in - np.mean(null_in)
    B_lb = obs_lb - np.mean(null_lb)
    p_in = (1 + (np.array(null_in) >= obs_in).sum()) / 1001
    out = dict(pages=len(pages), in_line_pairs=len(in_pairs), transitions=len(trans),
               B_in=float(B_in), p_in=float(p_in), B_lb=float(B_lb),
               ratio_lb_in=float(B_lb / B_in) if B_in else None,
               falsified=bool(B_in > 0.02 and p_in < 0.01 and B_lb < 0.5 * B_in))
    (ROOT / "results/h073.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if "--h073" in sys.argv:
        h073()
    else:
        h070()
