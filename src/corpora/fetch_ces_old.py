"""Old Czech corpus: Jan Hus, "Postilla" (Výklad svatých čtení nedělních), 1413.

Source: K. J. Erben (ed.), Mistra Jana Husi Sebrané spisy české, díl II, Praha: B. Tempský,
1866 (public domain), Internet Archive scan of the University of Toronto (Robarts) copy,
identifier sebranespisyesk02husjuoft, ABBYY OCR plain text (_djvu.txt).

Erben prints the text in the orthography of the 1414 manuscript transcribed into 19th-c.
letters (ie/uo diphthongs, 'sě', '-óv', 'die' etc. preserved), not modernised.

Run: uv run python -I src/corpora/fetch_ces_old.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import regex  # noqa: E402

from common import download, normalise_lines, raw_dir, write_corpus  # noqa: E402

CODE = "ces_old"
IA_ID = "sebranespisyesk02husjuoft"
URL = f"https://archive.org/download/{IA_ID}/{IA_ID}_djvu.txt"
META_URL = f"https://archive.org/metadata/{IA_ID}"
START_MARK = "Milosrdný spasitel"          # first words of Hus's preface (OCR: "MilosrdDý")
TARGET_WORDS = 80_000                     # stop after the first sermon ending ("Amen.") past this

WS = regex.compile(r"\s+")


def is_footnote(line: str) -> bool:
    # Erben's footnotes: ")  té vescě.  -)  Petra a Filipa.  ^)  do Jeruzaléma."
    # marker = up to 3 non-space chars directly followed by ')' at line start or after space
    marks = regex.findall(r"(?:^|\s)\S{0,3}\)(?=\s)", line)
    return bool(marks) and (regex.match(r"\s*\S{0,3}\)\s", line) is not None or len(marks) >= 2)


def is_header_or_junk(line: str) -> bool:
    toks = line.split()
    if not toks:
        return False
    # running heads "2  Čtenie  1.", "Nedéle  prvá  v  Advent.  3", "Ke čteni 46. 431",
    # "432 Dodavek.", signature marks "1*", "M. }. Hui sebrué spUy. II. |"
    if len(toks) <= 7 and regex.search(r"\d", line):
        return True
    if regex.search(r"sebr\S*\s+sp", line, regex.I):
        return True
    letters = len(regex.findall(r"\p{L}", line))
    if letters < 0.5 * len(line.replace(" ", "")):   # OCR garbage (stamps, plate noise)
        return True
    return False


def clean_tokens(line: str) -> str:
    # footnote reference marks and OCR debris: ^ ' " - * ® glued to words in the Gospel quotes
    line = line.replace("^", " ").replace("®", " ").replace("|", " ")
    line = regex.sub(r"(?<=\p{L}[,.;:!?]?)\s*['\"’“”]+-?(?=\s|$)", "", line)
    toks = [t for t in line.split() if regex.search(r"\p{L}", t) or regex.fullmatch(r"[,.;:!?—–-]+", t)]
    return " ".join(toks)


def final_clean(p: str) -> str:
    # editorial parentheses "(k)", "pochlebenství(m)" and gloss brackets "[t. Kristus]":
    # keep the words, drop the bracket characters
    p = regex.sub(r"[()\[\]{}]", "", p)
    # OCR debris / footnote reference marks and stray digits
    p = regex.sub(r"[*\\=€°§•■$%<>£/|0-9]", "", p)
    p = regex.sub(r"(?<!\p{L})'+|'+(?!\p{L})", "", p)
    # drop tokens that no longer contain a letter (except punctuation tokens)
    toks = [t for t in p.split() if regex.search(r"\p{L}", t) or regex.fullmatch(r"[,.;:!?—–-]+", t)]
    return " ".join(toks)


def main() -> None:
    rd = raw_dir(CODE)
    f = download(URL, rd / f"{IA_ID}_djvu.txt")
    mf = download(META_URL, rd / f"{IA_ID}_metadata.json")
    raw = f.read_text(encoding="utf-8")
    lines = raw.splitlines()

    # locate start (OCR may garble a letter: allow 1-2 errors)
    start = next(i for i, ln in enumerate(lines)
                 if regex.search(r"(?:Milosrdný\s+spasitel){e<=2}", WS.sub(" ", ln)))

    paras: list[str] = []
    cur: list[str] = []
    words = 0

    def flush():
        nonlocal cur, words
        if cur:
            p = " ".join(cur)
            paras.append(p)
            words += sum(1 for t in p.split() if regex.search(r"\p{L}", t))
            cur = []

    stop_line = None
    for i in range(start, len(lines)):
        ln = WS.sub(" ", lines[i]).strip()
        if not ln:
            # paragraph break only if previous text ends a sentence (page breaks also give blanks)
            if cur and regex.search(r"[.!?:]['\"“”]?$", cur[-1]):
                flush()
                if words >= TARGET_WORDS and regex.search(r"Amen\.$", paras[-1]):
                    stop_line = i
                    break
            continue
        if is_footnote(ln) or is_header_or_junk(ln):
            continue
        ln = clean_tokens(ln)
        if not ln:
            continue
        if cur and cur[-1].endswith("-") and not cur[-1].endswith(" -"):
            cur[-1] = cur[-1][:-1] + ln.split(" ", 1)[0]
            rest = ln.split(" ", 1)[1] if " " in ln else ""
            if rest:
                cur.append(rest)
            continue
        cur.append(ln)
    else:
        flush()

    text = normalise_lines(final_clean(p) for p in paras)
    print(f"start line {start}, stop line {stop_line}, paragraphs {len(paras)}")

    meta = {
        "language": "Old Czech (early 15th c.)",
        "title": "Postilla (Výklad svatých čtení nedělních)",
        "author": "Jan Hus",
        "date_composed": "1413 (manuscript used by the editor: 1414)",
        "edition": "Karel Jaromír Erben (ed.), Mistra Jana Husi Sebrané spisy české z nejstarších "
                   "známých pramenů, díl II, Praha: Bedřich Tempský, 1866; Internet Archive scan "
                   f"'{IA_ID}' (University of Toronto, Robarts Library), ABBYY OCR text",
        "source_urls": [URL, f"https://archive.org/details/{IA_ID}"],
        "licence": "Public domain (published 1866; editor K. J. Erben d. 1870; Internet Archive "
                   "metadata: possible-copyright-status NOT_IN_COPYRIGHT)",
        "prose_or_verse": "prose (sermons / Gospel commentary, includes quoted Gospel pericopes)",
        "cleaning_steps": [
            "Started at the first words of Hus's preface ('Milosrdný spasitel'), dropping the "
            "volume title pages",
            "Removed running heads/page numbers/signature marks (lines of <=7 tokens containing a "
            "digit, e.g. '2 Čtenie 1.', 'Nedéle prvá v Advent. 3'; consequence: short chapter "
            "lines such as 'Píše svatý Mat. v 21 kapitole.' and 'Čtenie 2.' are dropped as well)",
            "Removed Erben's footnote lines (lines starting with a ')' marker or containing >=2 "
            "markers such as '-)', '^)')",
            "Removed footnote reference symbols (^, ®, trailing quote/apostrophe marks after "
            "words) and tokens without letters (page/verse numbers)",
            "Re-joined words hyphenated at line ends",
            "Dropped bracket characters of Erben's editorial supplements '(k)' and glosses "
            "'[t. Kristus]' (the bracketed words are kept); removed OCR debris characters "
            "(* \\ = € ° § • ■ $ % < > £ / |), stray digits and apostrophes not inside words",
            "Joined lines into paragraphs; blank lines count as paragraph breaks only after "
            "sentence-final punctuation (page breaks otherwise)",
            f"Truncated at the first sermon end ('Amen.') after {TARGET_WORDS} words",
            "NFC normalisation, whitespace collapsed",
        ],
        "caveats": [
            "OCR text (ABBYY, 2009 scan), not hand-corrected: expect scattered character errors "
            "(e.g. ť/f, l/t, í/ř confusions, occasional merged words)",
            "Marginal biblical references printed in the margin (e.g. 'Luc. 11.', 'Jan 14') may "
            "survive inside lines as OCR fragments",
            "Orthography: Erben's 1866 transcription of the 1414 manuscript into modern letters "
            "(diacritics instead of digraphs) but with Old Czech forms preserved (ie, uo, sě, "
            "-óv, die); not a diplomatic transcription",
            "Religious prose (sermons), not a herbal/medical text; no comparable public-domain "
            "Old Czech medical/herbal text in clean digital form was found",
            "Contains Czech Gospel quotations (Hus's own translation) embedded in the commentary",
        ],
    }
    write_corpus(CODE, text, meta, [f, mf])


if __name__ == "__main__":
    main()
