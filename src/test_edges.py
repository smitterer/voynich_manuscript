"""Iteration 6 (registered 0d6b36e).

H-100: edge-faithful notation (A(first letter) + I(interior) + E(last letter), Voynich EVA
       inventories); T1 rank, T2 100 random tables, K 20 control tables (edges per word TYPE).
       5 metrics (EVA) against the Voynich exploration point, as H-091.
H-101: B_in of san_verse (written sandhi) in letters on its real half-verse lines >= 0.144.
H-102: H-101 and R = B_lb / B_in <= 0.5 on san_verse.
Validation (only if a prediction holds, as registered): Voynich holdout.
Usage: test_edges.py            -> all three
Output: results/h100_instances.csv, results/h100.json, results/h101.json
"""
import json
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import regex

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metrics as M  # noqa: E402
import synth  # noqa: E402
import test_linebreak as LB  # noqa: E402
import test_syllabic as TS  # noqa: E402
import voy_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
KEYS = TS.KEYS
CODES = ["lat", "ita", "pro", "gmh", "ces_old", "heb", "ara", "lat_verse", "haw",
         "lat_ger_mac", "yid_old", "ita_north", "bar_early", "san_verse"]
N_T2, N_K = 100, 20
DIGRAPH = regex.compile(r"kh|gh|ch|jh|ṭh|ḍh|th|dh|ph|bh|ai|au|.")


def n_voy():
    return len(voy_text.build("eva").words)


def five(words, name, seed):
    rng = random.Random(seed)
    t = synth.reflow(words, name, rng)
    b = M.basic(t)
    return dict(h2=M.entropies(t)["h2"], rigidity=M.position_rigidity(t), sd_len=b["sd_len"],
                mean_len=b["mean_len"], B_in=LB.b_in(list(t.lines), rng, 100))


def run(args):
    code, mode, seed = args
    ws = [list(w) for w in synth.load_words(code)[:n_voy()]]
    if mode == "plain":
        out = ws
    else:
        out = synth.edge_faithful(ws, mode=mode, seed=seed)
    return dict(plaintext=code, table=mode, seed=seed, words=len(ws), **five(out, code, seed))


def h100():
    codes = [c for c in CODES if (ROOT / f"data/corpora/{c}.txt").exists()]
    jobs = ([(c, "plain", 0) for c in codes] + [(c, "rank", 0) for c in codes]
            + [(c, "random", s) for c in codes for s in range(1, N_T2 + 1)]
            + [(c, "control", s) for c in codes for s in range(1, N_K + 1)])
    with ProcessPoolExecutor() as ex:
        df = pd.DataFrame(list(ex.map(run, jobs, chunksize=4)))
    point, sigma = TS.reference()
    for k in KEYS:
        df[f"z_{k}"] = (df[k] - point[k]) / sigma[k]
    df["max_abs_z"] = df[[f"z_{k}" for k in KEYS]].abs().max(axis=1)
    df["passes"] = df.max_abs_z <= 3
    df.to_csv(ROOT / "results/h100_instances.csv", index=False)
    summ = {}
    for c, g in df.groupby("plaintext"):
        t1 = g[g.table == "rank"].iloc[0]
        t2, k = g[g.table == "random"], g[g.table == "control"]
        summ[c] = dict(
            plain_B_in=float(g[g.table == "plain"].B_in.iloc[0]),
            T1={k_: float(t1[k_]) for k_ in KEYS}, T1_z={k_: float(t1[f"z_{k_}"]) for k_ in KEYS},
            T1_max_abs_z=float(t1.max_abs_z), T1_passes=bool(t1.passes),
            T2_min=float(t2.max_abs_z.min()), T2_median=float(t2.max_abs_z.median()),
            T2_pass_share=float(t2.passes.mean()), T2_B_in_median=float(t2.B_in.median()),
            K_B_in_median=float(k.B_in.median()), K_B_in_q95=float(k.B_in.quantile(0.95)),
            T1_B_above_K_q95=bool(t1.B_in > k.B_in.quantile(0.95)))
    summ["any_T1_passes"] = bool(df[df.table == "rank"].passes.any())
    summ["reference"] = dict(point=point, sigma=sigma)
    (ROOT / "results/h100.json").write_text(json.dumps(summ, indent=1))
    return summ


def iast_units(w):
    return tuple(DIGRAPH.findall(w))


def h101():
    pages = LB.load_paged("san_verse")                   # letters, real half-verse lines
    lines = [ln for p in pages for ln in p]
    rng = random.Random(20261202)
    b_letters = LB.b_in([[tuple(w) for w in ln] for ln in lines], rng, 1000)
    r = LB.ratio([[[tuple(w) for w in ln] for ln in p] for p in pages], 1, 1000)
    # chapter bootstrap sigma for B_in (reported only)
    boot = []
    for b in range(100):
        rb = random.Random(5000 + b)
        sample = [ln for p in rb.choices(pages, k=len(pages)) for ln in p]
        boot.append(LB.b_in([[tuple(w) for w in ln] for ln in sample], rb, 30))
    b_digraph = LB.b_in([[iast_units(w) for w in ln] for ln in lines], random.Random(3), 1000)
    flat = [list(w) for ln in lines for w in ln]
    pseudo = five(flat[:n_voy()], "san_verse", 0)
    thr = TS.reference()[0]["B_in"] - 3 * TS.reference()[1]["B_in"]
    out = dict(lines=len(lines), chapters=len(pages), words=len(flat),
               B_in_letters=b_letters, B_in_boot_sigma=float(np.std(boot)),
               threshold_exploration=thr, H101_holds=bool(b_letters >= thr),
               R=r, H102_holds=bool(b_letters >= thr and r["R"] <= 0.5),
               B_in_digraph_units=b_digraph, pseudo_lines_first_N=pseudo)
    if out["H101_holds"]:                                 # registered validation step
        ho = pd.read_csv(ROOT / "results/boundary_voynich_holdout.csv")
        ho = ho[(ho.scheme == "eva") & (ho.comma_split)].iloc[0]
        out["holdout"] = dict(B=float(ho.B), sigma=float(ho.sigma),
                              threshold=float(ho.B - 3 * ho.sigma),
                              holds=bool(b_letters >= ho.B - 3 * ho.sigma))
    (ROOT / "results/h101.json").write_text(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    a = h101()
    print(json.dumps(a, indent=1))
    s = h100()
    print(json.dumps(s, indent=1))
