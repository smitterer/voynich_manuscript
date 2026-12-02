"""Italian comparison corpus: Il libro di Sidrach (Tuscan translation, 14th c.).

Source: Project Gutenberg #44549 (ed. Adolfo Bartoli, Bologna: Romagnoli 1868), fetched from
the PGLAF mirror because www.gutenberg.org was down for maintenance on 2026-12-02.

Run: uv run python -I src/corpora/fetch_ita.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import regex  # noqa: E402

from common import download, normalise_lines, raw_dir, write_corpus  # noqa: E402

CODE = "ita"
URL = "https://gutenberg.pglaf.org/4/4/5/4/44549/44549-0.txt"
CANONICAL = "https://www.gutenberg.org/ebooks/44549"

START = regex.compile(r"^\s+LIBRO DI SIDRAC\s*$", regex.M)   # title line of the text proper
END = regex.compile(r"^\s+INDICE\s*$", regex.M)               # editor's table of contents
NOTE = regex.compile(r"^\(\d+\)")                             # footnote paragraph "(123) ..."
NOTE_REF = regex.compile(r"\s*\(\d+\)")                       # inline footnote marker
CAP = regex.compile(r"^Cap\.\s")                              # editor's chapter numbers


def clean(raw: str) -> tuple[str, dict]:
    s = START.search(raw)
    e = END.search(raw, s.end())
    body = raw[s.end():e.start()]
    stats = {"note_paragraphs": 0, "tables_or_figures": 0, "chapters": 0}
    state = "text"
    keep: list[str] = []
    for block in regex.split(r"\n[ \t]*\n", body):
        st = block.strip()
        if not st:
            continue
        if CAP.match(st):
            stats["chapters"] += 1
            state = "text"
            continue
        if st.startswith("_"):            # rubric: the king's question (original text, italics)
            state = "text"
            keep.append(st)
            continue
        if NOTE.match(st):
            state = "note"
            stats["note_paragraphs"] += 1
            continue
        if state == "note":               # continuation of a footnote (quotes, OFr verse, tables)
            stats["note_paragraphs"] += 1
            continue
        indented = block.startswith("    ")
        if "[[" in st or regex.search(r"\S {3,}\S", st) or st.startswith("-----") \
                or "\\___" in st:
            stats["tables_or_figures"] += 1  # astrological tables / figure placeholders
            continue
        if indented and not regex.search(r"\p{Ll}{3,}", st):
            stats["tables_or_figures"] += 1
            continue
        keep.append(st)
    out = []
    for p in keep:
        p = NOTE_REF.sub("", p)
        p = p.replace("_", "")
        p = " ".join(p.split())
        out.append(p)
    return normalise_lines(out), stats


def main() -> None:
    rd = raw_dir(CODE)
    f = download(URL, rd / "pg44549-0.txt")
    raw = f.read_text(encoding="utf-8")
    if "START OF THE PROJECT GUTENBERG EBOOK 44549" not in raw:
        raise SystemExit("unexpected raw file (maintenance page?)")
    text, stats = clean(raw)
    meta = {
        "language": "Italian (Old Tuscan, 14th c.)",
        "title": "Il libro di Sidrach",
        "author": "anonymous Tuscan translator (of the Old French 'Livre de Sydrac', 13th c.)",
        "date_composed": "Italian translation late 13th/early 14th c.; base MS (Laurenziano) "
                         "copied 1382 by Benedetto di Banco degli Albizi",
        "edition": "Adolfo Bartoli (ed.), Il libro di Sidrach. Testo inedito del secolo XIV, "
                   "Parte prima (Testo), Bologna: Romagnoli 1868 (Collezione di opere inedite "
                   "o rare). Project Gutenberg eBook #44549.",
        "source_urls": [CANONICAL, URL],
        "licence": "Public domain (edition 1868; Project Gutenberg public-domain eBook; PG "
                   "header/licence not included in the cleaned text)",
        "prose_or_verse": "prose",
        "topic": "encyclopaedic question-and-answer dialogue: theology, cosmography, astrology, "
                 "medicine, virtues of herbs and stones, natural history",
        "cleaning_steps": [
            "kept only the text between the title line 'LIBRO DI SIDRAC' and the editor's "
            "'INDICE' (drops PG header/footer, dedication, editor's Avvertenza with its notes, "
            "and the table of contents)",
            f"dropped editor chapter headings 'Cap. N.' ({stats['chapters']})",
            f"dropped {stats['note_paragraphs']} footnote/apparatus paragraphs (variant "
            "readings from C. R. 1/2, Old French C. F. R. quotations, editor comments) and "
            "removed inline footnote markers '(N)'",
            f"dropped {stats['tables_or_figures']} astrological tables / figure placeholders",
            "kept the medieval rubrics (the king's questions) and the 1382 scribal colophon; "
            "removed Gutenberg italics underscores",
            "one paragraph per line, whitespace normalised, NFC",
        ],
        "caveats": [
            "translation from Old French, not an original Italian composition",
            "editor's text is a critical text based on the Laurenziano MS with emendations from "
            "Riccardiani MSS (readings silently adopted into the text; editor's supplements are "
            "not marked once underscores are removed)",
            "punctuation, capitalisation, apostrophes and accents are the 1868 editor's, "
            "spelling is largely the MS's (e.g. 'tenpo', 'Idio', 'sanza')",
            "contains some roman numerals in the astrological chapters",
        ],
    }
    write_corpus(CODE, text, meta, [f])


if __name__ == "__main__":
    main()
