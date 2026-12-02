"""Phase 2b: evaluate the transliteration spot check against the answer key.

Sensitivity = decoy lines flagged as obvious_deviation; false-alarm rate = genuine lines
flagged; plus cannot_judge rates. Flags on genuine lines are listed for manual review —
they are candidates, not findings, until the false-alarm rate is known to be low.
Output: results/phase2_translit_spotcheck.md
"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    """usage: eval_translit_check.py [raw_dir_name] [pages...]  (default translit_raw, all pages)"""
    raw = sys.argv[1] if len(sys.argv) > 1 else "translit_raw"
    only = set(sys.argv[2:])
    key = json.loads((ROOT / "data/tagging/translit_key.json").read_text())
    if only:
        key = {k: v for k, v in key.items() if k in only}
    rows = []
    for pg, items in key.items():
        f = ROOT / f"data/tagging/{raw}/{pg}.json"
        got = {x["id"]: x for x in json.loads(f.read_text())["lines"]} if f.exists() else {}
        for it in items:
            g = got.get(it["id"], {})
            rows.append(dict(page=pg, id=it["id"], line=it["line"], decoy=it["decoy"],
                             verdict=g.get("verdict", "missing"), pos=g.get("word_position"),
                             detail=g.get("detail", ""), eva=it["text"],
                             true_pos=it.get("pos"), replaced=it.get("replaced"), by=it.get("by")))
    df = pd.DataFrame(rows)
    dec, gen = df[df.decoy], df[~df.decoy]
    sens = (dec.verdict == "obvious_deviation").mean()
    fa = (gen.verdict == "obvious_deviation").mean()
    pos_ok = ((dec.verdict == "obvious_deviation") & (dec.pos == dec.true_pos)).sum()
    md = ["# Phase 2b – Transliterations-Stichprobe (Bild vs. ZL) mit Positivkontrolle", "",
          f"{df.page.nunique()} Folios, {len(gen)} echte Zeilen, {len(dec)} Köderzeilen "
          "(ein Wort durch ein Korpuswort ähnlicher Länge ersetzt).", "",
          "| | n | obvious_deviation | matches | cannot_judge | fehlt |", "|---|---:|---:|---:|---:|---:|"]
    for name, sub in [("Köder", dec), ("echt", gen)]:
        vc = sub.verdict.value_counts()
        md.append(f"| {name} | {len(sub)} | {vc.get('obvious_deviation', 0)} | {vc.get('matches', 0)} | "
                  f"{vc.get('cannot_judge', 0)} | {vc.get('missing', 0)} |")
    md += ["", f"**Sensitivität (Köder erkannt): {sens:.0%}**, davon mit richtiger Wortposition: {pos_ok}. "
           f"**Fehlalarmquote (echte Zeilen gemeldet): {fa:.0%}.**", "",
           "## Gemeldete Abweichungen auf echten Zeilen (Kandidaten zur Sichtprüfung)", ""]
    flagged = gen[gen.verdict == "obvious_deviation"]
    md += [flagged[["id", "line", "pos", "detail", "eva"]].to_markdown(index=False) if len(flagged) else "keine", ""]
    md += ["## Köder im Detail", "", dec[["id", "verdict", "pos", "true_pos", "replaced", "by", "detail"]].to_markdown(index=False), ""]
    suffix = "" if raw == "translit_raw" else "_" + raw.removeprefix("translit_raw_")
    md[0] += f" — {raw}"
    (ROOT / f"results/phase2_translit_spotcheck{suffix}.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
