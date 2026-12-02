"""H-090 (registered, ef14a40): regional / mixed languages of the 15th c. in letter notation vs.
Voynich h2 at equal word count N = min(corpus, Voynich part). Voynich in 6 variants truncated to
N words, sigma by page bootstrap (100) at that size. Exploration and holdout.
Output: results/h090.json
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
import test_linebreak as LB  # noqa: E402
import voy_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
NEW = ["lat_ger_mac", "yid_old", "ita_north", "bar_early"]
VARIANTS = [(s, c) for s in ("eva", "glyph", "glyph2") for c in (True, False)]


def voy_h2(args):
    scheme, comma, holdout, n, boot = args
    t = M.truncate(voy_text.build(scheme, comma_is_space=comma, only_holdout=holdout), n)
    if boot is None:
        return M.entropies(t)["h2"]
    rng = random.Random(10_000 + boot)
    by_page = {}
    for ln, m in zip(t.lines, t.meta):
        by_page.setdefault(m["page"], []).append(ln)
    keys = sorted(by_page)
    lines = [ln for k in rng.choices(keys, k=len(keys)) for ln in by_page[k]]
    return M.entropies(M.Text("b", lines))["h2"]


def corpus_row(code, n, seed=1):
    ws = [list(w) for w in synth.load_words(code)[:n]]
    out = {}
    for kind, wl in [("natural", ws), ("substitution", synth.substitution(ws, random.Random(seed)))]:
        t = synth.reflow(wl, code, random.Random(seed))
        b = M.basic(t)
        out[kind] = dict(h2=M.entropies(t)["h2"], rigidity=M.position_rigidity(t), sd_len=b["sd_len"],
                         B_in=LB.b_in(t.lines, random.Random(seed), 100))
    return out


def main():
    res = {}
    for code in NEW:
        f = ROOT / f"data/corpora/{code}.txt"
        if not f.exists():
            res[code] = "not available"
            continue
        n_corpus = len(synth.load_words(code))
        verdict = {}
        for holdout in (False, True):
            n_voy = len(voy_text.build("eva", only_holdout=holdout).words)
            n = min(n_corpus, n_voy)
            c = corpus_row(code, n)
            with ProcessPoolExecutor() as ex:
                pts = list(ex.map(voy_h2, [(s, cm, holdout, n, None) for s, cm in VARIANTS]))
                sig = [float(np.std(list(ex.map(voy_h2, [(s, cm, holdout, n, b) for b in range(100)]))))
                       for s, cm in VARIANTS]
            ch2 = min(c["natural"]["h2"], c["substitution"]["h2"])
            dist = min((ch2 - p) / s for p, s in zip(pts, sig))
            verdict["holdout" if holdout else "exploration"] = dict(
                N=n, corpus=c, voynich_h2=dict(zip([f"{s}{'' if cm else ',merged'}" for s, cm in VARIANTS], pts)),
                voynich_sigma=sig, min_sigma_below=float(dist), excluded=bool(dist > 3))
        verdict["excluded_both"] = verdict["exploration"]["excluded"] and verdict["holdout"]["excluded"]
        res[code] = verdict
    res["prediction_all_excluded"] = all(v["excluded_both"] for v in res.values() if isinstance(v, dict))
    (ROOT / "results/h090.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
