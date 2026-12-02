"""Phase 4: H-050 (self-citation grid) and H-051 (Naibbe + copying grid), registered in
hypotheses.md (commit 47d8797). Exploration text, EVA, ',' as word break.
Output: results/generators_grid.csv, results/generators_voynich.json
"""
from __future__ import annotations

import itertools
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
import voy_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
KEYS = ["h2", "rigidity", "sd_len", "mean_len", "msttr", "drep", "ded"]


def measure(t, n_perm, seed):
    rng = random.Random(seed)
    nb = M.neighbours(t, rng, n_perm)
    b = M.basic(t)
    return dict(h2=M.entropies(t)["h2"], rigidity=M.position_rigidity(t), sd_len=b["sd_len"],
                mean_len=b["mean_len"], msttr=M.msttr(t),
                drep=nb["adjacent_repeat_rate"]["obs"] - nb["adjacent_repeat_rate"]["null_mean"],
                ded=nb["adjacent_norm_edit_dist"]["obs"] - nb["adjacent_norm_edit_dist"]["null_mean"])


def voy():
    return voy_text.build("eva")


def boot(b):
    t = voy()
    rng = random.Random(10_000 + b)
    by_page = {}
    for ln, m in zip(t.lines, t.meta):
        by_page.setdefault(m["page"], []).append(ln)
    pages = sorted(by_page)
    lines, meta = [], []
    for k, p in enumerate(rng.choices(pages, k=len(pages))):
        for ln in by_page[p]:
            lines.append(ln)
            meta.append(dict(page=f"{p}#{k}"))
    return measure(M.Text("b", lines, meta), 30, b)


def to_text(lines_or_words, name, rng, is_lines):
    if is_lines:
        return M.Text(name, [[tuple(w) for w in ln] for ln in lines_or_words],
                      [dict(page=f"p{i // 30}") for i in range(len(lines_or_words))])
    return synth.reflow(lines_or_words, name, rng)


def run_h050(args):
    (W, mu, a, d), seed = args
    t0 = voy()
    seed_lines = [["".join(w) for w in ln] for ln in t0.lines[:20]]
    rng = random.Random(seed)
    lines = synth.self_citation(seed_lines, len(t0.words), rng, window=W, mu=mu, add_prefix=a, drop=d)
    return dict(hyp="H-050", params=f"W={W},mu={mu},a={a},d={d}", seed=seed,
                **measure(to_text(lines, "sc", rng, True), 200, seed))


def run_h051(args):
    (lang, c, k, mu), seed = args
    n = len(voy().words)
    rng = random.Random(seed)
    ws = [list(w) for w in synth.load_words(lang)[: 2 * n]]
    ct = synth.naibbe(ws, rng, deck_size=78)[:n]
    out = synth.copy_postprocess(ct, rng, c=c, k=k, mu=mu)
    return dict(hyp="H-051", params=f"{lang},c={c},k={k},mu={mu}", seed=seed,
                **measure(to_text(out, "hyb", rng, False), 200, seed))


def main():
    g50 = list(itertools.product([1, 3, 10], [0.5, 1, 1.5, 2], [0, 0.1, 0.2], [0, 0.1]))
    g51 = list(itertools.product(["lat", "ita"], [0.1, 0.2, 0.3], [3, 10], [0.5, 1]))
    with ProcessPoolExecutor() as ex:
        vp = measure(voy(), 200, 7)
        bs = pd.DataFrame(list(ex.map(boot, range(100))))
        r1 = list(ex.map(run_h050, [(p, 1) for p in g50]))
        r2 = list(ex.map(run_h051, [(p, 1) for p in g51]))
    sig = bs[KEYS].std().to_dict()
    df = pd.DataFrame(r1 + r2)
    for k in KEYS:
        df[f"z_{k}"] = (df[k] - vp[k]) / sig[k]
    df["max_abs_z"] = df[[f"z_{k}" for k in KEYS]].abs().max(axis=1)
    df["passes"] = df.max_abs_z <= 3
    # replicate passing points and the best point of each hypothesis with a new seed (registered)
    rep = []
    for hyp, g in df.groupby("hyp"):
        cand = list(g[g.passes].params) or [g.sort_values("max_abs_z").params.iloc[0]]
        rep.extend((hyp, p) for p in cand)
    with ProcessPoolExecutor() as ex:
        jobs = []
        for hyp, p in rep:
            if hyp == "H-050":
                vals = dict(x.split("=") for x in p.split(","))
                jobs.append(ex.submit(run_h050, ((int(vals["W"]), float(vals["mu"]), float(vals["a"]), float(vals["d"])), 2)))
            else:
                lang, *rest = p.split(",")
                vals = dict(x.split("=") for x in rest)
                jobs.append(ex.submit(run_h051, ((lang, float(vals["c"]), int(vals["k"]), float(vals["mu"])), 2)))
        reps = pd.DataFrame([j.result() for j in jobs])
    for k in KEYS:
        reps[f"z_{k}"] = (reps[k] - vp[k]) / sig[k]
    reps["max_abs_z"] = reps[[f"z_{k}" for k in KEYS]].abs().max(axis=1)
    reps["passes"] = reps.max_abs_z <= 3
    out = pd.concat([df, reps])
    out.to_csv(ROOT / "results/generators_grid.csv", index=False)
    (ROOT / "results/generators_voynich.json").write_text(json.dumps(dict(point=vp, sigma=sig), indent=1))
    print("Voynich", {k: round(v, 4) for k, v in vp.items()}, "\nsigma", {k: round(v, 4) for k, v in sig.items()})
    for hyp, g in df.groupby("hyp"):
        best = g.sort_values("max_abs_z").head(3)
        print(f"\n{hyp}: {g.passes.sum()} of {len(g)} grid points pass (seed 1)")
        print(best[["params", "max_abs_z"] + [f"z_{k}" for k in KEYS]].round(2).to_string(index=False))
    print("\nseed-2 replication:")
    print(reps[["hyp", "params", "max_abs_z", "passes"] + [f"z_{k}" for k in KEYS]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
