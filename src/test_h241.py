"""H-241: agreement of independent transliterations (IT, GC) with ZL on gap presence, by junction
class (almost always / optional / almost never a gap). Output: results/h241.json"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd
from rapidfuzz.distance import Levenshtein

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_corpus import leaf_of  # noqa: E402
from concordance import chars_and_bounds  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
holdout = set(json.loads((ROOT / "data/holdout.json").read_text())["holdout_leaves"])
L = pd.read_parquet(ROOT / "data/lines.parquet")
L = L[L.locus_type.str.startswith("P")]
L["ho"] = L.page.map(leaf_of).isin(holdout)
ref = L[L.translit == "ZL"].set_index("locus")

# junction classes from ZL, exploration
tot, gap = Counter(), Counter()
for r in ref[~ref.ho].itertuples():
    a, ab, _ = chars_and_bounds(r.words, r.seps, "Eva-")
    for i in range(1, len(a)):
        tot[(a[i - 1], a[i])] += 1
        gap[(a[i - 1], a[i])] += i in ab
cls = {}
for k, n in tot.items():
    if n >= 50:
        rt = gap[k] / n
        cls[k] = "immer" if rt >= 0.9 else ("nie" if rt < 0.1 else "wahlweise")

out = {}
for tid in ("IT", "GC"):
    oth = L[L.translit == tid].set_index("locus")
    for part, ho in (("exploration", False), ("holdout", True)):
        cnt = defaultdict(lambda: [0, 0])     # (class, zl_state) -> [agree, n]
        for loc in ref[ref.ho == ho].index.intersection(oth.index):
            r, o = ref.loc[loc], oth.loc[loc]
            a, ab, _ = chars_and_bounds(r.words, r.seps, "Eva-")
            b, bb, _ = chars_and_bounds(o.words, o.seps, o.alphabet)
            if not a or not b:
                continue
            m = {}
            for tag, i1, i2, j1, j2 in Levenshtein.opcodes(a, b):
                if tag == "equal":
                    for d in range(i2 - i1):
                        m[i1 + d] = j1 + d
            for i in range(1, len(a)):
                c = cls.get((a[i - 1], a[i]))
                if c is None or i not in m or i - 1 not in m or m[i] != m[i - 1] + 1:
                    continue
                state = ab.get(i, "none")
                if state == "-":
                    continue
                other_gap = m[i] in bb
                agree = other_gap if state in (".", ",") else not other_gap
                cnt[(c, state)][1] += 1
                cnt[(c, state)][0] += agree
        out[f"{tid}|{part}"] = {f"{c}|{s}": dict(agree=v[0], n=v[1], share=v[0] / v[1]) for (c, s), v in sorted(cnt.items())}
ok = all(out[k]["wahlweise|."]["share"] >= 0.85 and out[k]["wahlweise|none"]["share"] >= 0.90 for k in out)
out["H241_holds"] = bool(ok)
out["classes"] = dict(Counter(cls.values()))
(ROOT / "results/h241.json").write_text(json.dumps(out, indent=1))
for k, v in out.items():
    if isinstance(v, dict) and "|" in k:
        print(k)
        for kk, x in v.items():
            print(f"    {kk:14s} {x['share']:.3f}  (n={x['n']})")
print(out["classes"], out["H241_holds"])
