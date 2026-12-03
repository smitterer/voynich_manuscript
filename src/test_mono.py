"""Iteration 13, H-180: monosyllabic tone languages in phonetic script, measured directly on the
plaintext (h2, rigidity, order gain are invariant under relabelling).
Variants: vie_verse (a) NFC letters, (b) NFD (base letter, vowel mark, tone mark as units);
cmn_pinyin letters + tone digit.
P1: not excluded by the h2 rule of H-010/H-090; P2: rigidity >= 0.15; P3: order gain >= 1.2.
Output: results/h180.json
"""
import json
import random
import sys
import unicodedata
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metrics as M  # noqa: E402
import synth  # noqa: E402
import test_h090 as T9  # noqa: E402
import test_linebreak as LB  # noqa: E402
import test_slot_lines as SL  # noqa: E402
import test_syllabic as TS  # noqa: E402
import voy_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def words_of(variant):
    if variant == "cmn_pinyin":
        txt = (ROOT / "data/corpora/cmn_pinyin.txt").read_text(encoding="utf-8")
        return [list(w) for w in txt.split()]
    ws = synth.load_words("vie_verse")
    if variant == "vie_nfd":
        return [list(unicodedata.normalize("NFD", w)) for w in ws]
    return [list(w) for w in ws]


def measure(variant, n):
    ws = words_of(variant)[:n]
    rng = random.Random(1)
    t = synth.reflow(ws, variant, rng)
    b = M.basic(t)
    e = M.entropies(t)
    return dict(words=len(ws), h1=e["h1"], h2=e["h2"], rigidity=M.position_rigidity(t), sd_len=b["sd_len"],
                mean_len=b["mean_len"], B_in=LB.b_in(list(t.lines), rng, 100),
                order_gain=M.h2_null_shuffled_units(t, random.Random(1), 5)[0] - e["h2"])


def h2_rule(variant, holdout):
    n_voy = len(voy_text.build("eva", only_holdout=holdout).words)
    n = min(len(words_of(variant)), n_voy)
    c = measure(variant, n)
    with ProcessPoolExecutor() as ex:
        pts = list(ex.map(T9.voy_h2, [(s, cm, holdout, n, None) for s, cm in T9.VARIANTS]))
        sig = [float(np.std(list(ex.map(T9.voy_h2, [(s, cm, holdout, n, b) for b in range(100)]))))
               for s, cm in T9.VARIANTS]
    dist = min((c["h2"] - p) / s for p, s in zip(pts, sig))
    return dict(N=n, text=c, voynich_h2=pts, voynich_sigma=sig, min_sigma_below=float(dist),
                excluded=bool(dist > 3))


def main():
    out = {}
    point, sigma = TS.reference()
    for v in ("vie_nfc", "vie_nfd", "cmn_pinyin"):
        r = dict(exploration=h2_rule(v, False))
        t = r["exploration"]["text"]
        r["z_vs_voynich"] = {k: (t[k] - point[k]) / sigma[k] for k in TS.KEYS}
        if not r["exploration"]["excluded"]:              # registered validation step
            r["holdout"] = h2_rule(v, True)
        out[v] = r
    ex_ = [v for v in out.values()]
    out["P1"] = any(not v["exploration"]["excluded"] and not v.get("holdout", {}).get("excluded", True) for v in ex_)
    out["P1_exploration_only"] = any(not v["exploration"]["excluded"] for v in ex_)
    out["P2"] = any(v["exploration"]["text"]["rigidity"] >= 0.15 for v in ex_)
    out["P3"] = any(v["exploration"]["text"]["order_gain"] >= 1.2 for v in ex_)
    # verse lines of vie_verse: R and line-above (letters NFC and NFD)
    lines = {}
    for name, form in (("vie_nfc", "NFC"), ("vie_nfd", "NFD")):
        pages = [[[tuple(unicodedata.normalize(form, w)) for w in ln] for ln in p] for p in LB.load_paged("vie_verse")]
        spages = [[["".join(w) for w in ln] for ln in p] for p in pages]
        lines[name] = dict(R=LB.ratio(pages, 1), line_above=SL.line_above(spages, 50, random.Random(131)))
    out["vie_lines"] = lines
    (ROOT / "results/h180.json").write_text(json.dumps(out, indent=1))
    for v in ("vie_nfc", "vie_nfd", "cmn_pinyin"):
        r = out[v]
        print(v, {k: round(x, 3) for k, x in r["exploration"]["text"].items()}, "minσ", round(r["exploration"]["min_sigma_below"], 1),
              "excl", r["exploration"]["excluded"], "HO", r.get("holdout", {}).get("min_sigma_below"), r.get("holdout", {}).get("excluded"))
        print("   z", {k: round(x, 1) for k, x in r["z_vs_voynich"].items()})
    print({k: out[k] for k in ("P1", "P1_exploration_only", "P2", "P3")})
    print(json.dumps(lines, indent=0))


if __name__ == "__main__":
    main()
