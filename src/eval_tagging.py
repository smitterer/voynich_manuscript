"""Phase 2: how reliable is the folio-tagger?

1. Section (blind) vs. ZL illustration type $I, per panel observation.
2. Zodiac sign vs. the sign named in the ZL page comments (e.g. '# Pisces').
3. Descriptive summary of plant/label/text fields.
Uses ZL page metadata and comments only (no text statistics), so all folios are included.
Output: results/phase2_tagging_eval.md
"""
import json
import re
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
I2SEC = {"H": "herbal", "A": "astronomical", "Z": "zodiac", "C": "cosmological", "B": "balneological",
         "P": "pharmaceutical", "S": "text_with_marginal_stars", "T": "text_only"}
SIGNS = ["aries", "taurus", "gemini", "cancer", "leo", "virgo", "libra", "scorpio", "sagittarius",
         "capricorn", "aquarius", "pisces"]


def zl_pages():
    """page -> ($I, zodiac sign named in the page's header comments or None).
    Only zodiac pages ($I=Z) are searched: herbal comments such as 'Plant ID: Leonotus'
    would otherwise match sign names."""
    out, page, in_header = {}, None, False
    for line in (ROOT / "data/raw/translit/ZL3b-n.txt").read_text(encoding="latin-1").splitlines():
        m = re.match(r"^<(f[^.>]+)>\s*<!(.*)>", line)
        if m:
            page, in_header = m.group(1), True
            i = re.search(r"\$I=(\S)", m.group(2))
            out[page] = [i.group(1) if i else None, None]
            continue
        if line.startswith("<"):
            in_header = False
        elif in_header and line.startswith("#") and out[page][1] is None and out[page][0] == "Z":
            for s in SIGNS:
                if re.search(rf"\b{s[:5]}", line, re.I):
                    out[page][1] = s
                    break
    return out


def main():
    zl = zl_pages()
    rows = []
    for f in sorted((ROOT / "data/folio_meta").glob("*.json")):
        d = json.loads(f.read_text())
        for o in d["observations"]:
            ast = o["illustration"]["astro"] or {}
            rows.append(dict(folio=d["folio"], pdf_page=o["pdf_page"], tagger=o["section"],
                             zl=I2SEC.get(zl[d["folio"]][0]), sign_ref=zl[d["folio"]][1],
                             sign_tag=ast.get("zodiac_sign"), conf=o["confidence"],
                             n_labels=len(o["labels"]), text_level=o["text_amount"]["level"]))
    df = pd.DataFrame(rows)
    acc = (df.tagger == df.zl).mean()
    cm = pd.crosstab(df.zl, df.tagger)
    z = df[df.sign_ref.notna()]
    z_ok = (z.sign_ref == z.sign_tag).sum()
    md = [
        "# Phase 2 – Zuverlässigkeit des Folio-Taggers (Haiku)", "",
        f"Beobachtungen (Panel × Bild): {len(df)}, Folios: {df.folio.nunique()}.", "",
        "## Sektion (blind) gegen ZL `$I`", "",
        f"Übereinstimmung: **{acc:.1%}** ({(df.tagger == df.zl).sum()}/{len(df)}).", "",
        "Zeilen = ZL, Spalten = Tagger:", "", cm.to_markdown(), "",
        "## Tierkreiszeichen gegen ZL-Kommentar", "",
        f"Seiten mit Zeichen im ZL-Kommentar: {len(z)}; Tagger nennt dasselbe Zeichen: **{z_ok}**; "
        f"'unclear': {(z.sign_tag == 'unclear').sum()}; anderes Zeichen: "
        f"{((z.sign_tag != z.sign_ref) & (z.sign_tag != 'unclear')).sum()}.", "",
        z[["folio", "sign_ref", "sign_tag", "conf"]].to_markdown(index=False), "",
        "## Weitere Felder", "",
        f"Konfidenz: {dict(Counter(df.conf))}. Labels erkannt (Summe): {df.n_labels.sum()}; "
        f"Panels mit ≥1 Label: {(df.n_labels > 0).sum()}.", "",
    ]
    (ROOT / "results/phase2_tagging_eval.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
