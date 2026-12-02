"""H-091 (registered, ef14a40): syllabic notation (syllable type -> fixed Voynich glyph group).
T1 = rank coupling; T2 = 100 random tables per plaintext (calibration). Metrics (EVA): h2,
rigidity, sd_len, mean_len, B_in; z against the Voynich exploration text (EVA, ',' as break).
Usage: test_syllabic.py [codes...]   (default: all vowel-script plaintexts available)
Output: results/h091_instances.csv, results/h091.json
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
import test_linebreak as LB  # noqa: E402
import voy_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
H092 = "--h092" in sys.argv
KEYS = ["h2", "rigidity", "sd_len", "mean_len", "B_in"]
DEFAULT = ["lat", "ita", "pro", "gmh", "ces_old", "lat_verse", "haw", "lat_ger_mac", "ita_north", "bar_early"]


def reference():
    g = json.loads((ROOT / "results/generators_voynich.json").read_text())
    b = pd.read_csv(ROOT / "results/boundary_voynich.csv")
    b = b[(b.scheme == "eva") & (b.comma_split)].iloc[0]
    point = {k: g["point"][k] for k in KEYS[:4]} | {"B_in": float(b.B)}
    sigma = {k: g["sigma"][k] for k in KEYS[:4]} | {"B_in": float(b.sigma)}
    return point, sigma


def run(args):
    code, mode, seed = args
    n = len(voy_text.build("eva").words)
    if H092:
        ws = [list(w) for w in synth.load_words(code)]
        out = synth.syllable_words(ws, mode=mode, seed=seed, n_out=n)
    else:
        ws = [list(w) for w in synth.load_words(code)[:n]]
        out = synth.syllabic(ws, mode=mode, seed=seed)
    rng = random.Random(seed)
    t = synth.reflow(out, code, rng)
    b = M.basic(t)
    lines = [ln for ln in t.lines]
    v = dict(h2=M.entropies(t)["h2"], rigidity=M.position_rigidity(t), sd_len=b["sd_len"],
             mean_len=b["mean_len"], B_in=LB.b_in(lines, rng, 100))
    return dict(plaintext=code, table=mode, seed=seed, words=len(ws), **v)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    codes = [c for c in (args or DEFAULT) if (ROOT / f"data/corpora/{c}.txt").exists()]
    jobs = [(c, "rank", 0) for c in codes] + [(c, "random", s) for c in codes for s in range(1, 101)]
    with ProcessPoolExecutor() as ex:
        df = pd.DataFrame(list(ex.map(run, jobs)))
    point, sigma = reference()
    for k in KEYS:
        df[f"z_{k}"] = (df[k] - point[k]) / sigma[k]
    df["max_abs_z"] = df[[f"z_{k}" for k in KEYS]].abs().max(axis=1)
    df["passes"] = df.max_abs_z <= 3
    stem = "h092" if H092 else "h091"
    df.to_csv(ROOT / f"results/{stem}_instances.csv", index=False)
    summ = {}
    for c, g in df.groupby("plaintext"):
        t1 = g[g.table == "rank"].iloc[0]
        t2 = g[g.table == "random"]
        summ[c] = dict(T1_max_abs_z=float(t1.max_abs_z), T1_passes=bool(t1.passes),
                       T1_z={k: float(t1[f"z_{k}"]) for k in KEYS},
                       T2_min=float(t2.max_abs_z.min()), T2_q05=float(t2.max_abs_z.quantile(0.05)),
                       T2_median=float(t2.max_abs_z.median()), T2_pass_share=float(t2.passes.mean()))
    summ["any_T1_passes"] = bool(df[(df.table == "rank")].passes.any())
    # R for lat_verse in syllabic notation (real verse lines)
    if (ROOT / "data/corpora/lat_verse_pages.tsv").exists() and not H092:
        pages = LB.load_paged("lat_verse")
        flat = [w for p in pages for ln in p for w in ln]
        enc = synth.syllabic([list(w) for w in flat], mode="rank")
        it = iter([tuple(w) for w in enc])
        pages2 = [[[next(it) for _ in ln] for ln in p] for p in pages]
        summ["lat_verse_syllabic_R"] = LB.ratio(pages2, 1)
    (ROOT / f"results/{stem}.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
