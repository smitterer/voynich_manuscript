"""H-072 (registered, 41eaf08): Greshko's Naibbe tables vs. 100 random tables of the same shape
built from Voynich word parts. Measure: max |z| over h2, rigidity, sd_len, mean_len, msttr (EVA)
against the exploration text (sigma from results/generators_voynich.json).
Output: results/h072.csv, results/h072.json
"""
import json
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
from voytok import units  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
KEYS = ["h2", "rigidity", "sd_len", "mean_len", "msttr"]
REF = json.loads((ROOT / "results/generators_voynich.json").read_text())


def random_tables(seed):
    rng = random.Random(seed)
    uni0, ps0, _, _ = synth._naibbe_tables()
    c = Counter("".join(w) for w in voy_text.build("eva").words)
    forms = [w for w, k in c.items() if k >= 5]
    weights = [c[w] for w in forms]
    uni = {k: rng.choices(forms, weights)[0] for k in uni0}
    ps = {}
    for k in ps0:
        while True:
            u = units(rng.choices(forms, weights)[0], "glyph")
            if len(u) >= 2:
                break
        cut = rng.randrange(1, len(u))
        ps[k] = "".join(u[:cut]) if k.endswith("_prefix") else "".join(u[cut:])
    return uni, ps


def measure(words, seed):
    rng = random.Random(seed)
    t = synth.reflow(words, "x", rng)
    b = M.basic(t)
    v = dict(h2=M.entropies(t)["h2"], rigidity=M.position_rigidity(t), sd_len=b["sd_len"],
             mean_len=b["mean_len"], msttr=M.msttr(t))
    z = {k: (v[k] - REF["point"][k]) / REF["sigma"][k] for k in KEYS}
    return v, z


def run(args):
    lang, seed = args
    n = len(voy_text.build("eva").words)
    ws = [list(w) for w in synth.load_words(lang)[: 2 * n]]
    tables = None if seed == 0 else random_tables(seed)
    ct = synth.naibbe(ws, random.Random(1000 + seed), deck_size=78, tables=tables)[:n]
    v, z = measure(ct, seed)
    return dict(lang=lang, seed=seed, tables="greshko" if seed == 0 else "random", **v,
                **{f"z_{k}": z[k] for k in KEYS}, max_abs_z=max(abs(x) for x in z.values()))


def main():
    jobs = [(lang, s) for lang in ("lat", "ita") for s in range(0, 101)]
    with ProcessPoolExecutor() as ex:
        df = pd.DataFrame(list(ex.map(run, jobs)))
    df.to_csv(ROOT / "results/h072.csv", index=False)
    out = {}
    for lang, g in df.groupby("lang"):
        gr = g[g.tables == "greshko"].iloc[0]
        rnd = g[g.tables == "random"]
        q05 = float(rnd.max_abs_z.quantile(0.05))
        out[lang] = dict(greshko_max_abs_z=float(gr.max_abs_z), random_q05=q05,
                         random_median=float(rnd.max_abs_z.median()), random_min=float(rnd.max_abs_z.min()),
                         share_random_better=float((rnd.max_abs_z <= gr.max_abs_z).mean()),
                         greshko_z={k: float(gr[f"z_{k}"]) for k in KEYS},
                         random_median_z={k: float(rnd[f"z_{k}"].median()) for k in KEYS},
                         prediction_holds=bool(gr.max_abs_z < q05))
    out["falsified"] = not all(v["prediction_holds"] for v in out.values() if isinstance(v, dict))
    (ROOT / "results/h072.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
