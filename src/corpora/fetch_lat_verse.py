"""Latin VERSE herbal, one verse per line: Macer Floridus (Odo Magdunensis), De viribus
herbarum, 77 chapters (one per herb), 2269 hexameters, from Latin Wikisource (revision pinned).

Section boundaries (one chapter per herb) are written to data/corpora/lat_verse_pages.tsv
(page_id <TAB> line, same format as lat_abbr_pages.tsv); page_id = '<roman>_<herb>'.
The line sequence of the TSV is verified to equal data/corpora/lat_verse.txt, and the
Wikisource verse numbers ({{Versus|n}}, every 5th verse) are checked against the running
line count, so one output line = one verse of the edition (isolated marker typos in the source are
tolerated if a marker within the next three agrees again, and recorded in meta.json; any
lasting drift aborts).

Run: uv run python -I src/corpora/fetch_lat_verse.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import regex

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import OUT_BASE, download, normalise_lines, raw_dir, write_corpus  # noqa: E402

CODE = "lat_verse"
TITLE = "De viribus herbarum"
OLDID = 272959          # la.wikisource revision of 2026-07-02T21:37:13Z
RAW_URL = f"https://la.wikisource.org/w/index.php?title=De_viribus_herbarum&oldid={OLDID}&action=raw"
API_URL = ("https://la.wikisource.org/w/api.php?action=query&revids="
           f"{OLDID}&prop=revisions|info&rvprop=ids|timestamp|user|comment&format=json"
           "&formatversion=2")

HEAD = regex.compile(r"^==\s*([IVXLC]+)\.\s*(.+?)\.?\s*==\s*$")
VERSUS = regex.compile(r"\{\{\s*Versus\s*\|\s*(\d+)\s*\}\}")


def parse(wikitext: str) -> tuple[list[tuple[str, str]], list[str]]:
    """Return (rows, typos). typos = verse markers that disagree with the running count.
    A typo is tolerated only if one of the next 3 markers agrees again (no drift)."""
    rows: list[tuple[str, str]] = []
    marks: list[tuple[int, int, str]] = []   # (marker n, running count, line)
    section = None
    in_poem = False
    for raw in wikitext.splitlines():
        s = raw.strip()
        m = HEAD.match(s)
        if m:
            section = f"{m.group(1)}_{m.group(2).strip().replace(' ', '_')}"
            continue
        if s == "<poem>":
            in_poem = True
            continue
        if s == "</poem>":
            in_poem = False
            continue
        if not in_poem or not s:
            continue
        assert section is not None, raw
        num = VERSUS.search(s)
        verse = VERSUS.sub("", s)
        assert "{{" not in verse and "<" not in verse and "[[" not in verse, raw
        rows.append((section, verse))
        if num:
            marks.append((int(num.group(1)), len(rows), s))
    typos = []
    for i, (n, cnt, line) in enumerate(marks):
        if n != cnt:
            later = marks[i + 1:i + 4]
            assert any(m[0] == m[1] for m in later), f"verse count drift at {line!r}"
            typos.append(f"verse {cnt} carries marker {{{{Versus|{n}}}}}: {line}")
    assert len(marks) >= 400 and marks[-1][0] == marks[-1][1] and 0 <= len(rows) - marks[-1][1] < 5
    return rows, typos


def main() -> None:
    rd = raw_dir(CODE)
    wt = download(RAW_URL, rd / f"De_viribus_herbarum.oldid{OLDID}.wikitext")
    api = download(API_URL, rd / f"revision{OLDID}.json")
    rows, typos = parse(wt.read_text(encoding="utf-8"))
    text = normalise_lines(v for _, v in rows)
    norm = text.splitlines()
    assert len(norm) == len(rows), "empty verse lines would shift the page mapping"
    rows = [(sec, ln) for (sec, _), ln in zip(rows, norm)]
    sections = list(dict.fromkeys(sec for sec, _ in rows))
    meta = {
        "language": "Latin (medieval)",
        "title": "De viribus herbarum (Macer Floridus), complete: 77 chapters, 2269 verses",
        "author": "Odo Magdunensis (Odo of Meung), attributed; transmitted as 'Macer Floridus'",
        "date_composed": "late 11th c.",
        "edition": "Latin Wikisource page 'De viribus herbarum', revision "
                   f"{OLDID} (2026-07-02T21:37:13Z); header: Editio = Panckoucke, "
                   "Fons = Corpus corporum, Annus = saeculo XI",
        "source_urls": [RAW_URL, f"https://la.wikisource.org/w/index.php?oldid={OLDID}",
                        API_URL],
        "licence": "Text public domain (11th-c. poem; 19th-c. Panckoucke edition); Wikisource "
                   "transcription under CC BY-SA 4.0 (Wikimedia terms) -- attribute "
                   "la.wikisource contributors",
        "prose_or_verse": "verse (dactylic hexameters), didactic herbal",
        "line_unit": "one verse per output line",
        "pages_file": f"data/corpora/{CODE}_pages.tsv",
        "page_id_meaning": "chapter = one herb section, '<roman numeral>_<herb name>' as in "
                           "the Wikisource headings",
        "page_count": len(sections),
        "line_count": len(rows),
        "verse_marker_typos": typos,
        "cleaning_steps": [
            "downloaded the raw wikitext of a pinned revision (action=raw&oldid)",
            "dropped the {{titulus2}} header template",
            "chapter headings '== I. Artemisia. ==' -> page_id 'I_Artemisia' (not kept as "
            "text lines)",
            "kept the lines inside <poem>...</poem>, one verse per line",
            "removed the verse-number templates {{Versus|n}} (every 5th verse); checked n "
            "against the running verse count: all agree except isolated typos listed in "
            "verse_marker_typos (a marker within the next three agrees again, so the verse "
            "count does not drift); last marker (2265) agrees; total = 2269 verses",
            "NFC, whitespace collapsed; orthography and punctuation as in the source "
            "(j, ae/oe, e.g. 'jecoris', 'coenam'; capitalisation of sentence starts)",
            f"page mapping written to data/corpora/{CODE}_pages.tsv and verified to have the "
            f"same line sequence as data/corpora/{CODE}.txt",
        ],
        "caveats": [
            "Not the Choulant 1832 edition: archive.org has only an uncorrected Tesseract OCR "
            "of Choulant (deviribusherbaru00mace) with Latin/German apparatus and other poems "
            "interleaved; the Wikisource text (Panckoucke edition via Corpus Corporum) is clean "
            "and verse-numbered, so it was preferred",
            "five verse-number markers in the Wikisource source are wrong (see "
            "verse_marker_typos, e.g. 1510 for 1570); the count re-agrees at the next marker, "
            "but a lost verse compensated by a doubled one inside a 5-verse window could not "
            "be excluded by this check",
            "the exact Panckoucke volume/year is not stated on the Wikisource page; the "
            "Corpus Corporum source was not cross-checked against a print edition",
            "normalised editorial orthography (classicising: ae, j, v/u as printed), not a "
            "diplomatic manuscript transcription; punctuation and capitals are editorial",
            "77-chapter main text only; additional/spurious herb chapters that some editions print as appendices are not part of this text",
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
