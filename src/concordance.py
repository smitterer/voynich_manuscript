"""Phase 1: concordance of the transliterations against ZL (reference).

For every locus present in ZL and in transliteration X (same page and locus number), both
texts are reduced to basic EVA (src/alphabets.py) and aligned character by character
(Levenshtein edit operations, word separators removed). Reported:
- coverage (loci of ZL also present in X) and a locus-numbering sanity check
- character error rate CER = edits / ZL characters, with and without '?' positions
- disagreement rate per EVA character of ZL (substitution or deletion), top confusions
- word-boundary agreement: share of ZL boundaries that X also has at the aligned position,
  separately for certain ('.') and uncertain (',') ZL spaces
Holdout leaves are excluded (data/holdout.json): the holdout is not read before validation.
Outputs: results/concordance_summary.csv, results/concordance_per_char.csv,
results/concordance.md
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd
from rapidfuzz.distance import Levenshtein

sys.path.insert(0, str(Path(__file__).resolve().parent))
from alphabets import to_eva  # noqa: E402
from build_corpus import leaf_of  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OTHERS = ["RF", "IT", "VT", "GC", "FG", "CD"]


def chars_and_bounds(words, seps, alphabet):
    """Concatenate EVA characters; return (string, {char_index: sep_type}) where the
    boundary sits before that character index."""
    s, bounds, bad = [], {}, 0
    for w, sep in zip(words, seps):
        e, b = to_eva(w, alphabet)
        bad += b
        if s and sep in (".", ",", "-"):
            bounds[len(s)] = sep
        s.extend(e)
    return "".join(s), bounds, bad


def main():
    holdout = set(json.loads((ROOT / "data/holdout.json").read_text())["holdout_leaves"])
    lines = pd.read_parquet(ROOT / "data/lines.parquet")
    lines = lines[~lines.page.map(leaf_of).isin(holdout)]
    ref = lines[lines.translit == "ZL"].set_index("locus")

    summary, per_char = [], []
    for tid in OTHERS:
        oth = lines[lines.translit == tid].set_index("locus")
        common = ref.index.intersection(oth.index)
        n_ref_chars = edits = edits_noq = unmapped = 0
        occ, err, conf, ins = Counter(), Counter(), defaultdict(Counter), Counter()
        b_tot, b_agree = Counter(), Counter()
        low_sim = 0
        for loc in common:
            r, o = ref.loc[loc], oth.loc[loc]
            a, ab, _ = chars_and_bounds(r.words, r.seps, "Eva-")
            b, bb, bad = chars_and_bounds(o.words, o.seps, o.alphabet)
            unmapped += bad
            if not a:
                continue
            ops = Levenshtein.editops(a, b)
            if Levenshtein.normalized_similarity(a, b) < 0.5:
                low_sim += 1
            n_ref_chars += len(a)
            edits += len(ops)
            edits_noq += sum(1 for op in ops
                             if not ((op.tag != "insert" and a[op.src_pos] == "?")
                                     or (op.tag != "delete" and b[op.dest_pos] == "?")))
            occ.update(a)
            # map ref index -> other index for aligned (equal/replace) positions
            mapping, touched = {}, set()
            i = j = 0
            opmap = {}
            for op in ops:
                opmap.setdefault((op.src_pos, op.dest_pos), []).append(op)
            ops_iter = iter(ops)
            nxt = next(ops_iter, None)
            while i < len(a) or j < len(b):
                if nxt and nxt.src_pos == i and nxt.dest_pos == j:
                    if nxt.tag == "replace":
                        err[a[i]] += 1
                        conf[a[i]][b[j]] += 1
                        mapping[i] = j
                        i += 1
                        j += 1
                    elif nxt.tag == "delete":
                        err[a[i]] += 1
                        conf[a[i]]["∅"] += 1
                        i += 1
                    else:
                        ins[b[j]] += 1
                        j += 1
                    nxt = next(ops_iter, None)
                else:
                    mapping[i] = j
                    i += 1
                    j += 1
            for pos, sep in ab.items():
                b_tot[sep] += 1
                if pos in mapping and mapping[pos] in bb:
                    b_agree[sep] += 1
        summary.append(dict(
            translit=tid, alphabet=oth.alphabet.iloc[0], zl_loci=len(ref), common_loci=len(common),
            coverage=round(len(common) / len(ref), 4), low_similarity_loci=low_sim,
            zl_chars=n_ref_chars, cer=round(edits / n_ref_chars, 4),
            cer_excl_unreadable=round(edits_noq / n_ref_chars, 4), unmapped_chars=unmapped,
            boundary_agree_certain=round(b_agree["."] / max(b_tot["."], 1), 4),
            boundary_agree_uncertain=round(b_agree[","] / max(b_tot[","], 1), 4),
            boundary_agree_drawing=round(b_agree["-"] / max(b_tot["-"], 1), 4),
        ))
        for c, n in occ.items():
            per_char.append(dict(translit=tid, char=c, n=n, disagree=err[c],
                                 rate=round(err[c] / n, 4),
                                 top_confusions=", ".join(f"{k}:{v}" for k, v in conf[c].most_common(3))))
    S = pd.DataFrame(summary)
    P = pd.DataFrame(per_char)
    (ROOT / "results").mkdir(exist_ok=True)
    S.to_csv(ROOT / "results/concordance_summary.csv", index=False)
    P.to_csv(ROOT / "results/concordance_per_char.csv", index=False)

    # pooled per-character table over all comparison transliterations (EVA-native and converted)
    pooled = (P.groupby("char").agg(n=("n", "sum"), disagree=("disagree", "sum")).reset_index())
    pooled["rate"] = (pooled.disagree / pooled.n).round(4)
    eva_native = P[P.translit.isin(["RF", "IT", "VT"])].groupby("char").agg(
        n=("n", "sum"), d=("disagree", "sum"))
    pooled["rate_eva_native"] = pooled.char.map((eva_native.d / eva_native.n).round(4))
    pooled = pooled[pooled.n >= 50].sort_values("n", ascending=False)
    wide = P[P.n >= 50].pivot(index="char", columns="translit", values="rate")
    pooled = pooled.join(wide, on="char")
    pooled.to_csv(ROOT / "results/concordance_pooled_per_char.csv", index=False)
    print(S.to_string(index=False))
    print(pooled.to_string(index=False))


if __name__ == "__main__":
    main()
