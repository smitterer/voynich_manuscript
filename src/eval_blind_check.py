"""Evaluate the blind Opus transcriptions (data/tagging/blind_raw_opus) against ZL, and put
them next to the human inter-transcriber differences on the SAME lines (IT, GC, RF vs ZL).

Character error rate (CER) = Levenshtein edits / ZL characters, word spaces removed.
For readings with alternatives [a:b], two variants are scored: first option, and best
option (any alternative counts as correct; an optimistic bound).
Output: results/phase2_blind_opus.md
"""
import itertools
import json
import re
import sys
from pathlib import Path

import pandas as pd
from rapidfuzz.distance import Levenshtein

sys.path.insert(0, str(Path(__file__).resolve().parent))
from alphabets import to_eva  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def strip(s):
    return re.sub(r"[.,\s]", "", s)


def variants(reading, cap=64):
    parts = re.split(r"(\[[^\]]*\])", reading)
    opts = [p[1:-1].split(":") if p.startswith("[") else [p] for p in parts]
    combos = itertools.islice(itertools.product(*opts), cap)
    return ["".join(c) for c in combos]


def main():
    key = json.loads((ROOT / "data/tagging/translit_key.json").read_text())
    jobs = {j["page"]: j for j in json.loads((ROOT / "data/tagging/blind_jobs.json").read_text())}
    lines = pd.read_parquet(ROOT / "data/lines.parquet").set_index(["translit", "locus"])
    rows = []
    for pg, job in jobs.items():
        got = {t["id"]: t for t in json.loads((ROOT / f"data/tagging/blind_raw_opus/{pg}.json").read_text())["targets"]}
        genuine = {it["line"]: it["text"] for it in key[pg] if not it["decoy"]}
        for t in job["targets"]:
            zl = genuine[t["line_number"]]
            g = got.get(t["id"], {})
            reading = g.get("eva") or ""
            zl_s = strip(zl)
            first = strip(re.sub(r"\[([^:\]]*)[^\]]*\]", r"\1", reading))
            best = min((Levenshtein.distance(strip(v), zl_s) for v in variants(reading)), default=len(zl_s))
            row = dict(id=t["id"], conf=g.get("confidence"), zl_chars=len(zl_s),
                       opus_first=Levenshtein.distance(first, zl_s) / len(zl_s),
                       opus_best=best / len(zl_s),
                       opus_words=len([w for w in re.split(r"[.,]", reading) if w]),
                       zl_words=len(zl.split(".")))
            for tid in ["IT", "GC", "RF"]:
                k = (tid, f"{pg}.{t['line_number']}")
                if k in lines.index:
                    r = lines.loc[k]
                    other = "".join(to_eva(w, r.alphabet)[0] for w in r.words)
                    row[tid] = Levenshtein.distance(other, zl_s) / len(zl_s)
            rows.append(row)
    df = pd.DataFrame(rows)
    def m(c):
        s = df[c].dropna()
        return f"{s.mean():.1%} (median {s.median():.1%}, n={len(s)})"
    md = ["# Blind-Transkription durch Opus gegen ZL, verglichen mit menschlichen Transkribenten", "",
          "45 Zeilen auf 15 Explorations-Folios. Zeichenfehlerrate (CER) gegen ZL, Wortgrenzen entfernt.", "",
          "| Lesung | CER gegen ZL |", "|---|---|",
          f"| Opus blind, erste Option | {m('opus_first')} |",
          f"| Opus blind, beste Option bei [a:b] (optimistisch) | {m('opus_best')} |",
          f"| IT (Takahashi) | {m('IT')} |", f"| GC (v101) | {m('GC')} |", f"| RF (Referenz) | {m('RF')} |", "",
          f"Wortzahl gleich wie ZL: {(df.opus_words == df.zl_words).mean():.0%} der Zeilen.", "",
          "Nach Opus-Konfidenz (erste Option):", "",
          df.groupby('conf').opus_first.agg(['count', 'mean']).to_markdown(), "",
          "Je Zeile:", "", df.round(3).to_markdown(index=False)]
    (ROOT / "results/phase2_blind_opus.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[:16]))
    print(df.groupby('conf').opus_first.agg(['count', 'mean']))


if __name__ == "__main__":
    main()
