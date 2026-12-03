"""Iteration 14, H-190 (registered c6624b2): core Voynich metrics on the transliterations IT
(Takahashi) and GC (Claston, v101 -> EVA) vs. ZL, same preparation from data/lines.parquet,
paragraph text, holdout leaves excluded. Units: EVA characters.
Output: results/h190.json
"""
import json
import random
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import alphabets  # noqa: E402
import metrics as M  # noqa: E402
import test_linebreak as LB  # noqa: E402
from build_corpus import leaf_of  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def load(tid):
    holdout = set(json.loads((ROOT / "data/holdout.json").read_text())["holdout_leaves"])
    d = pd.read_parquet(ROOT / "data/lines.parquet")
    d = d[(d.translit == tid) & d.locus_type.str.startswith("P") & ~d.page.map(leaf_of).isin(holdout)]
    pages, bad, tot = {}, 0, 0
    for r in d.itertuples():
        ln = []
        for w in r.words:
            eva, nb = alphabets.to_eva(w, r.alphabet)
            bad += nb
            tot += len(eva)
            if eva:
                ln.append(tuple(eva))
        if ln:
            pages.setdefault(r.page, []).append(ln)
    return pages, bad / max(tot, 1)


def measure(tid):
    pages, bad = load(tid)
    lines = [ln for p in pages.values() for ln in p]
    t = M.Text(tid, lines)
    b, e = M.basic(t), M.entropies(t)
    r = LB.ratio(list(pages.values()), 1)
    return dict(words=sum(len(ln) for ln in lines), pages=len(pages), unmapped_share=bad,
                h2=e["h2"], h1=e["h1"],
                order_gain=M.h2_null_shuffled_units(t, random.Random(1), 5)[0] - e["h2"],
                rigidity=M.position_rigidity(t), sd_len=float(b["sd_len"]), mean_len=float(b["mean_len"]),
                B_in=r["B_in"], B_lb=r["B_lb"], R=r["R"])


if __name__ == "__main__":
    out = {t: measure(t) for t in ("ZL", "IT", "GC")}
    ok = lambda m: (m["h2"] <= 2.40 and m["order_gain"] >= 1.30 and m["rigidity"] >= 0.15  # noqa: E731
                    and m["B_in"] >= 0.10 and m["R"] <= 0.30)
    out["holds"] = {t: bool(ok(out[t])) for t in ("IT", "GC")}
    out["H190_holds"] = all(out["holds"].values())
    (ROOT / "results/h190.json").write_text(json.dumps(out, indent=1))
    for t in ("ZL", "IT", "GC"):
        print(t, {k: round(v, 3) if isinstance(v, float) else v for k, v in out[t].items()})
    print(out["holds"], out["H190_holds"])
