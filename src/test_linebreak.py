"""Iteration 4 (registered, c58ba8a): line-break ratio R = B_lb / B_in.

B_in : MI excess last->first unit over mid-word pairs within a line (N-line null)
B_lb : MI excess over line breaks (last word of line n -> first word of line n+1, same page);
       null: first words permuted among the transitions of the same page
Usage:
  test_linebreak.py --voynich [--holdout]   Voynich R in 6 variants + page-bootstrap sigma
  test_linebreak.py --corpora               H-080 / H-081 / H-082 on the new corpora
  test_linebreak.py --h083 [--holdout]      edge-preserving anagram vs. Voynich B (rule of H-070)
"""
from __future__ import annotations

import json
import math
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metrics as M  # noqa: E402
import synth  # noqa: E402
import voy_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
HOLDOUT = "--holdout" in sys.argv
N_PERM = 200


def mi(pairs):
    n = len(pairs)
    if n == 0:
        return float("nan")
    cxy, cx, cy = Counter(pairs), Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    return sum(c / n * math.log2((c / n) / ((cx[x] / n) * (cy[y] / n))) for (x, y), c in cxy.items())


def b_in(lines, rng, n_perm):
    seqs = [ln[1:-1] for ln in lines if len(ln) >= 4]
    seqs = [s for s in seqs if len(s) >= 2]
    obs = mi([(a[-1], b[0]) for s in seqs for a, b in zip(s, s[1:])])
    null = []
    for _ in range(n_perm):
        ps = []
        for s in seqs:
            fs = [w[0] for w in s[1:]]
            rng.shuffle(fs)
            ps.extend((a[-1], f) for a, f in zip(s, fs))
        null.append(mi(ps))
    return obs - float(np.mean(null))


def b_lb(pages, rng, n_perm):
    """pages: list of lists of lines (consecutive within the page)."""
    trans = [(pi, ln[-1][-1], nx[0][0]) for pi, p in enumerate(pages) for ln, nx in zip(p, p[1:]) if ln and nx]
    obs = mi([(a, b) for _, a, b in trans])
    byp = {}
    for i, (pi, _, _) in enumerate(trans):
        byp.setdefault(pi, []).append(i)
    null = []
    for _ in range(n_perm):
        fs = [b for _, _, b in trans]
        for idx in byp.values():
            vals = [fs[i] for i in idx]
            rng.shuffle(vals)
            for i, v in zip(idx, vals):
                fs[i] = v
        null.append(mi([(a, f) for (_, a, _), f in zip(trans, fs)]))
    return obs - float(np.mean(null)), len(trans)


def ratio(pages, seed, n_perm=N_PERM):
    rng = random.Random(seed)
    lines = [ln for p in pages for ln in p]
    bi = b_in(lines, rng, n_perm)
    bl, nt = b_lb(pages, rng, n_perm)
    return dict(B_in=bi, B_lb=bl, R=(bl / bi) if bi >= 0.02 else float("nan"), transitions=nt)


# ---------------------------------------------------------------- Voynich

def voy_pages(scheme, comma):
    t = voy_text.build(scheme, comma_is_space=comma, only_holdout=HOLDOUT)
    pages = {}
    for ln, m in zip(t.lines, t.meta):
        pages.setdefault(m["page"], []).append(ln)
    return pages


def run_voy(v):
    pages = voy_pages(*v)
    return dict(scheme=v[0], comma_split=v[1], **ratio(list(pages.values()), 7))


def run_boot(args):
    v, b = args
    pages = voy_pages(*v)
    rng = random.Random(10_000 + b)
    keys = sorted(pages)
    sample = [pages[k] for k in rng.choices(keys, k=len(keys))]
    return dict(scheme=v[0], comma_split=v[1], **ratio(sample, b, 30))


def voynich():
    variants = [(s, c) for s in ("eva", "glyph", "glyph2") for c in (True, False)]
    with ProcessPoolExecutor() as ex:
        vp = pd.DataFrame(list(ex.map(run_voy, variants)))
        bs = pd.DataFrame(list(ex.map(run_boot, [(v, b) for v in variants for b in range(100)])))
    sig = bs.groupby(["scheme", "comma_split"]).agg(sigma_R=("R", "std"), sigma_B_in=("B_in", "std"),
                                                     sigma_B_lb=("B_lb", "std"))
    vp = vp.merge(sig, left_on=["scheme", "comma_split"], right_index=True)
    sfx = "_holdout" if HOLDOUT else ""
    vp.to_csv(ROOT / f"results/linebreak_voynich{sfx}.csv", index=False)
    print(vp.round(4).to_string(index=False))


# ---------------------------------------------------------------- corpora

def load_paged(code):
    pages = {}
    for row in (ROOT / f"data/corpora/{code}_pages.tsv").read_text(encoding="utf-8").splitlines():
        pid, text = row.split("\t", 1)
        ws = [x for x in (synth.normalise_word(w) for w in text.split()) if x]
        pages.setdefault(pid, []).append(ws)
    return list(pages.values())


def transform(pages, kind, seed):
    rng = random.Random(seed)
    flat = [w for p in pages for ln in p for w in ln]
    if kind == "natural":
        out = flat
    elif kind == "substitution":
        out = [tuple(x) for x in synth.substitution([list(w) for w in flat], rng)]
    elif kind == "homophonic":
        out = [tuple(x) for x in synth.homophonic([list(w) for w in flat], rng, factor=2.0)]
    elif kind == "anagram_edges":
        out = [tuple(x) for x in synth.anagram_edges([list(w) for w in flat], rng)]
    out = [tuple(w) for w in out]
    it = iter(out)
    return [[[next(it) for _ in ln] for ln in p] for p in pages]


def run_corpus(args):
    code, kind, seed = args
    pages = transform(load_paged(code), kind, seed)
    return dict(corpus=code, transform=kind, seed=seed, **ratio(pages, seed))


def corpora():
    prose_lines = ["lat_abbr", "fro_abbr"]  # registered: corpora with real manuscript lines + page ids
    jobs = [(c, k, s) for c in prose_lines for k in ("natural", "substitution", "homophonic", "anagram_edges")
            for s in (1, 2)]
    unit_jobs = [(c, k, s) for c in ("lat_verse", "lat_gloss") if (ROOT / f"data/corpora/{c}_pages.tsv").exists()
                 for k in ("natural", "substitution") for s in (1, 2)]
    with ProcessPoolExecutor() as ex:
        h080 = pd.DataFrame(list(ex.map(run_corpus, jobs)))
        h081 = pd.DataFrame(list(ex.map(run_corpus, unit_jobs))) if unit_jobs else pd.DataFrame()
    h080.to_csv(ROOT / "results/h080_instances.csv", index=False)
    if len(h081):
        h081.to_csv(ROOT / "results/h081_instances.csv", index=False)
    # extra descriptors for H-081 texts and H-082
    extra = {}
    for code in ["lat_verse", "lat_gloss", "haw"]:
        if not (ROOT / f"data/corpora/{code}.txt").exists():
            continue
        ws = synth.load_words(code)[:28566]
        t = synth.reflow([list(w) for w in ws], code, random.Random(1))
        b = M.basic(t)
        d = dict(words=len(ws), h2=M.entropies(t)["h2"], rigidity=M.position_rigidity(t), sd_len=b["sd_len"],
                 mean_len=b["mean_len"])
        if code == "haw":
            pages = {}
            for ln, m in zip(t.lines, t.meta):
                pages.setdefault(m["page"], []).append(ln)
            d.update(ratio(list(pages.values()), 1))
        extra[code] = d
    (ROOT / "results/iter4_corpora.json").write_text(json.dumps(extra, indent=1))
    print(h080.round(4).to_string(index=False))
    if len(h081):
        print(h081.round(4).to_string(index=False))
    print(json.dumps(extra, indent=1))


def h083():
    import test_boundary as TB
    specs = [("H-083 anagram_edges", "anagram_edges", lang, s, None)
             for lang in ["lat", "lat_abbr", "ita", "pro", "gmh", "ces_old", "heb", "ara"] for s in (1, 2)]
    TB.HOLDOUT = HOLDOUT
    with ProcessPoolExecutor() as ex:
        inst = pd.DataFrame(list(ex.map(TB.run_instance, specs)))
    sfx = "_holdout" if HOLDOUT else ""
    vp = pd.read_csv(ROOT / f"results/boundary_voynich{sfx}.csv")
    dists = [(v.B - inst[f"B_{v.scheme}"].max()) / v.sigma for _, v in vp.iterrows()]
    out = dict(env_max={s: float(inst[f"B_{s}"].max()) for s in ("eva", "glyph", "glyph2")},
               min_sigma_above=float(min(dists)), excluded=bool(min(dists) > 3))
    inst.to_csv(ROOT / f"results/h083_instances{sfx}.csv", index=False)
    (ROOT / f"results/h083{sfx}.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if "--voynich" in sys.argv:
        voynich()
    elif "--corpora" in sys.argv:
        corpora()
    elif "--h083" in sys.argv:
        h083()
