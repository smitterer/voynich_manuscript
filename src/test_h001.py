"""H-001 (pre-registered in hypotheses.md): binding order vs. lexical similarity.

(a) recto/verso of the same leaf, (b) last page of leaf n -> first page of leaf n+1 in the
current order, (c) matched null: for each observed pair (p, q) a random pair (p', q') with
stratum(p') = stratum(p), stratum(q') = stratum(q), stratum = (hand, currier, section),
excluding (a)/(b) pairs. 10,000 null means; one-sided p; Cohen's d against the pair-level
null spread; Holm over the two tests. Exploration leaves only; pages >= 50 paragraph words.
Usage: test_h001.py [top_k] [scheme]   (pre-registered: 500 eva; others = sensitivity)
"""
import json
import random
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SEED, N_NULL, MIN_WORDS = 20261202, 10_000, 50


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    top_k = int(args[0]) if args else 500
    scheme = args[1] if len(args) > 1 else "eva"
    holdout_mode = "--holdout" in sys.argv
    df = corpus.load(include_holdout=holdout_mode, clean_only=True)
    df = df[df.locus_generic == "paragraph"]
    col = "word" if scheme == "eva" else "glyph"
    order = list(dict.fromkeys(df.page))
    size = df.groupby("page").size()
    pages = [p for p in order if size[p] >= MIN_WORDS]
    vocab = df[col].value_counts().index[:top_k]
    vidx = {w: i for i, w in enumerate(vocab)}
    vec = {}
    for p, g in df[df.page.isin(pages)].groupby("page"):
        v = np.zeros(len(vocab))
        for w in g[col]:
            if w in vidx:
                v[vidx[w]] += 1
        v /= len(g)
        vec[p] = v / (np.linalg.norm(v) or 1)
    meta = df.groupby("page").agg(leaf=("leaf", "first"), hand=("hand", "first"),
                                  currier=("currier", "first"), section=("section", "first"),
                                  quire=("quire", "first"), bifolio=("bifolio", "first"))
    stratum = {p: (meta.hand[p], meta.currier[p], meta.section[p]) for p in pages}
    side = {p: ("r" if re.match(r"f\d+r", p) else "v") for p in pages}

    leaves = list(dict.fromkeys(meta.leaf[p] for p in order))
    by_leaf = {lf: [p for p in pages if meta.leaf[p] == lf] for lf in leaves}
    A = [(r, v) for lf, ps in by_leaf.items() for r in ps if side[r] == "r" for v in ps if side[v] == "v"]
    B = []
    for l1, l2 in zip(leaves, leaves[1:]):
        if by_leaf[l1] and by_leaf[l2]:
            B.append((by_leaf[l1][-1], by_leaf[l2][0]))
    special = set(A) | set(B) | {(q, p) for p, q in A + B}
    if holdout_mode:  # registered: only pairs with at least one page on a holdout leaf
        hl = set(json.loads((ROOT / "data/holdout.json").read_text())["holdout_leaves"])
        inh = lambda p: meta.leaf[p] in hl  # noqa: E731
        A = [pq for pq in A if inh(pq[0]) or inh(pq[1])]
        B = [pq for pq in B if inh(pq[0]) or inh(pq[1])]
    by_str = {}
    for p in pages:
        by_str.setdefault(stratum[p], []).append(p)
    sim = lambda p, q: float(vec[p] @ vec[q])  # noqa: E731
    rng = random.Random(SEED)

    def null_pair(p, q):
        for _ in range(1000):
            a, b = rng.choice(by_str[stratum[p]]), rng.choice(by_str[stratum[q]])
            if a != b and (a, b) not in special:
                return a, b
        return None

    def test(pairs, name):
        pairs = [pq for pq in pairs if null_pair(*pq)]
        obs = np.mean([sim(*pq) for pq in pairs])
        null_means, pair_vals = [], []
        for _ in range(N_NULL):
            vals = [sim(*null_pair(*pq)) for pq in pairs]
            null_means.append(np.mean(vals))
            if len(pair_vals) < 20000:
                pair_vals.extend(vals)
        null_means = np.array(null_means)
        p = (1 + (null_means >= obs).sum()) / (1 + N_NULL)
        d = (obs - null_means.mean()) / np.std(pair_vals)
        return dict(test=name, n_pairs=len(pairs), obs_mean=round(obs, 4),
                    null_mean=round(float(null_means.mean()), 4), d=round(float(d), 3), p=float(p))
    if "--h002" in sys.argv:
        conj = lambda p, q: (meta.quire[p], meta.bifolio[p]) == (meta.quire[q], meta.bifolio[q])  # noqa: E731
        B1 = [pq for pq in B if conj(*pq)]
        B2 = [pq for pq in B if not conj(*pq)]
        print("conjoint openings:", B1)
        res = [test(B1, "(b1) conjoint transition vs matched null"),
               test(B2, "(b2) non-conjoint transition vs matched null")]
    else:
        res = [test(B, "(b) leaf transition vs matched null"), test(A, "(a) recto/verso same leaf vs matched null")]
    ps = sorted(range(2), key=lambda i: res[i]["p"])
    for rank, i in enumerate(ps):
        res[i]["p_holm"] = min(1.0, max(res[j]["p"] * (2 - k) for k, j in enumerate(ps[:rank + 1])))
    out = dict(hypothesis="H-002" if "--h002" in sys.argv else "H-001", top_k=top_k, scheme=scheme, pages=len(pages), results=res)
    print(json.dumps(out, indent=1))
    suffix = "" if (top_k, scheme) == (500, "eva") else f"_{top_k}_{scheme}"
    stem = ("h002" if "--h002" in sys.argv else "h001") + ("_holdout" if "--holdout" in sys.argv else "")
    (ROOT / f"results/{stem}{suffix}.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
