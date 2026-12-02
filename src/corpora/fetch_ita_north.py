"""NORTHERN ITALIAN (Venetian) recipe book: 'Libro di cucina / Libro per cuoco' of the
'Anonimo Veneziano' (14th/15th c.), 135 recipes, MS Rome, Biblioteca Casanatense 225 (15th c.).

Source: Thomas Gloning's digital version (22.12.2000, v.1) of the edition Ludovico Frati,
Libro di cucina del secolo XIV, Livorno: R. Giusti 1899 (Raccolta di rarità storiche e
letterarie 2), hosted by the University of Giessen.

Run: uv run python -I src/corpora/fetch_ita_north.py
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

import regex

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import download, normalise_lines, raw_dir, write_corpus  # noqa: E402

CODE = "ita_north"
URL = ("https://www.uni-giessen.de/de/fbz/fb05/germanistik/absprache/sprachverwendung/"
       "gloning/tx/frati.htm")

RECIPE = regex.compile(r"<h3>(.*?)</h3>\s*<p>(.*?)</p>", regex.S)
ROMAN = regex.compile(r"^([IVXLC]+)\.\s+")


def to_text(fragment: str) -> str:
    """Edition lines (<br />) -> running text. No line-end hyphenation occurs in this source
    (checked: no '-<br />')."""
    assert "-<br />" not in fragment
    t = regex.sub(r"<br\s*/?>", " ", fragment)
    t = regex.sub(r"\[\s*<i>manca la fine</i>\s*\]", " ", t)    # editor: 'end missing'
    t = regex.sub(r"\[\?=[^\]]*\]|\[=[^\]]*\]", " ", t)        # Gloning's glosses [=dolce] [?=ma-]
    t = regex.sub(r"\[\.\.\.\]|\(\?\)", " ", t)                # lacuna / uncertainty marks
    t = regex.sub(r"<[^>]+>", "", t)
    t = html.unescape(t)
    t = t.replace("_", " ")                                   # '[mille_c.]'
    t = t.replace("[", "").replace("]", "")                   # editor's supplements: keep words
    t = regex.sub(r"\s*\.\.\.\s*$", "", t.strip())             # trailing '...' of the torn last recipe
    return regex.sub(r"\s+", " ", t).strip()


def main() -> None:
    rd = raw_dir(CODE)
    f = download(URL, rd / "frati.htm")
    page = f.read_text(encoding="utf-8")
    start = page.index('id="parent-fieldname-text"')
    end = page.index("</section>", start)
    body = page[start:end]
    header = regex.search(r"<blockquote>(.*?)</blockquote>", body, regex.S).group(1)
    assert "Frati" in header and "Casanatense" in header

    recipes = RECIPE.findall(body)
    lines: list[str] = []
    numbers = []
    for head, text in recipes:
        h = to_text(head)
        m = ROMAN.match(h)
        assert m, h
        numbers.append(m.group(1))
        rubric = ROMAN.sub("", h)
        if rubric:
            lines.append(rubric)
        lines.append(to_text(text))
    assert len(recipes) == 135 and numbers[0] == "I" and numbers[-1] == "CXXXV", len(recipes)
    text = normalise_lines(lines)

    meta = {
        "language": "Old Venetian (northern Italian vernacular), 14th/15th c.",
        "title": "Libro di cucina / Libro per cuoco (Anonimo Veneziano), complete: 135 recipes "
                 "(the last one breaks off)",
        "author": "anonymous ('Anonimo Veneziano')",
        "date_composed": "late 14th or early 15th c. (Frati: 14th c.; manuscript "
                         "Casanatense 225: 15th c.)",
        "edition": "Ludovico Frati (ed.), Libro di cucina del secolo XIV, Livorno: R. Giusti "
                   "1899; digital version by Thomas Gloning, 22.12.2000, v.1 (header kept in "
                   "raw/frati.htm)",
        "source_urls": [URL],
        "licence": "Text public domain (medieval text; edition published 1899, editor Lodovico "
                   "Frati, d. 1941). Gloning's digital version: 'You may use/distribute this version "
                   "for non-profit use only (scholarly, private use) provided that this header "
                   "is included' -- research use only, header preserved in raw/.",
        "prose_or_verse": "prose (cookery recipes; some for the sick)",
        "cleaning_steps": [
            "downloaded the HTML page of Gloning's transcription; used only the "
            "'parent-fieldname-text' content (Gloning's header in <blockquote> skipped)",
            "135 recipes = <h3> rubric + <p> text; editor's Roman recipe numbers 'I.'..'CXXXV.' "
            "removed; the rubric (title) is kept as its own line, followed by the recipe text "
            "as one line",
            "edition line breaks (<br/>) joined with spaces (no hyphenated line ends occur)",
            "dropped the transcriber's glosses '[=dolce]', '[?=ma-]', the lacuna mark '[...]', "
            "uncertainty mark '(?)', the closing note '[manca la fine]' and the trailing '...'",
            "square brackets of supplied letters/words removed, content kept ('[s]chieto' -> "
            "'schieto', '[de]' -> 'de', '[mille_c.]' -> 'mille c.')",
            "dropped the sign-off 'TGl, 22.12.2000'",
            "HTML entities unescaped; NFC; whitespace collapsed",
        ],
        "caveats": [
            "Frati's 1899 text is a fairly conservative print transcription of the manuscript "
            "(spellings like 'maxenate', 'zenzevro', 'coxere', 'cossa' kept), with editorial "
            "punctuation and accents ('piú', 'è', 'à')",
            "contains numerals (1/2, 3, 6) and Roman numerals (XII, ij, vj) as in the edition; "
            "digits are not counted as words",
            "some Latin formulae (et cetera, Expliciunt) occur",
            "Venetian with some Tuscanising forms typical of the genre (recipe books circulated "
            "between regions)",
            "licence of the digital version is non-commercial (like the Bibliotheca Augustana "
            "texts used for gmh)",
        ],
        "recipe_count": len(recipes),
    }
    write_corpus(CODE, text, meta, [f])


if __name__ == "__main__":
    main()
