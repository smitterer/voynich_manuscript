"""Iteration 12, H-170 (registered 1d6d963): clustering of types along the text (Montemurro &
Zanette style Delta I), Voynich words vs. words and syllables of natural texts.
Delta I = sum_w p(w) [H_shuffled(w) - H(w)] over types with freq >= 10, B consecutive blocks.
Output: results/h170.json
"""
import json
import math
import random
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import synth  # noqa: E402
import voy_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
WORD_CODES = ["lat", "ita", "pro", "gmh", "ces_old", "bar_early", "san_verse", "ita_verse"]
SYL_CODES = WORD_CODES + ["lat_verse", "haw", "lat_ger_mac", "ita_north", "ger_form"]
MIN_F, N_SHUF = 10, 10


def block_entropy_sum(tokens, nb, keep):
    """sum over kept types of f(w) * H(distribution of w over nb equal blocks)."""
    n = len(tokens)
    cnt = defaultdict(lambda: [0] * nb)
    for i, w in enumerate(tokens):
        if w in keep:
            cnt[w][min(i * nb // n, nb - 1)] += 1
    tot = 0.0
    for w, c in cnt.items():
        f = sum(c)
        tot += f * -sum(x / f * math.log2(x / f) for x in c if x)
    return tot


def delta_i(tokens, nb, seed=0, drop_block=None):
    if drop_block is not None:
        n = len(tokens)
        tokens = [w for i, w in enumerate(tokens) if min(i * 30 // n, 29) != drop_block]
        nb = nb - 1 if nb == 30 else nb
    freq = Counter(tokens)
    keep = {w for w, f in freq.items() if f >= MIN_F}
    m = sum(freq[w] for w in keep)
    obs = block_entropy_sum(tokens, nb, keep)
    rng = random.Random(seed)
    sh = []
    tt = list(tokens)
    for _ in range(N_SHUF):
        rng.shuffle(tt)
        sh.append(block_entropy_sum(tt, nb, keep))
    return (float(np.mean(sh)) - obs) / m, len(keep), m / len(tokens)


def lang_tokens(code, unit, n):
    words = synth.load_words(code)
    if unit == "word":
        toks = words
    else:
        toks = ["|".join(p) for w in words for p in synth._syllable_parts(w)]
    return toks[:n] if len(toks) >= n else None


def run(args):
    code, unit, n, nb = args
    toks = lang_tokens(code, unit, n)
    if toks is None:
        return None
    d, types, cov = delta_i(toks, nb)
    return dict(code=code, unit=unit, n=n, blocks=nb, delta_i=d, types=types, coverage=cov)


def voy_tokens(section=None, currier=None):
    t = voy_text.build("eva", comma_is_space=True)
    return ["".join(w) for ln, m in zip(t.lines, t.meta) for w in ln
            if (section is None or (m["section"] == section and m["currier"] == currier))]


def main():
    vt = voy_tokens()
    n = len(vt)
    out = dict(N=n, main={}, section={})
    with ProcessPoolExecutor() as ex:
        for nb in (30, 15, 60):
            v, types, cov = delta_i(vt, nb)
            jack = [delta_i(vt, 30, drop_block=b)[0] for b in range(30)] if nb == 30 else None
            sig = float(np.sqrt(29 / 30 * np.sum((np.array(jack) - np.mean(jack)) ** 2))) if jack else None
            res = [r for r in ex.map(run, [(c, "word", n, nb) for c in WORD_CODES]
                                     + [(c, "syl", n, nb) for c in SYL_CODES]) if r]
            out["main"][str(nb)] = dict(voynich=v, voynich_types=types, voynich_coverage=cov, sigma_jackknife=sig, texts=res)
        vs = voy_tokens("Rezepte", "B")
        v, types, cov = delta_i(vs, 10)
        res = [r for r in ex.map(run, [(c, "word", len(vs), 10) for c in WORD_CODES + ["lat_verse", "ita_north", "ger_form", "lat_ger_mac"]]
                                 + [(c, "syl", len(vs), 10) for c in SYL_CODES]) if r]
        out["section"] = dict(name="Rezepte / Currier B", N=len(vs), voynich=v, voynich_types=types, texts=res)
    sig = out["main"]["30"]["sigma_jackknife"]
    verdict = {}
    for nb, m in out["main"].items():
        w = [r["delta_i"] for r in m["texts"] if r["unit"] == "word"]
        s = [r["delta_i"] for r in m["texts"] if r["unit"] == "syl"]
        verdict[nb] = dict(voynich=m["voynich"], word_env=[min(w), max(w)], syl_env=[min(s), max(s)],
                           in_syl=bool(min(s) - 3 * sig <= m["voynich"] <= max(s) + 3 * sig),
                           in_word=bool(min(w) - 3 * sig <= m["voynich"] <= max(w) + 3 * sig))
    out["verdict"] = verdict
    (ROOT / "results/h170.json").write_text(json.dumps(out, indent=1))
    print("N", n, "sigma", sig)
    for nb, v in verdict.items():
        print(nb, {k: ([round(x, 4) for x in val] if isinstance(val, list) else (round(val, 4) if isinstance(val, float) else val)) for k, val in v.items()})
    for r in out["main"]["30"]["texts"]:
        print(" ", r["code"], r["unit"], round(r["delta_i"], 4), r["types"], round(r["coverage"], 2))
    print("section", out["section"]["N"], round(out["section"]["voynich"], 4))
    for r in out["section"]["texts"]:
        print(" ", r["code"], r["unit"], round(r["delta_i"], 4))


if __name__ == "__main__":
    main()
