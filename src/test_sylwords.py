"""Iteration 15, H-200 (registered with H-190 results): syllables of polysyllabic languages as
separate words in their own letters (no table, no Voynich inventory).
Prediction: some text has h2 not excluded (rule of H-010), order gain >= 1.2 and B_in >= 0.144.
Output: results/h200.json
"""
import json
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metrics as M  # noqa: E402
import synth  # noqa: E402
import test_h090 as T9  # noqa: E402
import test_linebreak as LB  # noqa: E402
import test_syllabic as TS  # noqa: E402
import voy_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CODES = ["lat", "ita", "pro", "gmh", "ces_old", "lat_verse", "haw", "lat_ger_mac", "ita_north",
         "bar_early", "san_verse", "ita_verse", "ger_form"]


def syl_words(code):
    return [list("".join(p)) for w in synth.load_words(code) for p in synth._syllable_parts(w)]


def measure(args):
    code, n = args
    ws = syl_words(code)[:n]
    rng = random.Random(1)
    t = synth.reflow(ws, code, rng)
    b, e = M.basic(t), M.entropies(t)
    return code, dict(words=len(ws), h1=e["h1"], h2=e["h2"], rigidity=M.position_rigidity(t),
                      sd_len=float(b["sd_len"]), mean_len=float(b["mean_len"]),
                      B_in=LB.b_in(list(t.lines), rng, 100),
                      order_gain=M.h2_null_shuffled_units(t, random.Random(1), 5)[0] - e["h2"])


def voy_ref(holdout, n):
    with ProcessPoolExecutor() as ex:
        pts = list(ex.map(T9.voy_h2, [(s, cm, holdout, n, None) for s, cm in T9.VARIANTS]))
        sig = [float(np.std(list(ex.map(T9.voy_h2, [(s, cm, holdout, n, b) for b in range(100)]))))
               for s, cm in T9.VARIANTS]
    return pts, sig


def main():
    n = len(voy_text.build("eva").words)
    with ProcessPoolExecutor() as ex:
        res = dict(ex.map(measure, [(c, n) for c in CODES]))
    pts, sig = voy_ref(False, n)
    point, sigma = TS.reference()
    thr = point["B_in"] - 3 * sigma["B_in"]
    out = dict(texts={}, threshold_B=thr)
    for c, m in res.items():
        dist = min((m["h2"] - p) / s for p, s in zip(pts, sig))
        m.update(h2_min_sigma_below=float(dist), h2_excluded=bool(dist > 3),
                 z={k: (m[k] - point[k]) / sigma[k] for k in TS.KEYS},
                 holds=bool(dist <= 3 and m["order_gain"] >= 1.2 and m["B_in"] >= thr))
        out["texts"][c] = m
    winners = [c for c, m in out["texts"].items() if m["holds"]]
    if winners:                                           # registered validation step
        nh = len(voy_text.build("eva", only_holdout=True).words)
        import pandas as pd
        ho = pd.read_csv(ROOT / "results/boundary_voynich_holdout.csv")
        ho = ho[(ho.scheme == "eva") & (ho.comma_split)].iloc[0]
        hp, hs = voy_ref(True, nh)
        out["holdout"] = {}
        for c in winners:
            _, m = measure((c, nh))
            dist = min((m["h2"] - p) / s for p, s in zip(hp, hs))
            out["holdout"][c] = dict(h2=m["h2"], h2_min_sigma_below=float(dist), B_in=m["B_in"],
                                     threshold_B=float(ho.B - 3 * ho.sigma),
                                     holds=bool(dist <= 3 and m["B_in"] >= ho.B - 3 * ho.sigma))
    out["H200_exploration"] = bool(winners)
    out["H200_holds"] = bool(winners) and any(v["holds"] for v in out.get("holdout", {}).values())
    (ROOT / "results/h200.json").write_text(json.dumps(out, indent=1))
    for c, m in out["texts"].items():
        print(f"{c:12s} h1={m['h1']:.2f} h2={m['h2']:.3f} ({m['h2_min_sigma_below']:+.1f}σ) gain={m['order_gain']:.2f} rig={m['rigidity']:.3f} sd={m['sd_len']:.2f} ml={m['mean_len']:.2f} B={m['B_in']:.3f} holds={m['holds']}")
    print(out.get("holdout"), out["H200_exploration"], out["H200_holds"])


if __name__ == "__main__":
    main()
