"""Latin FORMULAIC text, one versicle (invocation) per line (H-140, code lat_form):
Psalterium majus Beatissimae Mariae Virginis (the 'Greater Psalter of the Blessed Virgin',
traditionally attributed to Bonaventure), 150 'psalms' of Marian invocations modelled on the
psalter, from Latin Wikisource (revision pinned).

Each output line is one versicle as the edition sets it (two half-verses joined by ':', as in a
psalter). The psalms are the pages: data/corpora/lat_form_pages.tsv (page_id <TAB> line),
page_id = 'ps_<nnn>'. The heading sequence is checked to run 'Psalmus 1.' .. 'Psalmus 150.'
without gaps, and the TSV line sequence is verified to equal data/corpora/lat_form.txt.

Run: uv run python -I src/corpora/fetch_lat_form.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import regex

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import OUT_BASE, download, normalise_lines, raw_dir, write_corpus  # noqa: E402

CODE = "lat_form"
TITLE = "Psalterium_majus_Beatissimae_Mariae_Virginis"
OLDID = 225360          # la.wikisource revision of 2025-01-09T14:41:43Z
RAW_URL = f"https://la.wikisource.org/w/index.php?title={TITLE}&oldid={OLDID}&action=raw"
API_URL = ("https://la.wikisource.org/w/api.php?action=query&revids="
           f"{OLDID}&prop=revisions|info&rvprop=ids|timestamp|user|comment|size&format=json"
           "&formatversion=2")

HEAD = regex.compile(r"^Psalmus\s+(\d+)\.$")
GLORIA = regex.compile(r"^Gloria,\s*etc\.$")


def parse(wikitext: str) -> tuple[list[tuple[str, str]], int]:
    """Return (rows, n_gloria). rows = (page_id, versicle) in edition order."""
    rows: list[tuple[str, str]] = []
    heads: list[int] = []
    n_gloria = 0
    section = None
    in_poem = False
    for raw in wikitext.splitlines():
        s = raw.strip()
        if s == "<poem>":
            in_poem = True
            continue
        if s == "</poem>":
            in_poem = False
            continue
        if not in_poem or not s:
            continue
        m = HEAD.match(s)
        if m:
            heads.append(int(m.group(1)))
            section = f"ps_{int(m.group(1)):03d}"
            continue
        if GLORIA.match(s):          # abbreviated doxology cue 'Gloria, etc.' (16 psalms only)
            n_gloria += 1
            continue
        assert section is not None, raw
        assert not regex.search(r"[{}\[\]<>|=0-9]", s), f"markup/numbers left: {raw!r}"
        rows.append((section, s))
    assert heads == list(range(1, 151)), "psalm headings are not 1..150 in order"
    return rows, n_gloria


def main() -> None:
    rd = raw_dir(CODE)
    wt = download(RAW_URL, rd / f"{TITLE}.oldid{OLDID}.wikitext")
    api = download(API_URL, rd / f"revision{OLDID}.json")
    rows, n_gloria = parse(wt.read_text(encoding="utf-8"))
    text = normalise_lines(v for _, v in rows)
    norm = text.splitlines()
    assert len(norm) == len(rows), "empty lines would shift the page mapping"
    rows = [(sec, ln) for (sec, _), ln in zip(rows, norm)]
    sections = list(dict.fromkeys(sec for sec, _ in rows))
    assert len(sections) == 150
    per = [sum(1 for s, _ in rows if s == p) for p in sections]
    meta = {
        "language": "Latin (medieval)",
        "title": "Psalterium majus Beatissimae Mariae Virginis (Greater Marian Psalter), "
                 "complete: 150 psalms of Marian versicles",
        "author": "anonymous; traditionally attributed to Bonaventure (pseudo-Bonaventure), "
                  "authorship disputed",
        "date_composed": "13th c. (Wikisource header: 'Saeculo XIII')",
        "edition": f"Latin Wikisource page 'Psalterium majus Beatissimae Mariae Virginis', "
                   f"revision {OLDID} (2025-01-09T14:41:43Z; parent 167052 'Completely "
                   "corrected version', 2021-10-14). The printed edition behind the "
                   "transcription is not named on the page.",
        "source_urls": [RAW_URL, f"https://la.wikisource.org/w/index.php?oldid={OLDID}",
                        API_URL],
        "licence": "Text public domain (13th-c. work, 19th-c. or older printed editions); "
                   "Wikisource transcription under CC BY-SA 4.0 (Wikimedia terms) -- "
                   "attribute la.wikisource contributors",
        "prose_or_verse": "liturgical/devotional versicles (psalter form: each versicle two "
                          "half-verses separated by ':'), formulaic Marian invocations and "
                          "praises; not metrical verse",
        "line_unit": "one versicle per output line, as set by the edition (one per wikitext line)",
        "pages_file": f"data/corpora/{CODE}_pages.tsv",
        "page_id_meaning": "psalm of the Marian psalter, 'ps_<nnn>' (1-150) from the "
                           "headings 'Psalmus n.'",
        "page_count": len(sections),
        "line_count": len(rows),
        "lines_per_page_min_median_max": [min(per), sorted(per)[len(per) // 2], max(per)],
        "cleaning_steps": [
            "downloaded the raw wikitext of a pinned revision (action=raw&oldid)",
            "dropped the {{titulus2}} header and {{finis}} templates",
            "kept the lines inside <poem>...</poem>, one versicle per line",
            "headings 'Psalmus n.' -> page_id 'ps_<nnn>' (not kept as text lines); checked "
            "that they run 1..150 without gaps",
            f"dropped {n_gloria} lines 'Gloria, etc.' (abbreviated doxology cue, present only "
            "in some psalms; not a written-out unit)",
            "asserted that no wiki markup, brackets or digits remain in the text lines",
            "NFC, whitespace collapsed; orthography and punctuation as in the source (æ/œ "
            "ligatures, j, capitalised 'Domina'/'Virgo', ':' between half-verses)",
            f"page mapping written to data/corpora/{CODE}_pages.tsv and verified to have the "
            f"same line sequence as data/corpora/{CODE}.txt",
        ],
        "caveats": [
            "Deviation from the H-140 wish list: 13th c., not 14th-15th c.; place of "
            "composition unknown (attribution to Bonaventure, an Italian Franciscan, is "
            "traditional and disputed), so no secure southern-German/Alpine/northern-Italian "
            "origin. No clean, revision-pinned 14th-15th c. litany/benediction/hymn collection "
            "of >= 8,000 words from that region was found (Analecta Hymnica is only available "
            "as uncorrected OCR; Latin Library blocks automated access)",
            "Genre: versicles/invocations in psalter form, not metrical hymn verse. Lines are "
            "long (two half-verses each); a line is a versicle, never an artificial wrap of "
            "prose",
            "Strongly formulaic by construction: every psalm opens with the incipit of the "
            "biblical psalm re-addressed to Mary ('Beatus vir qui diligit nomen tuum, Maria "
            "Virgo'), and recurrent formulas ('Domina', 'Benedicta', 'Laudate eam', 'Mater "
            "Dei', 'misericordia tua') repeat from line to line. Psalms 148 and 150 are "
            "litany-like: almost every line begins 'Laudate eam' (and has a second 'laudate "
            "eam' after the colon) -- this inflates line-to-line word identity locally",
            "The first versicle of each psalm partly reproduces the Vulgate psalm incipit, so "
            "the text is a parody/contrafactum of a known text, not free composition",
            f"{n_gloria} abbreviated doxology cues 'Gloria, etc.' were removed (they occur "
            "after only some psalms in the source); keeping them would add identical "
            "two-word lines",
            "Pinned revision 225360 is an anonymous edit of 2025 ('correction of a verbal "
            "adulteration', same byte size as 167052); the printed source edition is not "
            "stated and was not cross-checked",
            "Classicising editorial orthography (æ, œ, j), punctuation and capitals are "
            "editorial, not diplomatic",
            "Sections are short (psalms of about 5-6 versicles); the page structure is the "
            "edition's, nothing merged or split",
        ],
    }
    write_corpus(CODE, text, meta, [wt, api])
    tsv = OUT_BASE / f"{CODE}_pages.tsv"
    tsv.write_text("".join(f"{a}\t{b}\n" for a, b in rows), encoding="utf-8")
    ref = (OUT_BASE / f"{CODE}.txt").read_text(encoding="utf-8").splitlines()
    back = [ln.split("\t", 1)[1] for ln in tsv.read_text(encoding="utf-8").splitlines()]
    assert back == ref, f"line sequence differs from {CODE}.txt"
    print(len(rows), "lines,", len(sections), f"sections; identical to {CODE}.txt")


if __name__ == "__main__":
    main()
