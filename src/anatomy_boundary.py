"""Exploratory anatomy of the word-boundary dependency (not a registered test; exploration part
only, holdout untouched). Output: results/anatomy_boundary.json
1 nulls: within line / same position in line (within page) / same position (within Currier language)
2 pointwise contributions per (last, first) pair (GLYPH_V1 units)
3 subsets: Currier A/B, hands, sections; similarity of the pair pattern A vs. B
4 concentration on frequent words / distinct word pairs
5 distance k = 1..3; 6 other edge combinations
"""
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import synth  # noqa: E402
import test_iter17 as T17  # noqa: E402
import test_linebreak as LB  # noqa: E402
import voy_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
rng = random.Random(20261203)


def mi(pairs):
    n = len(pairs)
    cxy, cx, cy = Counter(pairs), Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    return sum(c / n * math.log2((c / n) / ((cx[x] / n) * (cy[y] / n))) for (x, y), c in cxy.items())


def records(lines, meta, k=1, ea=-1, eb=0):
    """mid-word pairs at distance k: dict(a, b, line id, position j, meta)."""
    out = []
    for li, (ln, m) in enumerate(zip(lines, meta)):
        if len(ln) < 4:
            continue
        s = ln[1:-1]
        for j in range(len(s) - k):
            if len(s[j]) and len(s[j + k]):
                out.append(dict(a=s[j][ea], b=s[j + k][eb], wa="".join(s[j]), wb="".join(s[j + k]),
                                line=li, pos=j, **m))
    return out


def excess(recs, group, n_perm=100):
    """MI(a;b) minus mean MI with b permuted within groups defined by `group`(record)."""
    obs = mi([(r["a"], r["b"]) for r in recs])
    by = defaultdict(list)
    for i, r in enumerate(recs):
        by[group(r)].append(i)
    bs = [r["b"] for r in recs]
    null = []
    for _ in range(n_perm):
        nb = list(bs)
        for idx in by.values():
            vals = [bs[i] for i in idx]
            rng.shuffle(vals)
            for i, v in zip(idx, vals):
                nb[i] = v
        null.append(mi([(r["a"], x) for r, x in zip(recs, nb)]))
    return obs - float(np.mean(null))


def pointwise(recs):
    n = len(recs)
    cxy = Counter((r["a"], r["b"]) for r in recs)
    cx, cy = Counter(r["a"] for r in recs), Counter(r["b"] for r in recs)
    out = {}
    for (x, y), c in cxy.items():
        out[(x, y)] = (c / n * math.log2((c / n) / ((cx[x] / n) * (cy[y] / n))), c, c / (cx[x] * cy[y] / n))
    return out


def voy(scheme):
    t = voy_text.build(scheme, comma_is_space=True)
    return list(t.lines), list(t.meta)


def main():
    out = {}
    lines, meta = voy("eva")
    R = records(lines, meta)
    out["n_pairs"] = len(R)
    out["nulls_eva"] = dict(
        within_line=excess(R, lambda r: r["line"]),
        same_pos_page=excess(R, lambda r: (r["page"], r["pos"])),
        same_pos_currier=excess(R, lambda r: (r["currier"], r["pos"])),
        same_pos_from_end_page=None,
        global_=excess(R, lambda r: 0))
    # position counted from the line end
    for r, in zip(R):
        pass
    L = {}
    for r in R:
        L[r["line"]] = max(L.get(r["line"], 0), r["pos"])
    out["nulls_eva"]["same_pos_from_end_page"] = excess(R, lambda r: (r["page"], L[r["line"]] - r["pos"]))

    gl, gm = voy("glyph")
    G = records(gl, gm)
    pw = pointwise(G)
    tot = sum(v[0] for v in pw.values())
    top = sorted(pw.items(), key=lambda kv: -abs(kv[1][0]))[:25]
    out["pointwise_glyph"] = dict(total_plugin_mi=tot, top=[dict(last=k[0], first=k[1], bits=v[0], n=v[1], obs_over_exp=v[2]) for k, v in top],
                                  share_top10_positive=sum(sorted((v[0] for v in pw.values() if v[0] > 0), reverse=True)[:10]) / sum(v[0] for v in pw.values() if v[0] > 0))
    # subsets
    sub = {}
    for key in ("currier", "hand", "section"):
        for val in sorted({r[key] for r in R}):
            rs = [r for r in R if r[key] == val]
            if len(rs) >= 800:
                sub[f"{key}={val}"] = dict(pairs=len(rs), B=excess(rs, lambda r: r["line"], 50))
    out["subsets_eva"] = sub
    pa, pb = pointwise([r for r in G if r["currier"] == "A"]), pointwise([r for r in G if r["currier"] == "B"])
    keys = [k for k in set(pa) & set(pb) if pa[k][1] >= 10 and pb[k][1] >= 10]
    out["A_vs_B_pattern"] = dict(common_pairs=len(keys),
                                 corr_log_ratio=float(np.corrcoef([math.log2(pa[k][2]) for k in keys], [math.log2(pb[k][2]) for k in keys])[0, 1]))
    # concentration
    wf = Counter(w for ln in lines for w in ("".join(x) for x in ln))
    top20 = {w for w, _ in wf.most_common(20)}
    out["concentration_eva"] = dict(
        without_top20_both=excess([r for r in R if not (r["wa"] in top20 and r["wb"] in top20)], lambda r: r["line"], 50),
        without_top20_any=excess([r for r in R if r["wa"] not in top20 and r["wb"] not in top20], lambda r: r["line"], 50),
        pairs_without_top20_any=sum(1 for r in R if r["wa"] not in top20 and r["wb"] not in top20),
        distinct_word_pairs=mi(list({(r["wa"], r["wb"]): (r["a"], r["b"]) for r in R}.values())),
        distinct_word_pairs_n=len({(r["wa"], r["wb"]) for r in R}),
        rare_words_only=excess([r for r in R if wf[r["wa"]] <= 3 and wf[r["wb"]] <= 3], lambda r: r["line"], 50),
        rare_pairs=sum(1 for r in R if wf[r["wa"]] <= 3 and wf[r["wb"]] <= 3))
    # distance and other edges
    out["distance_eva"] = {str(k): excess(records(lines, meta, k), lambda r: r["line"], 50) for k in (1, 2, 3)}
    out["edges_eva"] = {name: excess(records(lines, meta, 1, ea, eb), lambda r: r["line"], 50)
                        for name, (ea, eb) in dict(last_first=(-1, 0), first_first=(0, 0), last_last=(-1, -1), first_last=(0, -1)).items()}
    # references
    ref = {}
    for code in ("ita_north", "san_verse", "lat", "timm"):
        if code == "timm":
            ls = [ln for p in T17.as_units(T17.timm_pages()) for ln in p]
        elif code == "san_verse":
            ls = [[tuple(w) for w in ln] for p in LB.load_paged(code) for ln in p]
        else:
            ls = [[tuple(w) for w in ln] for ln in synth.reflow([list(w) for w in synth.load_words(code)[:28566]], code, random.Random(0)).lines]
        mm = [dict(page=i // 30, currier="x") for i in range(len(ls))]
        ref[code] = dict(distance={str(k): excess(records(ls, mm, k), lambda r: r["line"], 30) for k in (1, 2, 3)},
                         edges={name: excess(records(ls, mm, 1, ea, eb), lambda r: r["line"], 30)
                                for name, (ea, eb) in dict(last_first=(-1, 0), first_first=(0, 0), last_last=(-1, -1), first_last=(0, -1)).items()},
                         same_pos_page=excess(records(ls, mm), lambda r: (r["page"], r["pos"]), 30))
    out["references"] = ref
    (ROOT / "results/anatomy_boundary.json").write_text(json.dumps(out, indent=1))
    r3 = lambda d: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items()}  # noqa: E731
    print("pairs", out["n_pairs"]); print("nulls", r3(out["nulls_eva"]))
    print("pointwise total", round(tot, 4), "share top10", round(out["pointwise_glyph"]["share_top10_positive"], 3))
    for x in out["pointwise_glyph"]["top"]:
        print(f"   {x['last']:>4} -> {x['first']:<4} bits={x['bits']:+.4f} n={x['n']:5d} obs/exp={x['obs_over_exp']:.2f}")
    for k, v in sub.items():
        print("  ", k, r3(v))
    print("A vs B", r3(out["A_vs_B_pattern"])); print("conc", r3(out["concentration_eva"]))
    print("distance", r3(out["distance_eva"])); print("edges", r3(out["edges_eva"]))
    for c, v in ref.items():
        print(c, "dist", r3(v["distance"]), "edges", r3(v["edges"]), "samepos", round(v["same_pos_page"], 4))


if __name__ == "__main__":
    main()
