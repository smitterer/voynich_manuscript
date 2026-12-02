"""Old Occitan comparison corpus: Libre de vicis e de vertutz (BnF fr. 1049).

Source: COMETA - Corpus de l'occitan medieval comparatif et annote (ed. Marinus Wiedner, 2025),
Zenodo record 15300719, CC BY 4.0. Manuscript transcription (Transkribus HTR, manually
corrected; abbreviations expanded, word segmentation after DOM, u/v regularised).

The file BnF fr. 1049 contains (1) a verse planh on the death of King Robert of Sicily,
(2) the Libre de vicis e de vertutz (Occitan version of Frere Laurent's Somme le roi, 1279)
with its table of rubrics, (3) a 16th-c. French note, (4) Barlam et Josaphas.
We keep only the body of (2): prose.

Run: uv run python -I src/corpora/fetch_pro.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import regex  # noqa: E402

from common import download, normalise_lines, raw_dir, write_corpus  # noqa: E402

CODE = "pro"
RECORD = "https://zenodo.org/records/15300719"
URL = "https://zenodo.org/api/records/15300719/files/Fran%C3%A7ais_1049.txt/content"

# Body of the Libre de vicis e de vertutz: starts with the first commandment, after the
# table of rubrics and the French note on Henri III (1589); ends with the translator's
# colophon (dated 1279, i.e. the date of the French original).
START = regex.compile(r"^Le primiers\nmandamens\n", regex.M)
END = regex.compile(r"CC\.LXXIX\. deo gratias\.\n")


def clean(raw: str) -> tuple[str, dict]:
    s = START.search(raw)
    e = END.search(raw, s.end())
    if not s or not e:
        raise SystemExit("anchors not found")
    body = raw[s.start():e.end()]
    stats = {"hyphen_joins": 0, "blocks": 0}
    blocks = []
    for blk in regex.split(r"\n\s*\n", body):   # blank lines = column/page breaks in the MS
        lines = [ln.strip() for ln in blk.split("\n") if ln.strip()]
        if not lines:
            continue
        buf = ""
        for ln in lines:
            if buf.endswith("-"):
                buf = buf[:-1] + ln       # line-end hyphen: rejoin the split word
                stats["hyphen_joins"] += 1
            else:
                buf = f"{buf} {ln}" if buf else ln
        blocks.append(buf)
    # a word split across a column/page break (block ends with '-') is rejoined as well
    merged: list[str] = []
    for b in blocks:
        if merged and merged[-1].endswith("-"):
            merged[-1] = merged[-1][:-1] + b
            stats["hyphen_joins"] += 1
        else:
            merged.append(b)
    stats["blocks"] = len(merged)
    return normalise_lines(merged), stats


def main() -> None:
    rd = raw_dir(CODE)
    f = download(URL, rd / "COMETA_Français_1049.txt")
    raw = f.read_text(encoding="utf-8")
    text, stats = clean(raw)
    meta = {
        "language": "Old Occitan (Provençal / Languedocien scripta, 14th c.)",
        "title": "Libre de vicis e de vertutz (Occitan Somme le roi), redaction A",
        "author": "anonymous Occitan translator of Frère Laurent (O.P.), 'Somme le roi' (1279)",
        "date_composed": "French original 1279; Occitan translation 14th c. (Paris, BnF, "
                         "fr. 1049, 14th c.)",
        "edition": "COMETA: Corpus de l'occitan médiéval comparatif et annoté: Provence et "
                   "Languedoc, ed. Marinus Wiedner (2025), file 'Français_1049.txt' "
                   "(transcription of BnF fr. 1049)",
        "source_urls": [RECORD, URL],
        "licence": "CC BY 4.0 (COMETA, Zenodo record 15300719); the medieval text itself is "
                   "public domain. Attribution: Wiedner, Marinus (ed.) (2025), COMETA.",
        "prose_or_verse": "prose",
        "topic": "moral-theological treatise: commandments, creed, seven deadly sins and their "
                 "branches, Pater noster, gifts of the Holy Spirit, virtues",
        "cleaning_steps": [
            "kept only the body of the Libre de vicis e de vertutz: from 'Le primiers "
            "mandamens' to the colophon '... CC.LXXIX. deo gratias.' (dropped the verse planh "
            "on King Robert, the table of rubrics, a 16th-c. French note on Henri III, and the "
            "following Barlam et Josaphas)",
            f"rejoined {stats['hyphen_joins']} words split at line ends with '-' (manuscript "
            "lineation otherwise removed)",
            f"one block per manuscript column/page segment ({stats['blocks']} lines; blank lines "
            "in the transcription mark column/page breaks, not paragraphs)",
            "kept the transcription's spelling, punctuation (medieval points) and roman "
            "numerals like '.VII.'; whitespace normalised, NFC",
        ],
        "caveats": [
            "translation (from Old French), not an original Occitan composition",
            "semi-diplomatic manuscript transcription produced with HTR (Transkribus model "
            "'Old Occitan Handwriting', CER ~3.5 %) and manually corrected; residual "
            "recognition errors possible",
            "abbreviations expanded by the editor; u/v regularised; word segmentation follows "
            "DOM, and elision is written with a space instead of an apostrophe ('l ost', "
            "'d amor') -> clitics count as separate words",
            "words split across manuscript lines WITHOUT a hyphen in the MS are not rejoined "
            "(rare, e.g. 'si gar da')",
            "chapter headings (rubrics) are part of the running text",
            "~100k words: longer than the 50-80k target; truncate downstream if needed",
            "alternative original-Occitan prose in the same COMETA record: Vida de sancta "
            "Doucelina (BnF fr. 13503, ~37k words) - too short on its own",
        ],
    }
    write_corpus(CODE, text, meta, [f])


if __name__ == "__main__":
    main()
