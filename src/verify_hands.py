"""Phase 1: check the hand ($H) in ZL against Lisa Fagin Davis's published assignment.

Source of the claims (quoted wording in comments): L. F. Davis, keynote, CEUR-WS Vol-3313
(https://ceur-ws.org/Vol-3313/keynote2.pdf), section on scribes, sections and quires.
(The 2020 Manuscript Studies article was not retrievable by automated download.)
Each claim is tested against the hand per page/line in data/corpus.parquet.
Reads holdout leaves too: this is a metadata check, no text statistic is computed.
Output: results/hands_verification.md
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def leaves(*nums):
    return [f"f{n}" for n in nums]


# (claim, quote, selector(df) -> rows, expected set of hands)
CLAIMS = [
    ("Quire 4 bifolium 28/29 = S1", "innermost bifolium (ff. 28/29) was entirely written by Scribe 1",
     lambda d: d[d.leaf.isin(leaves(28, 29))], {"1"}),
    ("Quire 4 bifolium 27/30 = S1", "The next nested bifolium (ff. 27/30) was written by Scribe 1 as well",
     lambda d: d[d.leaf.isin(leaves(27, 30))], {"1"}),
    ("Quire 4 bifolium 26/31 = S2", "The next bifolium (ff. 26/31), however, was entirely written by Scribe 2",
     lambda d: d[d.leaf.isin(leaves(26, 31))], {"2"}),
    ("Quire 4 bifolium 25/32 = S1", "The outermost bifolium (ff. 25/32) is also by Scribe 1",
     lambda d: d[d.leaf.isin(leaves(25, 32))], {"1"}),
    ("Quire 6 contains S1, S2, S5", "Scribes 1, 2, and 5 all make an appearance on separate bifolia of Quire 6",
     lambda d: d[d.quire == "F"], {"1", "2", "5"}),
    ("f57r, f66r, f66v = S5", "Scribe 5 writes the two botanical pages ... (57r and 66v) as well as the text on f. 66r",
     lambda d: d[d.page.isin(["f57r", "f66r", "f66v"])], {"5"}),
    ("f57v = S1", "Scribe 1 writes folio 57v",
     lambda d: d[d.page == "f57v"], {"1"}),
    ("ff. 58 and 65 = S3", "Scribe 3 ... writing the entirety of the next bifolium (ff. 58 and 65)",
     lambda d: d[d.leaf.isin(leaves(58, 65))], {"3"}),
    ("Quires 9-12 = S4", "Scribe 4 writes the next four quires (9-12), the astronomical and zodiacal foldouts",
     lambda d: d[d.quire.isin(["I", "J", "K", "L"])], {"4"}),
    ("Quire 13 = S2", "Quire 13 (the balneological section) is entirely written by Scribe 2",
     lambda d: d[d.quire == "M"], {"2"}),
    ("Quire 14 obverse panels = S2", "six panels on the obverse written by Scribe 2",
     lambda d: d[(d.quire == "N") & (d.page != "fRos")], {"2"}),
    ("Quire 14 Rose = S4", "the 9-segment Rose on the other side written by Scribe 4",
     lambda d: d[d.page == "fRos"], {"4"}),
    ("Quire 15 = S1", "Quire 15 is comprised of two nested fold-outs written by Scribe 1",
     lambda d: d[d.quire == "O"], {"1"}),
    ("Quire 17 outer bifolium (93/96) = S1", "the outermost was written entirely by Scribe 1",
     lambda d: d[d.leaf.isin(leaves(93, 96))], {"1"}),
    ("Quire 17 inner bifolium (94/95) = S3", "and the inner entirely by Scribe 3",
     lambda d: d[d.leaf.isin(leaves(94, 95))], {"3"}),
    ("Quire 19 = S1", "Quire 19 (more recipes) is made up of two nested foldouts written by Scribe 1",
     lambda d: d[d.quire == "S"], {"1"}),
    ("Quire 20 = S3 except f115r", "The entire Quire is written by Scribe 3 with the exception of folio 115r",
     lambda d: d[(d.quire == "T") & (d.page != "f115r")], {"3"}),
    ("f115r lines 1-12 = S2", "where the first twelve lines were written by Scribe 2",
     lambda d: d[(d.page == "f115r") & (d.line_num <= 12)], {"2"}),
    ("f115r from line 13 = S3", "(implied: rest of f115r by Scribe 3)",
     lambda d: d[(d.page == "f115r") & (d.line_num > 12)], {"3"}),
]


def main():
    df = pd.read_parquet(ROOT / "data/corpus.parquet")
    rows, ok_all = [], True
    for name, quote, sel, expected in CLAIMS:
        sub = sel(df)
        found = set(sub.hand.unique())
        ok = (found == expected) and len(sub) > 0
        ok_all &= ok
        rows.append(f"| {name} | {', '.join(sorted(found)) or '–'} | {len(sub)} | {'ok' if ok else '**ABWEICHUNG**'} | {quote} |")
    md = ["# Hände: ZL `$H` gegen Davis", "",
          "Quelle: L. F. Davis, Keynote, CEUR-WS Vol-3313, https://ceur-ws.org/Vol-3313/keynote2.pdf "
          "(Abschnitt zu Schreibern, Sektionen und Lagen). Erzeugt von `src/verify_hands.py`.", "",
          "| Aussage | Hände in ZL | Wörter | Ergebnis | Wortlaut Davis |", "|---|---|---|---|---|", *rows, "",
          f"**Gesamt: {'alle ' + str(len(CLAIMS)) + ' Aussagen bestätigt' if ok_all else 'Abweichungen vorhanden'}.**",
          "", "Nicht abgedeckt: Davis nennt für die Lagen 1–3, 5 und 7 keine Einzelbifolien; dort ist "
          "ZL `$H` ungeprüft übernommen (Lagenebene: S1/S2 gemischt, wie bei Davis beschrieben)."]
    (ROOT / "results/hands_verification.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
