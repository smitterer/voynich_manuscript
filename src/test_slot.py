"""Iteration 8, H-120 (registered f85a957): syllabary in slot order (onset / nucleus / coda written
into Zattera slot zones P / K / S; every syllable one word). T1 rank, T2 100 random tables.
P1: all 5 metrics (EVA) within 3 sigma; P2: B_in >= B_voy - 3 sigma.
Validation (only if P1 or P2 holds): Voynich holdout, new reflow seed.
Output: results/h120_instances.csv, results/h120.json
"""
import json
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metrics as M  # noqa: E402
import synth  # noqa: E402
import test_edges as TE  # noqa: E402
import test_reduced as TR  # noqa: E402
import test_syllabic as TS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
KEYS = TS.KEYS
CUT = next((tuple(int(x) for x in a.split("=")[1].split(",")) for a in sys.argv if a.startswith("--cut=")), None)
STEM = f"h162_{CUT[0]}_{CUT[1]}" if CUT else "h120"
CODES = ["lat", "ita", "pro", "gmh", "ces_old", "lat_verse", "haw", "lat_ger_mac", "ita_north",
         "bar_early", "san_verse"]


def run(args):
    code, mode, seed, reflow_seed = args
    ws = [list(w) for w in synth.load_words(code)]
    out = synth.slot_syllabary(ws, mode=mode, seed=seed, n_out=TE.n_voy(), cut=CUT)
    res = dict(plaintext=code, table=mode, seed=seed, reflow_seed=reflow_seed, words=len(out),
               **TE.five(out, code, reflow_seed))
    if mode == "rank":
        t = synth.reflow(out, code, random.Random(reflow_seed))
        res["order_gain"] = M.h2_null_shuffled_units(t, random.Random(1), 5)[0] - res["h2"]
    return res


def zs(df, point, sigma):
    for k in KEYS:
        df[f"z_{k}"] = (df[k] - point[k]) / sigma[k]
    df["max_abs_z"] = df[[f"z_{k}" for k in KEYS]].abs().max(axis=1)
    df["P1"] = df.max_abs_z <= 3
    df["P2"] = df.z_B_in >= -3
    return df


def main():
    point, sigma = TS.reference()
    jobs = [(c, "rank", 0, 0) for c in CODES] + [(c, "random", s, 0) for c in CODES for s in range(1, 101)]
    with ProcessPoolExecutor() as ex:
        df = zs(pd.DataFrame(list(ex.map(run, jobs, chunksize=4))), point, sigma)
    df.to_csv(ROOT / f"results/{STEM}_instances.csv", index=False)
    t1all = df[df.table == "rank"]
    summ = dict(P1_any=bool(t1all.P1.any()), P2_any=bool(t1all.P2.any()), per_plaintext={})
    for c, g in df.groupby("plaintext"):
        t1, t2 = g[g.table == "rank"].iloc[0], g[g.table == "random"]
        summ["per_plaintext"][c] = dict(
            T1={k: float(t1[k]) for k in KEYS}, T1_z={k: float(t1[f"z_{k}"]) for k in KEYS},
            T1_max_abs_z=float(t1.max_abs_z), order_gain=float(t1.order_gain),
            T2_min=float(t2.max_abs_z.min()), T2_median=float(t2.max_abs_z.median()),
            T2_P1_share=float(t2.P1.mean()), T2_B_in_median=float(t2.B_in.median()),
            T2_B_in_max=float(t2.B_in.max()), T2_P2_share=float(t2.P2.mean()),
            T1_better_than_95pct_T2=bool((t2.max_abs_z > t1.max_abs_z).mean() >= 0.95),
            T1_B_above_95pct_T2=bool((t2.B_in < t1.B_in).mean() >= 0.95))
    cand = t1all[t1all.P1 | t1all.P2]
    if len(cand):                                    # registered validation step
        hp, hs = TR.voy_holdout_reference()
        with ProcessPoolExecutor() as ex:
            val = zs(pd.DataFrame(list(ex.map(run, [(r.plaintext, "rank", 0, 1) for r in cand.itertuples()]))), hp, hs)
        val.to_csv(ROOT / f"results/{STEM}_holdout.csv", index=False)
        summ["holdout_reference"] = dict(point=hp, sigma=hs)
        summ["holdout"] = val[["plaintext", "B_in", "z_B_in", "max_abs_z", "P1", "P2"]].to_dict("records")
    (ROOT / f"results/{STEM}.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
