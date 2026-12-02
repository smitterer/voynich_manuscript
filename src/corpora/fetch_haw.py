"""Hawaiian prose: Baibala Hemolele (Hawaiian Bible), 1868 revision, from eBible.org (USFM,
public domain). Whole books in canonical order from Genesis until >= TARGET words
(clean book boundary), one paragraph per output line (paragraph = verses up to a USFM \\b
break or chapter end). Orthography as in the source: the 1868 text has no ʻokina and no
kahakō; this is checked and recorded in meta.json.

The zip is read in place (zipfile, .usfm members only); nothing is extracted or executed.

Run: uv run python -I src/corpora/fetch_haw.py
"""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path

import regex

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import download, normalise_lines, raw_dir, word_count, write_corpus  # noqa: E402

CODE = "haw"
URL = "https://ebible.org/Scriptures/haw1868_usfm.zip"
TARGET = 80000
DROP_MARKERS = {"id", "h", "toc1", "toc2", "toc3", "mt1", "s1"}   # titles, headings
OKINA = "\u02bb"
MACRONS = "āēīōūĀĒĪŌŪ"


def parse_book(usfm: str) -> list[str]:
    """Return paragraphs (verses joined) of one USFM book."""
    paras: list[str] = []
    cur: list[str] = []

    def flush():
        if cur:
            paras.append(" ".join(cur))
            cur.clear()

    for raw in usfm.splitlines():
        line = raw.strip()
        if not line:
            continue
        m = regex.match(r"\\([a-z0-9]+)\s*(.*)$", line)
        if not m:
            cur.append(line)          # continuation of previous verse
            continue
        mk, rest = m.group(1), m.group(2)
        if mk in DROP_MARKERS:
            continue
        if mk == "c":
            flush()
        elif mk == "b":
            flush()
        elif mk == "q1":
            if rest:
                cur.append(rest)
        elif mk == "v":
            vm = regex.match(r"\d+[a-z]?\s*(.*)$", rest)
            assert vm, line
            if vm.group(1):
                cur.append(vm.group(1))
        else:
            raise SystemExit(f"unexpected USFM marker \\{mk}: {line[:60]}")
    flush()
    for p in paras:
        assert "\\" not in p, p[:80]
    return paras


def main() -> None:
    rd = raw_dir(CODE)
    z = download(URL, rd / "haw1868_usfm.zip")
    used: list[str] = []
    paras: list[str] = []
    with zipfile.ZipFile(z) as zf:
        names = sorted(n for n in zf.namelist() if n.endswith(".usfm"))
        for name in names:
            book = regex.match(r"\d+-([0-9A-Z]{3})", Path(name).name).group(1)
            if book in {"FRT", "GLO", "INT", "BAK"}:
                continue
            if word_count("\n".join(paras)) >= TARGET:
                break
            paras.extend(parse_book(zf.read(name).decode("utf-8-sig")))
            used.append(book)
    text = normalise_lines(paras)
    has_okina = OKINA in text
    has_kahako = any(c in text for c in MACRONS)
    has_apostrophe = "'" in text
    meta = {
        "language": "Hawaiian ('Olelo Hawai'i), 19th c. missionary orthography",
        "title": f"Baibala Hemolele (Hawaiian Bible), books {', '.join(used)}",
        "author": "American Protestant missionaries with Hawaiian collaborators "
                  "(eBible: 'na na misionari i pai')",
        "date_composed": "translation 1820s-1839; 1868 revision",
        "edition": "Baibala Hemolele, 1868 revision; eBible.org translation id 'haw1868' "
                   "(Haiola build, source files dated 2025-12-12, zip dated 2026-10-30), "
                   "USFM",
        "source_urls": [URL, "https://ebible.org/haw1868/copyright.htm",
                        "https://ebible.org/Scriptures/details.php?id=haw1868"],
        "licence": "Public domain (eBible.org copyright page: 'Public Domain'; "
                   "translations.csv: Redistributable=True, Copyright='public domain')",
        "prose_or_verse": "prose (biblical narrative and law)",
        "books_used": used,
        "orthography": {
            "okina_U+02BB_present": has_okina,
            "kahako_macron_vowels_present": has_kahako,
            "ascii_apostrophe_present": has_apostrophe,
            "note": "1868 spelling without ʻokina and kahakō; the ASCII apostrophe occurs "
                    "as an elision mark (e.g. \"ia 'i\")",
        },
        "line_unit": "one paragraph per line (verses up to a USFM \\b break or chapter end)",
        "line_count": len(text.splitlines()),
        "cleaning_steps": [
            "read the .usfm members of the eBible zip in canonical order (Genesis first)",
            "dropped \\id, \\h, \\toc1-3, \\mt1 (book titles) and \\s1 headings "
            "('KA BUKE MUA A MOSE, I KAPAIA')",
            "removed chapter (\\c) and verse (\\v) numbers; \\q1 is only a line-formatting "
            "marker in this edition and is ignored",
            "verses joined into paragraphs; \\b and chapter boundaries start a new line",
            f"whole books until >= {TARGET} words (clean book boundary)",
            "NFC, whitespace collapsed; orthography and punctuation unchanged",
        ],
        "caveats": [
            "translated text (Bible), not original Hawaiian composition; register is "
            "archaic/biblical, many proper names transliterated from Hebrew/English",
            "no ʻokina and no kahakō (as in the 1868 print): homographs are not "
            "distinguished, word boundaries/particles as in 19th-c. spelling",
            "punctuation and capitalisation as in the eBible digitisation; capitalised first "
            "words of books (e.g. 'I KINOHI') kept",
            "eBible digitisation not collated against the 1868 print by me",
            "a few square-bracketed phrases (translators' supplied words, e.g. "
            "'[na sekela]') are kept with their brackets",
        ],
    }
    write_corpus(CODE, text, meta, [z])


if __name__ == "__main__":
    main()
