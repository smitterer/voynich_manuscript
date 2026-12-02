"""Sanskrit VERSE with written sandhi (H-101/H-102, registered 0d6b36e): Mahabharata,
Bhismaparvan (book 6, includes the Bhagavadgita = chapters 23-40), Pune critical edition as
entered by Tokunaga et al., revised by J. Smith; GRETIL Unicode HTML (IAST).

One output line = one half-verse as the edition sets it (GRETIL suffixes a, c, e).
Excluded: speaker lines without suffix ("dhrtarastra uvaca"), star-passage insertions
('@' references) and the file header. Chapters (adhyaya) are the pages:
data/corpora/san_verse_pages.tsv (page_id <TAB> line).

Run: uv run python -I src/corpora/fetch_san_verse.py
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

import regex

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import OUT_BASE, download, normalise_lines, raw_dir, write_corpus  # noqa: E402

CODE = "san_verse"
URL = "https://gretil.sub.uni-goettingen.de/gretil/1_sanskr/2_epic/mbh/mbh_06_u.htm"
LINE = regex.compile(r"^06,(\d{3})\.(\d{3})([ace])\t(.+)$")
TAG = regex.compile(r"<[^>]*>")


def parse(raw: str) -> list[tuple[str, str]]:
    rows = []
    for ln in html.unescape(TAG.sub("", raw)).splitlines():
        m = LINE.match(ln.rstrip())
        if not m:
            continue
        text = m.group(4)
        text = regex.sub(r"[|/;,.!?()\[\]0-9]", " ", text)   # dandas, punctuation, numbers
        assert "@" not in text, ln
        rows.append((f"mbh06_{m.group(1)}", text))
    return rows


def main() -> None:
    rd = raw_dir(CODE)
    src = download(URL, rd / "mbh_06_u.htm")
    rows = parse(src.read_text(encoding="utf-8"))
    norm = [normalise_lines([t]).strip() for _, t in rows]
    rows = [(p, t) for (p, _), t in zip(rows, norm) if t]
    text = "\n".join(t for _, t in rows) + "\n"
    chapters = list(dict.fromkeys(p for p, _ in rows))
    meta = {
        "language": "Sanskrit (epic), IAST transliteration, sandhi applied (samhita text)",
        "title": "Mahabharata, Bhismaparvan (book 6, chapters 1-117, incl. Bhagavadgita 23-40), "
                 "verse half-lines only",
        "author": "anonymous (epic tradition; attributed to Vyasa)",
        "date_composed": "c. 3rd c. BCE - 4th c. CE (epic layers)",
        "edition": "Critical edition, Bhandarkar Oriental Research Institute (Pune 1933-66); "
                   "electronic text (C) BORI 1999, entered by M. Tokunaga et al., revised by "
                   "J. Smith; GRETIL Unicode version mbh_06_u.htm",
        "source_urls": [URL],
        "licence": "Electronic text (C) BORI 1999; GRETIL: 'for reference purposes only, copyright "
                   "and terms of usage as for source file' -- research use only, not "
                   "redistributed beyond this local repository",
        "prose_or_verse": "verse (mostly sloka, some tristubh), epic narrative and didactic",
        "line_unit": "one half-verse per output line (GRETIL suffixes a, c, e)",
        "pages_file": f"data/corpora/{CODE}_pages.tsv",
        "page_id_meaning": "chapter (adhyaya) of book 6, 'mbh06_<nnn>'",
        "page_count": len(chapters),
        "line_count": len(rows),
        "cleaning_steps": [
            "HTML tags removed, entities unescaped",
            "kept only lines '06,ccc.vvv[a|c|e]<TAB>text' (half-verses); dropped speaker lines "
            "without suffix and star-passage insertions ('d@...')",
            "dandas, punctuation and numbers replaced by spaces; avagraha (') kept in the text "
            "but dropped by synth.normalise_word",
            "NFC, whitespace collapsed",
            f"page mapping written to data/corpora/{CODE}_pages.tsv, verified identical in line "
            f"sequence to data/corpora/{CODE}.txt",
        ],
        "caveats": [
            "word spacing is editorial: Devanagari manuscripts write continuously; the IAST "
            "edition separates words where sandhi does not fuse them",
            "accents dropped by GRETIL; compounds written as one word",
            "mechanism comparison only (written sandhi), no claim about the origin of MS 408",
            "the BORI electronic text is copyrighted; research use only",
        ],
    }
    write_corpus(CODE, text, meta, [src])
    tsv = OUT_BASE / f"{CODE}_pages.tsv"
    tsv.write_text("".join(f"{a}\t{b}\n" for a, b in rows), encoding="utf-8")
    ref = (OUT_BASE / f"{CODE}.txt").read_text(encoding="utf-8").splitlines()
    back = [ln.split("\t", 1)[1] for ln in tsv.read_text(encoding="utf-8").splitlines()]
    assert back == ref, f"line sequence differs from {CODE}.txt"
    print(len(rows), "lines,", len(chapters), f"chapters; identical to {CODE}.txt")


if __name__ == "__main__":
    main()
