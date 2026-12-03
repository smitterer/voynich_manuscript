"""Iteration 11, H-160 (registered 6e87d3b): three-zone profile of Voynich words (P, K, S as in
H-120) against the syllable-part profile (onset, nucleus, coda) of 11 languages, without any
mapping: entropies and MI are invariant under relabelling.
Profile: H(P), H(K), H(S), I(P;K), I(K;S), I(P;S), I(S; next P); MI as excess over 20 permutations.
All 6 assignments of syllable parts to zones. Voynich within [min - 3 sigma, max + 3 sigma] of the
language envelope on all 7 -> compatible. Holdout only if the prediction holds.
Output: results/h160.json
"""
import itertools
import json
import math
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import synth  # noqa: E402
import voy_text  # noqa: E402
from metrics import to_slot_alphabet  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CODES = ["lat", "ita", "pro", "gmh", "ces_old", "lat_verse", "haw", "lat_ger_mac", "ita_north",
         "bar_early", "san_verse"]
KEYS = ["H_P", "H_K", "H_S", "I_PK", "I_KS", "I_PS", "I_next"]
N_PERM = 20


def H(c):
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values())


def mi_excess(a, b, rng):
    def mi(x, y):
        return H(Counter(x)) + H(Counter(y)) - H(Counter(zip(x, y)))
    obs = mi(a, b)
    null = []
    bb = list(b)
    for _ in range(N_PERM):
        rng.shuffle(bb)
        null.append(mi(a, bb))
    return obs - float(np.mean(null))


def profile(lines, seed=0):
    """lines: list of lists of (P, K, S) triples (units of one line, in order)."""
    rng = random.Random(seed)
    u = [x for ln in lines for x in ln]
    P, K, S = ([x[i] for x in u] for i in range(3))
    pairs = [(a[2], b[0]) for ln in lines for a, b in zip(ln, ln[1:])]
    return dict(H_P=H(Counter(P)), H_K=H(Counter(K)), H_S=H(Counter(S)),
                I_PK=mi_excess(P, K, rng), I_KS=mi_excess(K, S, rng), I_PS=mi_excess(P, S, rng),
                I_next=mi_excess([p[0] for p in pairs], [p[1] for p in pairs], rng),
                empty_P=P.count("") / len(u), empty_K=K.count("") / len(u), empty_S=S.count("") / len(u),
                n=len(u))


def voy_lines(only_holdout=False):
    """Per page: lines of zone triples; a word outside the slot model breaks the line run."""
    t = voy_text.build("eva", comma_is_space=True, only_holdout=only_holdout)
    pages = {}
    for ln, m in zip(t.lines, t.meta):
        run = []
        for w in ln:
            s = to_slot_alphabet("".join(w))
            mm = synth.SLOT_ZONES.match(s) if s else None
            if mm:
                run.append(mm.groups())
            else:
                if run:
                    pages.setdefault(m["page"], []).append(run)
                run = []
        if run:
            pages.setdefault(m["page"], []).append(run)
    return pages


def lang_profiles(args):
    code, n = args
    words = synth.load_words(code)
    t = synth.reflow([list(w) for w in words], code, random.Random(0))
    lines, cnt = [], 0
    for ln in t.lines:
        parts = [p for w in ln for p in synth._syllable_parts("".join(w))]
        if cnt + len(parts) > n:
            parts = parts[:n - cnt]
        if parts:
            lines.append(parts)
        cnt += len(parts)
        if cnt >= n:
            break
    out = {}
    for perm in itertools.permutations(range(3)):      # zone z takes syllable part perm[z]
        pl = [[tuple(x[perm[z]] for z in range(3)) for x in ln] for ln in lines]
        out["".join("OKC"[i] for i in perm)] = profile(pl)
    return code, out


def boot(args):
    b, only_holdout = args
    pages = voy_lines(only_holdout)
    rng = random.Random(10_000 + b)
    keys = sorted(pages)
    return profile([ln for k in rng.choices(keys, k=len(keys)) for ln in pages[k]], b)


def evaluate(only_holdout=False):
    pages = voy_lines(only_holdout)
    vp = profile([ln for p in pages.values() for ln in p])
    with ProcessPoolExecutor() as ex:
        bs = list(ex.map(boot, [(b, only_holdout) for b in range(100)]))
        langs = dict(ex.map(lang_profiles, [(c, vp["n"]) for c in CODES]))
    sigma = {k: float(np.std([x[k] for x in bs])) for k in KEYS}
    res = {}
    for a in ["".join("OKC"[i] for i in perm) for perm in itertools.permutations(range(3))]:
        comp = {}
        for k in KEYS:
            vals = [langs[c][a][k] for c in CODES]
            lo, hi = min(vals), max(vals)
            d = 0.0 if lo <= vp[k] <= hi else (vp[k] - hi if vp[k] > hi else vp[k] - lo)
            comp[k] = dict(lo=lo, hi=hi, voy=vp[k], dist_sigma=d / sigma[k])
        worst = max(comp, key=lambda k: abs(comp[k]["dist_sigma"]))
        res[a] = dict(components=comp, worst=worst, worst_sigma=comp[worst]["dist_sigma"],
                      compatible=bool(all(abs(c["dist_sigma"]) <= 3 for c in comp.values())))
    return dict(voynich=vp, sigma=sigma, languages=langs, assignments=res,
                any_compatible=bool(any(v["compatible"] for v in res.values())))


if __name__ == "__main__":
    out = dict(exploration=evaluate(False))
    if out["exploration"]["any_compatible"]:            # registered validation step
        out["holdout"] = evaluate(True)
    (ROOT / "results/h160.json").write_text(json.dumps(out, indent=1))
    e = out["exploration"]
    print({k: round(v, 3) for k, v in e["voynich"].items()}, {k: round(v, 4) for k, v in e["sigma"].items()})
    for a, v in e["assignments"].items():
        print(a, v["compatible"], v["worst"], round(v["worst_sigma"], 1),
              {k: (round(c["lo"], 2), round(c["hi"], 2), round(c["dist_sigma"], 1)) for k, c in v["components"].items()})
    for c in CODES:
        print(c, {k: round(v, 3) for k, v in e["languages"][c]["OKC"].items()})
    if "holdout" in out:
        for a, v in out["holdout"]["assignments"].items():
            print("HO", a, v["compatible"], v["worst"], round(v["worst_sigma"], 1))
