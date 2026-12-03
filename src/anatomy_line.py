"""Exploratory (exploration part; references for calibration).
A: which word-final context resembles the line start? JSD between the first-glyph distribution of
   line-initial words (continuation lines) and of words following a given final glyph.
B: position-specific similarity to the line above: mean ned(word j, word j of the line above)
   minus the mean when the words of the line above are shuffled (keeps both lines' content).
Output: results/anatomy_line.json"""
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from rapidfuzz.distance import Levenshtein

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus  # noqa: E402
import test_iter17 as T17  # noqa: E402
import test_linebreak as LB  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ned = Levenshtein.normalized_distance


def voy_pars(only_holdout=False, currier=None):
    """paragraphs: list of lists of lines; line = list of glyph-unit tuples."""
    df = corpus.load(only_holdout=only_holdout, clean_only=True)
    df = df[df.locus_generic == "paragraph"]
    if currier:
        df = df[df.currier == currier]
    pars = defaultdict(list)
    for (page, ln), g in df.groupby(["page", "line_num"], sort=False):
        g = g.sort_values("word_index")
        pars[(page, int(g.par_index.iloc[0]))].append((ln, [tuple(s.split()) for s in g.glyph]))
    return [[ws for _, ws in sorted(v)] for v in pars.values()]


def jsd(p, q):
    keys = set(p) | set(q)
    n, m = sum(p.values()), sum(q.values())
    out = 0.0
    for k in keys:
        a, b = p[k] / n, q[k] / m
        mid = (a + b) / 2
        if a:
            out += 0.5 * a * math.log2(a / mid)
        if b:
            out += 0.5 * b * math.log2(b / mid)
    return out


def start_context(pars, min_n=200):
    start = Counter()
    after = defaultdict(Counter)
    for p in pars:
        for i, ln in enumerate(p):
            if i >= 1 and ln and ln[0]:
                start[ln[0][0]] += 1
            for a, b in zip(ln, ln[1:]):
                if a and b:
                    after[a[-1]][b[0]] += 1
    res = {k: dict(n=sum(c.values()), jsd=jsd(start, c)) for k, c in after.items() if sum(c.values()) >= min_n}
    allc = Counter()
    for c in after.values():
        allc.update(c)
    return dict(n_start=sum(start.values()), contexts=res, jsd_all_midline=jsd(start, allc))


def vertical(pars, rng, n_perm=200, from_end=False):
    def pairs(shuffle):
        vals = []
        for p in pars:
            for up, ln in zip(p, p[1:]):
                u = ["".join(w) for w in up]
                l = ["".join(w) for w in ln]
                if len(u) < 4 or len(l) < 4:
                    continue
                if shuffle:
                    u = u[:]
                    rng.shuffle(u)
                if from_end:
                    u, l = u[::-1], l[::-1]
                vals.extend(ned(a, b) for a, b in zip(l, u))
        return float(np.mean(vals)), len(vals)
    obs, n = pairs(False)
    null = [pairs(True)[0] for _ in range(n_perm)]
    return dict(n=n, obs=obs, null=float(np.mean(null)), effect=obs - float(np.mean(null)),
                z=(obs - float(np.mean(null))) / float(np.std(null)))


def ref_pars(code):
    if code == "timm":
        return [[[tuple(w) for w in ln] for ln in p] for p in T17.timm_pages()]
    return [[[tuple(w) for w in ln] for ln in p] for p in LB.load_paged(code)]


if __name__ == "__main__":
    rng = random.Random(5)
    out = dict(A={}, B={})
    for name, cur in (("voynich", None), ("voynich_A", "A"), ("voynich_B", "B")):
        pars = voy_pars(currier=cur)
        out["A"][name] = start_context(pars)
        out["B"][name] = dict(from_start=vertical(pars, rng), from_end=vertical(pars, rng, from_end=True))
    for code in ("timm", "san_verse", "ita_verse", "ger_form", "lat_verse", "vie_verse"):
        pars = ref_pars(code)[:120]
        out["B"][code] = dict(from_start=vertical(pars, rng, 100), from_end=vertical(pars, rng, 100, from_end=True))
    (ROOT / "results/anatomy_line.json").write_text(json.dumps(out, indent=1))
    for name, v in out["A"].items():
        print(name, "n_start", v["n_start"], "all midline", round(v["jsd_all_midline"], 4))
        for k, c in sorted(v["contexts"].items(), key=lambda kv: kv[1]["jsd"]):
            print(f"    after -{k:5s} n={c['n']:5d} JSD={c['jsd']:.4f}")
    for name, v in out["B"].items():
        print(f"{name:12s} start: effect={v['from_start']['effect']:+.4f} z={v['from_start']['z']:+.1f} n={v['from_start']['n']}   end: effect={v['from_end']['effect']:+.4f} z={v['from_end']['z']:+.1f}")
