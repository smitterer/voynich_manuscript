"""Latin comparison corpus: Hildegard of Bingen, Physica (Liber subtilitatum diversarum
naturarum creaturarum), PL 197, col. 1117-1352 (Migne 1855), TEI from Corpus Corporum (UZH).

Run: uv run python -I src/corpora/fetch_lat.py
"""

from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import regex

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import download, normalise_lines, raw_dir, write_corpus  # noqa: E402

CODE = "lat"
URL = "https://mlat.uzh.ch/php_modules/download.php?type=file-xml&idno=11565"
T = "{http://www.tei-c.org/ns/1.0}"
SKIP_TAGS = {T + "note", T + "head", T + "table", T + "list", T + "pb", T + "item"}
SKIP_DIV1 = ("PROLEGOMENA", "CAPITULA")

# editorial bracketed material in the Migne text
VARIANT = regex.compile(r"\[[^\[\]()]*\bed\.[^\[\]()]*[\])]")  # [livorem ed.] = reading of older edition
# editor's queries inside running text: (?), ( sic ), (smalx? ), ( et )
EDPAREN = regex.compile(r"\(\s*(?:sic|[^()]*\?|\w+)\s*\)")
# paragraphs that are editor's cross-references ('ut infra cap. 194', 'col. 1146')
CROSSREF = regex.compile(r"\b(?:cap|col)\.\s*\d")
REFERENCE = regex.compile(r"\[\s*(?:In edit\.,\s*)?[IVXL]+\s*,[\s\d,\-]+\]")  # [II, 13] = chapter in old ed.


def text_of(el) -> str:
    """Text of an element, skipping notes/heads/tables/lists but keeping their tails."""
    parts = [el.text or ""]
    for ch in el:
        if ch.tag not in SKIP_TAGS:
            parts.append(text_of(ch))
        parts.append(ch.tail or "")
    return "".join(parts)


def main() -> None:
    raw = download(URL, raw_dir(CODE) / "cc_11565_hildegard_physica.xml")
    root = ET.parse(raw).getroot()
    body = root.find(f"{T}text/{T}body")
    paras = []
    n_var = n_ref = n_par = n_drop = 0
    for div1 in body.iter(T + "div1"):
        head = div1.find(T + "head")
        h = " ".join((head.text or "").split()) if head is not None else ""
        if h.startswith(SKIP_DIV1):
            continue
        for p in div1.iter(T + "p"):
            s = " ".join(text_of(p).split())
            s, k = VARIANT.subn("", s)
            n_var += k
            s, k = REFERENCE.subn("", s)
            n_ref += k
            s, k = EDPAREN.subn("", s)
            n_par += k
            s = regex.sub(r"[\[\]]", "", s)          # editor's supplements: keep words, drop brackets
            s = regex.sub(r"\s+([,.;:?!])", r"\1", s)
            if not s.strip():
                continue
            if s.startswith(("EXPLICIT", "INCIPIT")) or CROSSREF.search(s):
                n_drop += 1
                continue
            paras.append(s)
    print(f"removed {n_var} variant readings, {n_ref} edition references, "
          f"{n_par} editorial parentheses, {n_drop} rubric/cross-reference paragraphs")
    text = normalise_lines(paras)
    meta = {
        "language": "Latin (medieval)",
        "title": "Physica (Liber subtilitatum diversarum naturarum creaturarum)",
        "author": "Hildegard of Bingen",
        "date_composed": "c. 1150-1158",
        "edition": "J.-P. Migne, Patrologia Latina vol. 197, col. 1117-1352, Paris 1855 "
                   "(based on the Strasbourg print of 1533 and BnF lat. 6952), TEI encoding by "
                   "Corpus Corporum (Ph. Roelli 2019, corr. J. Ctibor 2023), text idno 11565",
        "source_urls": [URL, "https://mlat.uzh.ch/browser?path=/38/2353/6517/11565"],
        "licence": "Public domain (Migne 1855); Corpus Corporum offers the XML as a free download",
        "prose_or_verse": "prose",
        "topic": "herbal / materia medica: plants, elements, trees, stones, fish, birds, animals, "
                 "reptiles, metals",
        "cleaning_steps": [
            "parsed TEI; dropped div1 'PROLEGOMENA ET ADNOTATIONES' (editor's 19th-c. Latin "
            "preface) and all 'CAPITULA' (tables of contents)",
            "kept only <p> text; dropped <head> (chapter rubrics 'CAP. I.--DE TRITICO'), "
            "<note> (editor's notes), <table>, <list>, <pb> page breaks",
            "removed bracketed variant readings of the older edition ('[... ed.]') and "
            "references to old chapter numbers ('[II, 13]')",
            "removed editor's queries in parentheses: '(?)', '( sic )', '(smalx? )', '( et )'",
            "dropped EXPLICIT/INCIPIT rubric lines and 2 editor's cross-reference paragraphs "
            "('ut infra cap. 194', 'col. 1146')",
            "remaining square brackets (editorial supplements) removed, enclosed words kept",
            "whitespace collapsed, one paragraph per line, NFC",
        ],
        "caveats": [
            "Migne's normalised classical orthography (ae, j), not the manuscripts' spelling",
            "contains Middle High German plant/animal names that Hildegard uses as Latin "
            "head-words (e.g. 'Hirtzunge', 'Farn', 'Prunibaum') - authentic, kept",
            "Migne text is shorter than the critical edition (Hildebrandt/Gloning 2010)",
            "chapter rubrics removed, so plant names often appear only as the first word of "
            "a paragraph",
        ],
    }
    write_corpus(CODE, text, meta, [raw])


if __name__ == "__main__":
    main()
