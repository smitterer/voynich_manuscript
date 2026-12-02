"""Phase 1: build data/corpus.parquet (ZL, one row per word) and
data/lines.parquet (all transliterations, one row per locus, for the concordance).

Metadata per word: page, leaf, quire, panel, bifolio, illustration type, section,
Currier language, hand (Davis, via ZL $H incl. text tags), Currier hand, locus type,
paragraph/line position, separator before the word, reading-uncertainty flags,
EVA and GLYPH_V1 tokenisations, holdout flag (from data/holdout.json if present).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ivtff import parse  # noqa: E402
from voytok import join, units  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TRANSLIT = ROOT / "data/raw/translit"
FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt", "GC": "GC2a-n.txt", "CD": "CD2a-n.txt",
         "FG": "FG2a-n.txt", "RF": "RF1b-e.txt", "VT": "VT0e-n.txt"}

SECTION_BY_ILLUS = {"H": "Herbal", "A": "Astro", "Z": "Astro", "C": "Kosmo", "B": "Balneo",
                    "P": "Pharma", "S": "Rezepte"}
# text-only pages ($I=T) take the section of their quire
SECTION_BY_QUIRE_FOR_T = {"A": "Herbal", "H": "Herbal", "M": "Balneo", "N": "Kosmo", "T": "Rezepte"}
LOCUS_GENERIC = {"P": "paragraph", "L": "label", "C": "circular", "R": "radial"}


def leaf_of(page: str) -> str:
    """Physical leaf ("folio"). The Rosettes foldout (f85/f86 incl. fRos) is one sheet."""
    if page == "fRos" or re.match(r"f8[56][rv]", page):
        return "f85_86"
    m = re.match(r"f(\d+)[rv]", page)
    return f"f{m.group(1)}"


def section_of(v: dict) -> str:
    i = v.get("I")
    if i == "T":
        return SECTION_BY_QUIRE_FOR_T[v["Q"]]
    return SECTION_BY_ILLUS[i]


def build_zl(holdout_leaves: set[str] | None) -> pd.DataFrame:
    _, _, loci = parse(TRANSLIT / FILES["ZL"])
    rows = []
    par_idx, line_in_par, last_page = 0, 0, None
    for lo in loci:
        if lo.page != last_page:
            par_idx, line_in_par, last_page = 0, 0, lo.page
        generic = LOCUS_GENERIC[lo.ltype[0]]
        if generic == "paragraph":
            if lo.par_start:
                par_idx += 1
                line_in_par = 0
            line_in_par += 1
        v = lo.vars
        n = len(lo.words)
        for k, w in enumerate(lo.words):
            rows.append(dict(
                page=lo.page, leaf=leaf_of(lo.page), quire=v.get("Q"), panel=v.get("P"),
                bifolio=v.get("B"), illus=v.get("I"), section=section_of(v),
                currier=v.get("L", "none"), hand=v.get("H", "?"), currier_hand=v.get("C", "?"),
                extraneous=v.get("X", ""), locus=f"{lo.page}.{lo.num}", line_num=lo.num,
                locator=lo.locator, locus_type=lo.ltype, locus_generic=generic,
                par_index=par_idx if generic == "paragraph" else 0,
                line_in_par=line_in_par if generic == "paragraph" else 0,
                par_start_line=lo.par_start, par_end_line=lo.par_end,
                word_index=k, n_words_line=n, word=w.text, word_alt=w.alt, raw=w.raw,
                sep_before=w.sep_before, has_alt=w.has_alt, has_lig=w.has_lig,
                has_high=w.has_high, has_unreadable=w.has_unreadable,
                has_diacritic=w.has_diacritic,
                eva=join(units(w.text, "eva")), glyph=join(units(w.text, "glyph")),
            ))
    df = pd.DataFrame(rows)
    df["clean"] = ~(df.has_unreadable | df.has_high)
    df["holdout"] = df.leaf.isin(holdout_leaves) if holdout_leaves is not None else pd.NA
    return df


def build_lines() -> pd.DataFrame:
    rows = []
    for tid, fn in FILES.items():
        header, _, loci = parse(TRANSLIT / fn)
        for lo in loci:
            rows.append(dict(translit=tid, alphabet=header["alphabet"], page=lo.page, num=lo.num,
                             locus=f"{lo.page}.{lo.num}", locus_type=lo.ltype, locator=lo.locator,
                             words=[w.text for w in lo.words], seps=[w.sep_before for w in lo.words],
                             raw=lo.raw))
    return pd.DataFrame(rows)


def main():
    hfile = ROOT / "data/holdout.json"
    holdout = set(json.loads(hfile.read_text())["holdout_leaves"]) if hfile.exists() else None
    df = build_zl(holdout)
    df.to_parquet(ROOT / "data/corpus.parquet", index=False)
    lines = build_lines()
    lines.to_parquet(ROOT / "data/lines.parquet", index=False)
    print(f"corpus: {len(df)} words, {df.page.nunique()} pages, {df.leaf.nunique()} leaves; "
          f"holdout={'set' if holdout is not None else 'NOT YET DEFINED'}")
    print(df.groupby("section").size().to_dict())
    print(f"lines: {lines.groupby('translit').size().to_dict()}")


if __name__ == "__main__":
    main()
