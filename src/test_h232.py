"""H-232 (q choice across the line break) and H-233 (position-preserving null on the holdout).
Output: results/h232.json, results/h233.json"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus  # noqa: E402
import voy_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
stems = set(json.loads((ROOT / "results/h230.json").read_text())["stems"])


def cases(only_holdout):
    """(q-form?, previous line ends in y?) for line-initial words of continuation lines."""
    df = corpus.load(only_holdout=only_holdout, clean_only=True)
    df = df[df.locus_generic == "paragraph"]
    lines = {}
    for (page, ln), g in df.groupby(["page", "line_num"], sort=False):
        g = g.sort_values("word_index")
        lines[(page, ln)] = (int(g.par_index.iloc[0]), [s.split() for s in g.glyph])
    out = []
    for (page, ln), (par, ws) in lines.items():
        prev = lines.get((page, ln - 1))
        if not prev or prev[0] != par or not ws or not prev[1]:
            continue
        w = "".join(ws[0])
        s = w[1:] if w.startswith("q") else w
        if s in stems:
            out.append((w.startswith("q"), prev[1][-1][-1] == "y"))
    return out


def diff(cs):
    y = [q for q, c in cs if c]
    o = [q for q, c in cs if not c]
    return (np.mean(y) if y else float("nan")) - (np.mean(o) if o else float("nan")), len(y), len(o), \
        (float(np.mean(y)) if y else None), (float(np.mean(o)) if o else None)


def summary(cs, seed=1):
    d, ny, no, ry, ro = diff(cs)
    rng = random.Random(seed)
    bs = [diff([rng.choice(cs) for _ in cs])[0] for _ in range(2000)]
    bs = [b for b in bs if b == b]
    return dict(n=len(cs), n_after_y=ny, n_other=no, rate_after_y=ry, rate_other=ro, diff=float(d),
                ci95=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))])


ex, ho = cases(False), cases(True)
r = dict(exploration=summary(ex), holdout=summary(ho), pooled=summary(ex + ho))
r["H232_holds"] = bool(r["pooled"]["n"] >= 150 and r["pooled"]["diff"] < 0.10)
(ROOT / "results/h232.json").write_text(json.dumps(r, indent=1))
for k, v in r.items():
    print(k, v)

import anatomy_boundary as AB  # noqa: E402
t = voy_text.build("eva", comma_is_space=True, only_holdout=True)
R = AB.records(list(t.lines), list(t.meta))
b_line = AB.excess(R, lambda x: x["line"])
b_pos = AB.excess(R, lambda x: (x["page"], x["pos"]))
h = dict(pairs=len(R), B_line_null=b_line, B_position_null=b_pos, ratio=b_pos / b_line,
         H233_holds=bool(b_pos >= 0.10 and b_pos >= 0.8 * b_line))
(ROOT / "results/h233.json").write_text(json.dumps(h, indent=1))
print(h)
