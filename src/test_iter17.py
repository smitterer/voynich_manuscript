"""Iteration 17: H-220 (Timm & Schinner's published sample text) and H-221 (edge adaptation vs.
word choice). Usage: test_iter17.py h220 | h221
Output: results/h220.json, results/h221.json
"""
import json
import math
import random
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metrics as M  # noqa: E402
import synth  # noqa: E402
import test_iter16 as T16  # noqa: E402
import test_linebreak as LB  # noqa: E402
import test_slot_lines as SL  # noqa: E402
import voy_text  # noqa: E402
from voytok import units  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def timm_pages():
    """Pages (29 lines, as text.lines_per_page of the sample) of lines of EVA strings."""
    rows = [ln.split() for ln in (ROOT / "data/raw/timm/sample/generated_text.txt").read_text().splitlines()
            if ln.strip() and not ln.startswith("#")]
    return [rows[i:i + 29] for i in range(0, len(rows), 29)]


def voy_pages(n=None, only_holdout=False):
    t = voy_text.build("eva", comma_is_space=True, only_holdout=only_holdout)
    if n:
        t = M.truncate(t, n)
    pages = defaultdict(list)
    for ln, m in zip(t.lines, t.meta):
        pages[m["page"]].append(["".join(w) for w in ln])
    return list(pages.values())


def as_units(pages):
    return [[[tuple(units(w, "eva")) for w in ln] for ln in p] for p in pages]


def describe(pages, seed=1):
    up = as_units(pages)
    t = M.Text("x", [ln for p in up for ln in p])
    b, e = M.basic(t), M.entropies(t)
    r = LB.ratio(up, seed)
    return dict(words=sum(len(ln) for p in pages for ln in p), lines=sum(len(p) for p in pages),
                B_in=r["B_in"], B_lb=r["B_lb"], R=r["R"],
                line_above=SL.line_above(pages, 50, random.Random(131)),
                adjacent=T16.adjacent_effect(pages, random.Random(7)),
                h2=e["h2"], order_gain=M.h2_null_shuffled_units(t, random.Random(1), 5)[0] - e["h2"],
                rigidity=M.position_rigidity(t), sd_len=float(b["sd_len"]), mean_len=float(b["mean_len"]))


def boot_b(args):
    n, b = args
    pages = as_units(voy_pages(n))
    rng = random.Random(10_000 + b)
    sample = rng.choices(pages, k=len(pages))
    return LB.b_in([ln for p in sample for ln in p], rng, 30)


def h220():
    tp = timm_pages()
    d = describe(tp)
    v = describe(voy_pages(d["words"]))
    with ProcessPoolExecutor() as ex:
        sig = float(np.std(list(ex.map(boot_b, [(d["words"], b) for b in range(100)]))))
    thr = v["B_in"] - 3 * sig
    out = dict(timm=d, voynich_same_N=v, sigma_B=sig, threshold_B=thr,
               cond=dict(B=bool(d["B_in"] >= thr), R=bool(d["B_in"] >= 0.02 and d["R"] <= 0.30),
                         above=bool(d["line_above"]["z"] <= -3)))
    out["H220_holds"] = all(out["cond"].values())
    (ROOT / "results/h220.json").write_text(json.dumps(out, indent=1))
    for k in ("timm", "voynich_same_N"):
        x = out[k]
        print(k, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in x.items() if not isinstance(b, dict)},
              "above", {a: round(b, 4) for a, b in x["line_above"].items()}, "adj", {a: round(b, 4) for a, b in x["adjacent"].items()})
    print("sigma", sig, "thr", thr, out["cond"], out["H220_holds"])


def H(c):
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values())


def cond_mi(trip):
    """I(a; b | g) for triples (g, a, b), plug-in."""
    n = len(trip)
    return (H(Counter((g, a) for g, a, b in trip)) + H(Counter((g, b) for g, a, b in trip))
            - H(Counter(trip)) - H(Counter(g for g, a, b in trip)))


def cond_excess(trip, rng, n_perm=200):
    obs = cond_mi(trip)
    by = defaultdict(list)
    for i, (g, a, b) in enumerate(trip):
        by[g].append(i)
    null = []
    bs = [b for _, _, b in trip]
    for _ in range(n_perm):
        nb = list(bs)
        for idx in by.values():
            if len(idx) > 1:
                vals = [bs[i] for i in idx]
                rng.shuffle(vals)
                for i, v in zip(idx, vals):
                    nb[i] = v
        null.append(cond_mi([(g, a, x) for (g, a, _), x in zip(trip, nb)]))
    return obs - float(np.mean(null))


def edge_shares(lines, seed=1):
    """lines: lists of unit tuples."""
    rng = random.Random(seed)
    seqs = [ln[1:-1] for ln in lines if len(ln) >= 4]
    pairs = [(a, b) for s in seqs if len(s) >= 2 for a, b in zip(s, s[1:]) if len(a) and len(b)]
    b_tot = LB.b_in(lines, rng, 200)
    b_end = cond_excess([(a[:-1], a[-1], b[0]) for a, b in pairs], rng)
    b_start = cond_excess([(b[1:], b[0], a[-1]) for a, b in pairs], rng)
    return dict(pairs=len(pairs), B_tot=b_tot, B_end=b_end, B_start=b_start,
                a_end=b_end / b_tot if b_tot > 0.02 else float("nan"),
                a_start=b_start / b_tot if b_tot > 0.02 else float("nan"))


def run221(name):
    if name in ("voynich", "voynich_holdout"):
        lines = [ln for p in as_units(voy_pages(only_holdout=name.endswith("holdout"))) for ln in p]
    elif name == "timm":
        lines = [ln for p in as_units(timm_pages()) for ln in p]
    elif name in ("san_verse", "ita_verse", "lat_verse"):
        lines = [[tuple(w) for w in ln] for p in LB.load_paged(name) for ln in p]
    else:
        t = synth.reflow([list(w) for w in synth.load_words(name)[:28566]], name, random.Random(0))
        lines = [[tuple(w) for w in ln] for ln in t.lines]
    return name, edge_shares(lines)


def h221():
    names = ["san_verse", "lat", "ita_north", "ita_verse", "gmh", "timm", "voynich"]
    with ProcessPoolExecutor() as ex:
        res = dict(ex.map(run221, names))
    valid = bool(res["san_verse"]["a_end"] >= 0.5 and res["san_verse"]["a_end"] > res["lat"]["a_end"])
    v = res["voynich"]
    out = dict(texts=res, calibration_valid=valid,
               exploration_holds=bool(max(v["a_end"], v["a_start"]) >= 0.5))
    if valid:
        res["voynich_holdout"] = run221("voynich_holdout")[1]
        h = res["voynich_holdout"]
        out["holdout_holds"] = bool(max(h["a_end"], h["a_start"]) >= 0.5)
        out["H221_holds"] = out["exploration_holds"] and out["holdout_holds"]
    (ROOT / "results/h221.json").write_text(json.dumps(out, indent=1))
    for k, x in res.items():
        print(f"{k:16s}", {a: round(b, 4) if isinstance(b, float) else b for a, b in x.items()})
    print({k: v for k, v in out.items() if k != "texts"})


if __name__ == "__main__":
    {"h220": h220, "h221": h221}[sys.argv[1]]()
