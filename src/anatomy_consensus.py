"""Exploratory follow-up to H-241: gap instability (as H-240, 6-grams) using only junctions on
which ZL, IT and GC agree (gap in all three or in none); windows with any other junction are
dropped. Exploration part. Output: results/anatomy_consensus.json"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd
from rapidfuzz.distance import Levenshtein

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_corpus import leaf_of  # noqa: E402
from concordance import chars_and_bounds  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
K = 6
holdout = set(json.loads((ROOT / "data/holdout.json").read_text())["holdout_leaves"])
L = pd.read_parquet(ROOT / "data/lines.parquet")
L = L[L.locus_type.str.startswith("P") & ~L.page.map(leaf_of).isin(holdout)]
T = {t: L[L.translit == t].set_index("locus") for t in ("ZL", "IT", "GC")}
common = T["ZL"].index.intersection(T["IT"].index).intersection(T["GC"].index)


def other_state(a, o):
    b, bb, _ = chars_and_bounds(o.words, o.seps, o.alphabet)
    m = {}
    for tag, i1, i2, j1, j2 in Levenshtein.opcodes(a, b):
        if tag == "equal":
            for d in range(i2 - i1):
                m[i1 + d] = j1 + d
    return {i: (m[i] in bb) for i in range(1, len(a)) if i in m and i - 1 in m and m[i] == m[i - 1] + 1}


occ_c, occ_z = defaultdict(list), defaultdict(list)
n_j = n_cons = 0
for loc in common:
    r = T["ZL"].loc[loc]
    a, ab, _ = chars_and_bounds(r.words, r.seps, "Eva-")
    if len(a) < K:
        continue
    si, sg = other_state(a, T["IT"].loc[loc]), other_state(a, T["GC"].loc[loc])
    cons, zl = [], []
    for i in range(1, len(a)):
        z = ab.get(i)
        zgap = z in (".", ",")
        zl.append(zgap)
        n_j += 1
        if z == "," or z == "-" or i not in si or i not in sg or not (si[i] == sg[i] == zgap):
            cons.append(None)
        else:
            cons.append(zgap)
            n_cons += 1
    for i in range(len(a) - K + 1):
        seq = a[i:i + K]
        occ_z[seq].append(tuple(zl[i:i + K - 1]))
        w = cons[i:i + K - 1]
        if None not in w:
            occ_c[seq].append(tuple(w))


def inst(occ):
    sites = unstable = 0
    for gs in occ.values():
        if len(gs) < 2:
            continue
        for j in range(K - 1):
            col = [x[j] for x in gs]
            if any(col):
                sites += 1
                unstable += not all(col)
    return dict(repeated=sum(1 for v in occ.values() if len(v) >= 2), sites=sites, unstable_share=unstable / sites)


out = dict(junctions=n_j, consensus_share=n_cons / n_j, zl_all=inst(occ_z), consensus_only=inst(occ_c))
(ROOT / "results/anatomy_consensus.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
