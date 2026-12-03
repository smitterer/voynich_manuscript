"""Exploratory (exploration part only): is word-initial q- a context-dependent variant of
o-initial words? Output: results/anatomy_q.json"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import voy_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
t = voy_text.build("glyph", comma_is_space=True)
lines = [["".join(w) for w in ln] for ln in t.lines]
units = [[tuple(w) for w in ln] for ln in t.lines]
meta = list(t.meta)
voc = Counter(w for ln in lines for w in ln)
out = {}

# 1 rate of q-initial words by context
ctx = defaultdict(lambda: [0, 0])          # context -> [q, total]
for ln, un, m in zip(lines, units, meta):
    for j, w in enumerate(ln):
        if j == 0:
            c = "line-initial"
        else:
            c = "after -" + un[j - 1][-1]
        for key in (c, f"{m['currier']}|{c}"):
            ctx[key][1] += 1
            ctx[key][0] += w.startswith("q")
out["q_rate_by_context"] = {k: dict(q=v[0], n=v[1], rate=v[0] / v[1]) for k, v in ctx.items() if v[1] >= 150}

# 2 matched stems: W (o-initial) and q+W both in the vocabulary
stems = [w for w in voc if w.startswith("o") and ("q" + w) in voc and voc[w] + voc["q" + w] >= 20]
tab = defaultdict(lambda: [0, 0])
per_stem = {}
for s in stems:
    per_stem[s] = defaultdict(lambda: [0, 0])
for ln, un in zip(lines, units):
    for j in range(1, len(ln)):
        w = ln[j]
        s = w[1:] if w.startswith("q") else w
        if s in per_stem:
            c = "y" if un[j - 1][-1] == "y" else "other"
            tab[c][1] += 1
            tab[c][0] += w.startswith("q")
            per_stem[s][c][1] += 1
            per_stem[s][c][0] += w.startswith("q")
out["matched_stems"] = dict(n_stems=len(stems), after_y=dict(q=tab["y"][0], n=tab["y"][1], rate=tab["y"][0] / tab["y"][1]),
                            after_other=dict(q=tab["other"][0], n=tab["other"][1], rate=tab["other"][0] / tab["other"][1]))
rows = []
for s, d in per_stem.items():
    if d["y"][1] >= 15 and d["other"][1] >= 15:
        rows.append(dict(stem=s, after_y=d["y"][0] / d["y"][1], n_y=d["y"][1], after_other=d["other"][0] / d["other"][1], n_other=d["other"][1]))
rows.sort(key=lambda r: -(r["n_y"] + r["n_other"]))
out["per_stem"] = rows
out["per_stem_higher_after_y"] = sum(r["after_y"] > r["after_other"] for r in rows)

# 3 what precedes: rate of -y final in the word BEFORE q-words vs before o-words of matched stems
# 4 q-words: what follows them? last glyph of q-words vs. o-words
fin = defaultdict(Counter)
for w, c in voc.items():
    for s in stems:
        pass
for ln, un in zip(lines, units):
    for w, u in zip(ln, un):
        s = w[1:] if w.startswith("q") else w
        if s in per_stem:
            fin["q" if w.startswith("q") else "o"][u[-1]] += 1
out["final_of_matched"] = {k: dict(v.most_common(6)) for k, v in fin.items()}
(ROOT / "results/anatomy_q.json").write_text(json.dumps(out, indent=1))
for k in sorted(out["q_rate_by_context"], key=lambda k: (("|" in k), -out["q_rate_by_context"][k]["n"])):
    v = out["q_rate_by_context"][k]
    print(f"{k:22s} q={v['q']:5d} n={v['n']:6d} rate={v['rate']:.3f}")
print(out["matched_stems"])
print("per stem (higher after y:", out["per_stem_higher_after_y"], "of", len(rows), ")")
for r in rows[:25]:
    print(f"  {r['stem']:10s} after y {r['after_y']:.2f} (n={r['n_y']:4d})   after other {r['after_other']:.2f} (n={r['n_other']:4d})")
