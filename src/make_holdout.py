"""Phase 1: define the fixed holdout set of leaves (folios), BEFORE any statistics.

Unit: physical leaf (recto+verso together; the Rosettes sheet f85/f86 is one unit), so
the two sides of a leaf never end up on different sides of the split.
Stratification: each leaf gets its dominant (section, Currier language, Davis hand) by
word count. Leaves are sorted by stratum and, within a stratum, by a seeded random key;
then every 5th leaf is taken from a seeded random offset (systematic stratified sampling).
This keeps every stratum represented proportionally, including the many tiny ones
(e.g. hand 5 has 4 leaves), which per-stratum rounding would drop or over-sample.
Strata with fewer than MIN_STRATUM leaves are never held out: a single-leaf stratum
would otherwise vanish entirely from exploration (or never be validated). Those strata
are listed as "not validatable" in the output.
Target: 20 % of leaves of the sampled strata.

Design history (decided on split properties only, before any metric existed):
v1 sampled all strata; it held out the only Kosmo-B leaf (Rosettes sheet, 2,395 words)
and the only Rezepte-A leaf, and its word share was 25.5 %. Rejected for that reason.

Output: data/holdout.json — commit it before computing any metric.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_corpus import build_zl  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261202
STEP = 5  # 1 in 5 = 20 %
MIN_STRATUM = 3


def main():
    out = ROOT / "data/holdout.json"
    if out.exists() and "--force" not in sys.argv:
        sys.exit("data/holdout.json exists; the holdout is fixed. Use --force only with a documented reason.")
    df = build_zl(None)
    df = df[df.leaf != "f116v"]  # never a leaf name, defensive
    rng = np.random.default_rng(SEED)
    dom = (df.groupby(["leaf", "section", "currier", "hand"]).size().reset_index(name="n")
             .sort_values("n", ascending=False).drop_duplicates("leaf"))
    words = df.groupby("leaf").size()
    dom["words"] = dom.leaf.map(words)
    dom["stratum"] = dom.section + "|" + dom.currier + "|" + dom.hand
    dom["key"] = rng.random(len(dom))
    size = dom.groupby("stratum").leaf.transform("size")
    dom["sampled"] = size >= MIN_STRATUM
    dom = dom.sort_values(["sampled", "stratum", "key"], ascending=[False, True, True]).reset_index(drop=True)
    offset = int(rng.integers(STEP))
    dom["holdout"] = dom.sampled & ((dom.index % STEP) == offset)
    hold = sorted(dom.loc[dom.holdout, "leaf"], key=lambda s: (len(s), s))

    strata = (dom.groupby("stratum").agg(leaves=("leaf", "size"), holdout=("holdout", "sum"),
                                         words=("words", "sum")).reset_index())
    ho_words = int(dom.loc[dom.holdout, "words"].sum())
    src = (ROOT / "data/raw/translit/ZL3b-n.txt").read_bytes()
    result = {
        "created": "2026-12-02",
        "seed": SEED, "step": STEP, "offset": offset,
        "method": "systematic stratified sampling over leaves sorted by (section|currier|hand, seeded key)",
        "source": "data/raw/translit/ZL3b-n.txt", "source_sha256": hashlib.sha256(src).hexdigest(),
        "n_leaves": int(len(dom)), "n_holdout_leaves": len(hold),
        "holdout_word_share": round(ho_words / int(dom.words.sum()), 4),
        "min_stratum": MIN_STRATUM,
        "not_validatable_strata": sorted(dom.loc[~dom.sampled, "stratum"].unique()),
        "holdout_leaves": hold,
        "strata": strata.to_dict(orient="records"),
    }
    out.write_text(json.dumps(result, indent=1, default=int))
    print(f"{len(hold)}/{len(dom)} leaves in holdout, word share {result['holdout_word_share']:.1%}")
    print(strata.to_string(index=False))
    print("holdout:", " ".join(hold))


if __name__ == "__main__":
    main()
