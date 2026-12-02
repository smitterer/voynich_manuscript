"""Iteration 7, H-110 (registered 8d0c237): reduced phonetic script with positional forms.

Stage 1: T1 (rank mod k) for 14 plaintexts x k in {6..24, inf}, 5 metrics (EVA) vs. the Voynich
exploration point (sigma as H-091). P1: |z_h2| <= 3 and |z_rig| <= 3; P2: all 5 within 3 sigma.
Stage 2: 50 T2 partitions at the best k of each plaintext.
Validation (only if P1 or P2 holds): new reflow seed against the Voynich holdout
(page bootstrap, 100, same four metric functions; B_in from boundary_voynich_holdout.csv).
Output: results/h110_instances.csv, results/h110.json
"""
import json
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metrics as M  # noqa: E402
import synth  # noqa: E402
import test_edges as TE  # noqa: E402
import test_syllabic as TS  # noqa: E402
import voy_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
KEYS = TS.KEYS
KS = [6, 8, 10, 12, 14, 16, 18, 20, 24, None]
N_T2 = 50


def run(args):
    code, k, mode, seed, reflow_seed = args
    ws = [list(w) for w in synth.load_words(code)[:TE.n_voy()]]
    out = synth.reduced_positional(ws, k=k, mode=mode, seed=seed)
    return dict(plaintext=code, k=("inf" if k is None else k), table=mode, seed=seed,
                reflow_seed=reflow_seed, **TE.five(out, code, reflow_seed))


def zs(df, point, sigma):
    for key in KEYS:
        df[f"z_{key}"] = (df[key] - point[key]) / sigma[key]
    df["p1_dist"] = df[["z_h2", "z_rigidity"]].abs().max(axis=1)
    df["max_abs_z"] = df[[f"z_{key}" for key in KEYS]].abs().max(axis=1)
    df["P1"] = df.p1_dist <= 3
    df["P2"] = df.max_abs_z <= 3
    return df


def voy_holdout_reference():
    t = voy_text.build("eva", only_holdout=True)
    def four(tt):
        b = M.basic(tt)
        return dict(h2=M.entropies(tt)["h2"], rigidity=M.position_rigidity(tt),
                    sd_len=b["sd_len"], mean_len=b["mean_len"])
    point = four(t)
    by_page = {}
    for ln, m in zip(t.lines, t.meta):
        by_page.setdefault(m["page"], []).append(ln)
    pages = sorted(by_page)
    boots = []
    for b in range(100):
        rng = random.Random(10_000 + b)
        lines = [ln for p in rng.choices(pages, k=len(pages)) for ln in by_page[p]]
        boots.append(four(M.Text("b", lines)))
    sigma = {key: float(np.std([x[key] for x in boots])) for key in point}
    ho = pd.read_csv(ROOT / "results/boundary_voynich_holdout.csv")
    ho = ho[(ho.scheme == "eva") & (ho.comma_split)].iloc[0]
    point["B_in"], sigma["B_in"] = float(ho.B), float(ho.sigma)
    return point, sigma


def main():
    codes = [c for c in TE.CODES if (ROOT / f"data/corpora/{c}.txt").exists()]
    point, sigma = TS.reference()
    with ProcessPoolExecutor() as ex:
        s1 = pd.DataFrame(list(ex.map(run, [(c, k, "rank", 0, 0) for c in codes for k in KS])))
        s1 = zs(s1, point, sigma)
        best = s1.loc[s1.groupby("plaintext").p1_dist.idxmin()]
        jobs = [(r.plaintext, None if r.k == "inf" else int(r.k), "random", s, 0)
                for r in best.itertuples() for s in range(1, N_T2 + 1)]
        s2 = zs(pd.DataFrame(list(ex.map(run, jobs, chunksize=4))), point, sigma)
    df = pd.concat([s1, s2])
    df.to_csv(ROOT / "results/h110_instances.csv", index=False)
    summ = dict(P1_any=bool(s1.P1.any()), P2_any=bool(s1.P2.any()), per_plaintext={})
    for r in best.itertuples():
        t2 = s2[s2.plaintext == r.plaintext]
        g = s1[s1.plaintext == r.plaintext].set_index("k")
        summ["per_plaintext"][r.plaintext] = dict(
            best_k=r.k, best_p1_dist=float(r.p1_dist), best_max_abs_z=float(r.max_abs_z),
            best={key: float(getattr(r, key)) for key in KEYS},
            curve={str(k): dict(h2=float(g.loc[k, "h2"]), rigidity=float(g.loc[k, "rigidity"]),
                                B_in=float(g.loc[k, "B_in"])) for k in g.index},
            T2_p1_dist_median=float(t2.p1_dist.median()), T2_P1_share=float(t2.P1.mean()),
            T1_better_than_95pct_T2=bool((t2.p1_dist > r.p1_dist).mean() >= 0.95))
    cand = s1[s1.P1 | s1.P2]
    if len(cand):                                    # registered validation step
        hp, hs = voy_holdout_reference()
        with ProcessPoolExecutor() as ex:
            jobs = [(r.plaintext, None if r.k == "inf" else int(r.k), "rank", 0, 1)
                    for r in cand.itertuples()]
            val = zs(pd.DataFrame(list(ex.map(run, jobs))), hp, hs)
        val.to_csv(ROOT / "results/h110_holdout.csv", index=False)
        summ["holdout_reference"] = dict(point=hp, sigma=hs)
        summ["holdout"] = val[["plaintext", "k", "p1_dist", "max_abs_z", "P1", "P2"]].to_dict("records")
    (ROOT / "results/h110.json").write_text(json.dumps(summ, indent=1, default=str))
    print(json.dumps(summ, indent=1, default=str))


if __name__ == "__main__":
    main()
