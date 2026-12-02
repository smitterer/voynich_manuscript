"""Phase 4: test the pre-registered families H-010..H-017 (hypotheses.md, commit bb8f026).

Computes, in parallel:
- for every family instance (generator x plaintext x seed x parameter): h2, sd_len, Δrep, Δed
  (permutation within page, 200 draws);
- for the Voynich exploration text in 6 variants (eva/glyph/glyph2 x comma split/merged): the
  same metrics, plus page-bootstrap σ (100 replicates x 30 permutations);
then applies the registered exclusion rule. Output: results/families_instances.csv,
results/families_voynich.csv, results/families_verdicts.csv
"""
from __future__ import annotations

import random
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metrics as M  # noqa: E402
import synth  # noqa: E402
import voy_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
LANGS = ["lat", "lat_abbr", "ita", "pro", "gmh", "ces_old", "heb", "ara"]
N_PERM, N_BOOT, N_PERM_BOOT = 200, 100, 30
VARIANTS = [(s, c) for s in ("eva", "glyph", "glyph2") for c in (True, False)]

FAMILIES = {  # family -> decisive metrics (as registered)
    "H-010 natural": ["h2", "drep", "ded"],
    "H-011 substitution": ["h2", "drep", "ded"],
    "H-012 abbreviation": ["drep", "ded"],
    "H-013 homophonic": ["h2", "drep", "ded"],
    "H-014 verbose": ["drep", "ded", "sd_len"],
    "H-015 naibbe": ["drep", "ded"],
    "H-016 anagram": ["drep", "ded"],
    "H-017 codebook": ["drep"],
}


def specs():
    out = []
    for lang in LANGS:
        out.append(("H-010 natural", "natural", lang, 1, None))
        out.append(("H-011 substitution", "substitution", lang, 1, None))
        for seed in (1, 2):
            for f in (1.5, 2.0, 3.0):
                out.append(("H-013 homophonic", "homophonic", lang, seed, f))
            out.append(("H-014 verbose", "verbose" if seed == 1 else "verbose_random", lang, seed, None))
            # Deviation from registration (documented in hypotheses.md): Greshko's tables encode
            # only the 23-letter Latin alphabet; heb/ara would need an extra transliteration choice.
            if lang not in ("heb", "ara"):
                for deck in (52, 78):
                    out.append(("H-015 naibbe", "naibbe", lang, seed, deck))
            out.append(("H-016 anagram", "anagram_random", lang, seed, None))
            out.append(("H-016 anagram", "anagram_sorted", lang, seed, None))
            out.append(("H-017 codebook", "codebook", lang, seed, 0 if seed == 1 else 10))
    out.append(("H-012 abbreviation", "natural", "lat_abbr", 1, None))
    for lang in ("lat", "ita"):
        out.append(("H-012 abbreviation", "abbreviated", lang, 1, None))
    return out


HOLDOUT = "--holdout" in sys.argv  # validation: Voynich = holdout only, instances truncated to its size
R2 = "--r2" in sys.argv  # R-2: as R-1 but permutation within (page, length)
MEDIAL = "--r1" in sys.argv or R2  # R-1 robustness: line-medial pairs, position-stratified null


def measure(t: M.Text, n_perm: int, seed: int) -> dict:
    rng = random.Random(seed)
    if MEDIAL:
        nm = M.neighbours_medial(t, rng, n_perm, by_length=R2)
        return dict(h2=M.entropies(t)["h2"], sd_len=M.basic(t)["sd_len"],
                    drep=nm["rep_obs"] - nm["rep_null"], ded=nm["ed_obs"] - nm["ed_null"])
    nb = M.neighbours(t, rng, n_perm)
    return dict(h2=M.entropies(t)["h2"], sd_len=M.basic(t)["sd_len"],
                drep=nb["adjacent_repeat_rate"]["obs"] - nb["adjacent_repeat_rate"]["null_mean"],
                ded=nb["adjacent_norm_edit_dist"]["obs"] - nb["adjacent_norm_edit_dist"]["null_mean"])


def run_instance(spec):
    fam, gen, lang, seed, param = spec
    rng = random.Random(1000 * seed + zlib.crc32(lang.encode()) % 997)  # hash() is salted per process
    n = len(voy_text.build("eva", only_holdout=HOLDOUT).words)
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
    t = synth.reflow(out, f"{gen}({lang})", rng)
    return dict(family=fam, generator=gen, lang=lang, seed=seed, param=param, **measure(t, N_PERM, seed))


def build_variant(scheme, comma):
    return voy_text.build(scheme, comma_is_space=comma, only_holdout=HOLDOUT)


def run_voynich_point(v):
    t = build_variant(*v)
    return dict(scheme=v[0], comma_split=v[1], **measure(t, N_PERM, 7))


def run_boot(args):
    v, b = args
    t = build_variant(*v)
    rng = random.Random(10_000 + b)
    pages = sorted({m["page"] for m in t.meta})
    by_page = {}
    for ln, m in zip(t.lines, t.meta):
        by_page.setdefault(m["page"], []).append(ln)
    lines, meta = [], []
    for k, p in enumerate(rng.choices(pages, k=len(pages))):
        for ln in by_page[p]:
            lines.append(ln)
            meta.append(dict(page=f"{p}#{k}"))
    return dict(scheme=v[0], comma_split=v[1], boot=b, **measure(M.Text("boot", lines, meta), N_PERM_BOOT, b))


def main():
    with ProcessPoolExecutor() as ex:
        inst = pd.DataFrame(list(ex.map(run_instance, specs())))
        vpt = pd.DataFrame(list(ex.map(run_voynich_point, VARIANTS)))
        boots = pd.DataFrame(list(ex.map(run_boot, [(v, b) for v in VARIANTS for b in range(N_BOOT)])))
    sfx = ("_holdout" if HOLDOUT else "") + ("_r2" if R2 else ("_r1" if MEDIAL else ""))
    inst.to_csv(ROOT / f"results/families_instances{sfx}.csv", index=False)
    sig = boots.groupby(["scheme", "comma_split"])[["h2", "drep", "ded", "sd_len"]].std().add_prefix("sigma_")
    vpt = vpt.merge(sig, left_on=["scheme", "comma_split"], right_index=True)
    vpt.to_csv(ROOT / f"results/families_voynich{sfx}.csv", index=False)

    rows = []
    for fam, decisive in FAMILIES.items():
        sub = inst[inst.family == fam]
        for m in ["h2", "drep", "ded", "sd_len"]:
            lo, hi = sub[m].min(), sub[m].max()
            dists = []
            for _, v in vpt.iterrows():
                x, s = v[m], v["sigma_" + m]
                d = (lo - x) / s if x < lo else ((x - hi) / s if x > hi else 0.0)
                dists.append(d)
            rows.append(dict(family=fam, metric=m, decisive=m in decisive, n_instances=len(sub),
                             env_min=lo, env_max=hi, voynich_min=vpt[m].min(), voynich_max=vpt[m].max(),
                             min_sigma_distance=min(dists), excluded=min(dists) > 3))
    ver = pd.DataFrame(rows)
    ver.to_csv(ROOT / f"results/families_verdicts{sfx}.csv", index=False)
    fam_v = ver[ver.decisive].groupby("family").excluded.any()
    print(vpt.round(4).to_string(index=False))
    print(ver.round(4).to_string(index=False))
    print("\nFAMILY FALSIFIED (registered rule):")
    print(fam_v.to_string())


if __name__ == "__main__":
    main()
