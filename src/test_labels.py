"""Phase 4: H-040, H-041, H-042 (registered in hypotheses.md, commit bb8f026). Exploration only.

H-040 labels follow the same word grammar as running text: Zattera slot share and position
      rigidity (EVA) of label tokens vs. 1,000 length-stratified samples of paragraph tokens.
H-041 within-hand mutual information between label type (ZL locus type) and (i) first glyph unit
      (GLYPH_V1), (ii) length class; types permuted within page (if the page has >1 type) or
      within (hand, section); 10,000 permutations; Holm over 6 tests; excess >= 0.05 bit.
H-042 purity of recurring label forms (share whose occurrences all have one locus type) vs.
      types permuted among label loci of the same hand; 10,000 permutations; per hand + Holm.
Output: results/labels_tests.json
"""
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus  # noqa: E402
import metrics as M  # noqa: E402
from voytok import units  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
rng = random.Random(20261202)
NP = 10_000


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for k, i in enumerate(order):
        run = max(run, min(1.0, ps[i] * (len(ps) - k)))
        adj[i] = run
    return adj


def mi(xs, ys):
    n = len(xs)
    cxy, cx, cy = Counter(zip(xs, ys)), Counter(xs), Counter(ys)
    return sum(c / n * math.log2((c / n) / ((cx[x] / n) * (cy[y] / n))) for (x, y), c in cxy.items())


def rigidity_of(words):
    return M.position_rigidity(M.Text("", [[tuple(w)] for w in words]))


def h040(df):
    par = df[df.locus_generic == "paragraph"]
    lab = df[df.locus_generic == "label"]
    by_len = defaultdict(list)
    for w in par.word:
        by_len[len(w)].append(w)
    need = Counter(len(w) for w in lab.word)
    obs_slot = M.slot_coverage(list(lab.word))["slot_token_share"]
    obs_rig = rigidity_of(lab.word)
    slots, rigs = [], []
    for _ in range(1000):
        s = [w for L, k in need.items() for w in rng.choices(by_len.get(L) or by_len[max(by_len)], k=k)]
        slots.append(M.slot_coverage(s)["slot_token_share"])
        rigs.append(rigidity_of(s))
    q = lambda a: (float(np.quantile(a, 0.005)), float(np.quantile(a, 0.995)))  # noqa: E731
    si, ri = q(slots), q(rigs)
    falsified = not (si[0] <= obs_slot <= si[1]) or not (ri[0] <= obs_rig <= ri[1])
    return dict(n_labels=len(lab), slot_obs=obs_slot, slot_99=si, rigidity_obs=obs_rig, rigidity_99=ri,
                falsified=falsified)


GROUPS = {"Hand 4": ("4", {"Lz", "Ls", "La", "L0"}, {"Astro", "Kosmo"}),
          "Hand 2": ("2", {"Ln", "Lt"}, None), "Hand 1": ("1", {"Lc", "Lf"}, None)}


def h041(df):
    lab = df[df.locus_generic == "label"]
    tests = []
    for gname, (hand, types, sections) in GROUPS.items():
        g = lab[(lab.hand == hand) & lab.locus_type.isin(types)]
        if sections:
            g = g[g.section.isin(sections)]
        keep = g.locus_type.value_counts()
        g = g[g.locus_type.isin(keep[keep >= 10].index)]
        if g.locus_type.nunique() < 2:
            tests.append(dict(group=gname, skipped="fewer than 2 types with >=10 tokens"))
            continue
        multi = g.groupby("page").locus_type.nunique()
        block = [p if multi[p] > 1 else f"{h}|{s}" for p, h, s in zip(g.page, g.hand, g.section)]
        types_arr = list(g.locus_type)
        first = [units(w, "glyph")[0] for w in g.word]
        lencls = ["<=4" if len(w) <= 4 else ("5-6" if len(w) <= 6 else ">=7") for w in g.word]
        idx_by_block = defaultdict(list)
        for i, b in enumerate(block):
            idx_by_block[b].append(i)
        for fname, feat in [("first_unit", first), ("length_class", lencls)]:
            obs = mi(types_arr, feat)
            null = []
            for _ in range(NP):
                perm = types_arr[:]
                for idx in idx_by_block.values():
                    vals = [perm[i] for i in idx]
                    rng.shuffle(vals)
                    for i, v in zip(idx, vals):
                        perm[i] = v
                null.append(mi(perm, feat))
            null = np.array(null)
            tests.append(dict(group=gname, feature=fname, n=len(g), types=dict(Counter(types_arr)),
                              mi_obs=obs, mi_null=float(null.mean()), excess=obs - float(null.mean()),
                              p=float((1 + (null >= obs).sum()) / (1 + NP))))
    done = [t for t in tests if "p" in t]
    for t, a in zip(done, holm([t["p"] for t in done])):
        t["p_holm"] = a
        t["meets_prediction"] = a < 0.05 and t["excess"] >= 0.05
    return dict(tests=tests, falsified=not any(t.get("meets_prediction") for t in done))


def h042(df):
    lab = df[df.locus_generic == "label"]
    res = []
    for hand, g in lab.groupby("hand"):
        words, types = list(g.word), list(g.locus_type)
        rec = {w for w, c in Counter(words).items() if c >= 2}
        if len(rec) < 3 or len(set(types)) < 2:
            continue

        def purity(ts):
            by = defaultdict(set)
            for w, t in zip(words, ts):
                if w in rec:
                    by[w].add(t)
            return np.mean([len(v) == 1 for v in by.values()])
        obs = purity(types)
        null = np.array([purity(rng.sample(types, len(types))) for _ in range(NP)])
        res.append(dict(hand=hand, n_label_tokens=len(words), recurring_forms=len(rec),
                        type_counts=dict(Counter(types)), purity_obs=float(obs), purity_null=float(null.mean()),
                        p=float((1 + (null >= obs).sum()) / (1 + NP))))
    for r, a in zip(res, holm([r["p"] for r in res])):
        r["p_holm"] = a
    return dict(per_hand=res, falsified=not any(r["p_holm"] < 0.05 for r in res))


def main():
    df = corpus.load(include_holdout=False, clean_only=True)
    out = {"H-040": h040(df), "H-041": h041(df), "H-042": h042(df)}
    (ROOT / "results/labels_tests.json").write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__" and "--followup" not in sys.argv and "--holdout" not in sys.argv:
    main()


# ---------------------------------------------------------------- H-043 / H-044 (registered after H-042/H-040)

def h043(df):
    lab = df[df.locus_generic == "label"]
    res = []
    for hand, g in lab.groupby("hand"):
        first = g.drop_duplicates(["word", "page"])
        pages_per = first.groupby("word").page.nunique()
        multi = set(pages_per[pages_per >= 2].index)
        items = first[first.word.isin(multi)]
        if len(multi) < 5:
            continue
        words, types = list(items.word), list(items.locus_type)

        def purity(ts):
            by = defaultdict(set)
            for w, t in zip(words, ts):
                by[w].add(t)
            return np.mean([len(v) == 1 for v in by.values()])
        obs = purity(types)
        null = np.array([purity(rng.sample(types, len(types))) for _ in range(NP)])
        res.append(dict(hand=hand, forms=len(multi), items=len(items), purity_obs=float(obs),
                        purity_null=float(null.mean()), p=float((1 + (null >= obs).sum()) / (1 + NP))))
    for r, a in zip(res, holm([r["p"] for r in res])):
        r["p_holm"] = a
    return dict(per_hand=res, falsified=not any(r["p_holm"] < 0.05 for r in res))


def _separable(slot_word):
    if slot_word is None or M.ZATTERA.match(slot_word):
        return None  # only non-conforming words are classified
    return any(M.ZATTERA.match(slot_word[:i]) and M.ZATTERA.match(slot_word[i:])
               for i in range(2, len(slot_word) - 1))


def h044(df):
    par = df[df.locus_generic == "paragraph"]
    lab = df[df.locus_generic == "label"]
    def nonconf(words):
        out = []
        for w in words:
            s = M.to_slot_alphabet(w)
            if s is not None and not M.ZATTERA.match(s):
                out.append((w, s))
        return out
    lab_nc = nonconf(lab.word)
    obs = np.mean([_separable(s) for _, s in lab_nc])
    by_len = defaultdict(list)
    for w, s in nonconf(par.word):
        by_len[len(w)].append(s)
    need = Counter(len(w) for w, _ in lab_nc)
    null = []
    for _ in range(1000):
        smp = [s for L, k in need.items() for s in rng.choices(by_len.get(L) or by_len[max(by_len)], k=k)]
        null.append(np.mean([_separable(s) for s in smp]))
    null = np.array(null)
    q95 = float(np.quantile(null, 0.95))
    return dict(label_nonconforming=len(lab_nc), separable_share_labels=float(obs),
                separable_share_par_mean=float(null.mean()), par_q95=q95, falsified=bool(obs <= q95))


if __name__ == "__main__" and "--followup" in sys.argv and "--holdout" not in sys.argv:
    _df = corpus.load(include_holdout=False, clean_only=True)
    _out = {"H-043": h043(_df), "H-044": h044(_df)}
    (ROOT / "results/labels_followup.json").write_text(json.dumps(_out, indent=1, default=str))
    print(json.dumps(_out, indent=1, default=str))


if __name__ == "__main__" and "--holdout" in sys.argv:
    _df = corpus.load(only_holdout=True, clean_only=True)
    _out = {"H-040": h040(_df), "H-043": h043(_df)}
    (ROOT / "results/labels_holdout.json").write_text(json.dumps(_out, indent=1, default=str))
    print(json.dumps(_out, indent=1, default=str))
