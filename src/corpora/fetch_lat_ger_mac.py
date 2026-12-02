"""MACARONIC Latin-German: the 'Erlauer Spiele' -- six religious plays (Christmas play, Three
Kings play, Easter play 'Visitacio sepulchri' with the quack-doctor scene, Mary Magdalene play,
'Ludus Judeorum circa sepulchrum', a lament of Mary) in ONE manuscript (Eger/Erlau, Hungary,
Archiepiscopal Library), 15th c., localised by the editor to western CARINTHIA (Gmünd /
Millstatt, upper Drau valley, next to Tyrol). Latin rubrics,
liturgical chants and Latin verses alternate with Bavarian-Austrian German verse, sometimes
within one line; the Jews' chant is a pseudo-Hebrew gibberish.

Source: Internet Archive item bub_gb_uzkLAAAAQAAJ (Google scan of the Oxford copy) of
Karl Ferdinand Kummer (ed.), Erlauer Spiele. Sechs altdeutsche Mysterien nach einer Handschrift
des XV. Jahrhunderts, Wien: Hölder 1882 -- ABBYY FineReader 11 OCR (ABBYY XML with line
coordinates). The XML is used (not the plain text) so that the editor's apparatus and
commentary printed below the text on each page can be cut off by layout.

Run: uv run python -I src/corpora/fetch_lat_ger_mac.py
"""

from __future__ import annotations

import gzip
import json
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import regex

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import download, normalise_lines, raw_dir, write_corpus  # noqa: E402

CODE = "lat_ger_mac"
IA_ID = "bub_gb_uzkLAAAAQAAJ"
XML_URL = f"https://archive.org/download/{IA_ID}/{IA_ID}_abbyy.gz"
META_URL = f"https://archive.org/metadata/{IA_ID}"
NS = "{http://www.abbyy.com/FineReader_xml/FineReader6-schema-v1.xml}"

FIRST, LAST = 66, 218          # scan pages (0-based leaf index) holding the six plays
SKIP = {174, 199}              # pages that are apparatus only (MS additions quoted in notes)
NOTE_GAP = 58                  # px top-to-top: line pitch ~41-50; notes follow a gap of ~60-130
MARGIN_X = 1100                # lines starting right of this are marginal folio numbers

HEAD = regex.compile(r"^[\dIVXLTlnSsoiOGt\s,.\-—–:;()!'‘’\"]{1,22}$")  # running head: 'III, 7-30.' / '36'
# first line of the editor's notes below the text: variant notes '547)', 'a)', commentary
# '858 Vgl. ...', '1047 f. = Wien. O. Sp.', 'Von 627-651 sind ...', 'Vgl. ...'
APP = regex.compile(r"^\s*(?:\d{1,4}\s*[a-z]?\s*(?:f\.|ff\.)?\s*[)}]|[a-zA-Z]\s*[)}]|\*+\s*\)|[¹²³]\))")
COMMENT = regex.compile(
    r"^\W?\d{1,4}(?:\s*[,.]\s*\d{1,4})*(?:\s*(?:—|-|bis)\s*\d{1,4})?\s*(?:f\.|ff\.|ft'\.)?\s*"
    r"(?:Vgl|vgl|=|—|-|bis|Aus|In |Wie |Der |Die |Das |Abakuk|Kindh|Sterz|Innsbr|Wien|Niederrh"
    r"|Trier|Hoffm|Hotfm|Sp\.|S\.)"
    r"|^(?:Vgl\.|Von \d|Bei |Uber |Über |Am |Hinter |Darnach |Daneben |Ohne |HHi |Siehe )")
# commentary vocabulary of the notes (sigla of other plays, 'Vgl.', variant notes '53)')
MARKER = regex.compile(
    r"\bVgl\.|\bvgl\.|\bSp\.|\bS\.\s?\d|\bHs\.|\bAnm\.|\bBrev\.|\bMone\b|Weinhold|Innsbr|Auferst"
    r"|Milchs|Siehe oben|\bZ\.\s?\d|\b\d{1,4}\)|(?:^|\s)[a-z]\)\s|\bRande\b|ergänzt|\bZeile|vielleicht|\bA\. R\.")
VERSE_INDENT_MAX_NOTES = 150   # notes' first lines are indented < ~100 px; verses ~170-200 px
NUMBERED = regex.compile(r"^\d[\d(GOoSIl!]{0,4}\s+(?=\S)")       # verse no. ('1(50' = OCR of 150)
SPEAKER_VERSE = regex.compile(r"^\p{Lu}[\p{L}.]+(?:\s\p{L}+)?\s*:\s*\*")   # 'Maria: * Du pist ...'
NUMONLY = regex.compile(r"^[\d\s.,;:'‘’]+$")


def load_pages(path: Path) -> dict[int, list[dict]]:
    pages: dict[int, list[dict]] = {}
    pi = -1
    with gzip.open(path) as fh:
        for _, el in ET.iterparse(fh, events=("end",)):
            if el.tag != NS + "page":
                continue
            pi += 1
            if FIRST <= pi <= LAST:
                rows = []
                for line in el.iter(NS + "line"):
                    txt = "".join(c.text or "" for c in line.iter(NS + "charParams")).strip()
                    if txt:
                        rows.append({"t": int(line.get("t")), "b": int(line.get("b")),
                                     "l": int(line.get("l")), "x": txt})
                pages[pi] = rows
            el.clear()
            if pi > LAST:
                break
    return pages


def merge_same_row(rows: list[dict]) -> list[dict]:
    """ABBYY sometimes splits one printed line (verse number | verse, cue | 'dicat:')."""
    rows = sorted(rows, key=lambda r: (r["t"], r["l"]))
    out: list[dict] = []
    for r in rows:
        if out and abs(r["t"] - out[-1]["t"]) <= 12:
            a, b = (out[-1], r) if out[-1]["l"] <= r["l"] else (r, out[-1])
            out[-1] = {"t": min(a["t"], b["t"]), "b": max(a["b"], b["b"]), "l": a["l"],
                       "x": a["x"] + " " + b["x"]}
        else:
            out.append(dict(r))
    return out


def page_text_rows(rows: list[dict]) -> tuple[list[dict], dict]:
    info = {"head": 0, "margin": 0, "notes": 0, "numonly": 0, "stray": 0}
    rows = [r for r in rows if "Digitized by" not in r["x"] and "Digltized" not in r["x"]]
    margin = [r for r in rows if r["l"] > MARGIN_X]
    info["margin"] = len(margin)
    rows = [r for r in rows if r["l"] <= MARGIN_X]
    body = []
    for r in rows:
        if r["t"] < 260 and (HEAD.match(r["x"]) or regex.match(r"^[IVX]+[,.]\s*\d", r["x"])):
            info["head"] += 1
        else:
            body.append(r)
    body = merge_same_row(body)
    info["stray"] = sum(1 for r in body if not regex.search(r"[\p{L}\d]", r["x"]))
    body = [r for r in body if regex.search(r"[\p{L}\d]", r["x"])]   # OCR specks like "'"
    cut = None
    base = min((r["l"] for r in body), default=0)
    for i in range(1, len(body)):
        gap = body[i]["t"] - body[i - 1]["t"]
        if gap <= NOTE_GAP:
            continue
        tail = body[i:]
        marked = [bool(MARKER.search(r["x"])) for r in tail]
        strong = APP.match(tail[0]["x"]) or COMMENT.match(tail[0]["x"]) or marked[0]
        no_verse = all(r["l"] - base <= VERSE_INDENT_MAX_NOTES for r in tail)
        if strong or (no_verse and sum(marked) >= 0.4 * len(marked)):
            cut = i                               # (sung parts are widely spaced but unmarked)
            break
    if cut is not None:
        info["notes"] = len(body) - cut
        body = body[:cut]
    keep = []
    for r in body:
        if NUMONLY.match(r["x"]):
            info["numonly"] += 1
            continue
        keep.append(r)
    return keep, info


def clean_piece(s: str) -> str:
    s = regex.sub(r"(?<=\S)\s?[a-z]\s?[)>]", "", s)          # footnote refs 'careret.a)' 'b>'
    s = regex.sub(r"[“\"'’*•^°]+\s?[)>]+", "", s)            # '“)' '*)' '•)'
    s = regex.sub(r"[)>]{1,2}\s*$", "", s)
    s = s.replace("*", "").replace("|", "").replace("(", "").replace(")", "")
    s = s.replace("[", "").replace("]", "")                    # editor's deletions: words kept
    s = regex.sub(r"\s+\.?\d{1,2}\s?(?:[ab]|<t)\.$", "", s)    # MS folio '8a.' '1 b.' '.9a.' at line end
    s = regex.sub(r"^[«»\"'‘’•]?\d[\dUXOoSIl]{0,3}[;.,]*\s+(?=\p{L})", "", s)  # verse no. ('1UO', '58U')
    s = regex.sub(r"\s+\d{1,3}\.$", "", s)                     # folio ref OCR'd as digits ('206.')
    s = regex.sub(r"(?<=\p{Ll})\d{1,3}(?=[\s.,;:!?]|$)", "", s)   # superscript refs glued to words
    s = regex.sub(r"(?<=[.,:;!?“”\"’'])\d{1,2}!?(?=\s|$)", "", s)  # footnote refs OCR'd as digits
    s = regex.sub(r"(?<!\S)0(?=\s+\p{L})", "O", s)             # interjection 'O' OCR'd as zero
    s = regex.sub(r"\s+[lIi]\s?[ab«]\.$", "", s)             # OCR of '1a.' / '1b.'
    return regex.sub(r"\s+", " ", s).strip()


def assemble(pages: dict[int, list[dict]]) -> tuple[list[str], dict]:
    out: list[str] = []
    prose: list[str] = []
    stats = Counter()

    def flush():
        if prose:
            joined = ""
            for part in prose:
                if joined.endswith("-") and regex.match(r"\p{Ll}", part):
                    joined = joined[:-1] + part
                else:
                    joined = (joined + " " + part).strip()
            out.append(joined)
            prose.clear()

    for p in range(FIRST, LAST + 1):
        if p in SKIP or p not in pages:
            stats["pages_skipped"] += 1
            continue
        rows = pages[p]
        if any("Inhaltsübersicht" in r["x"] for r in rows[:3]) or len(rows) <= 4:
            stats["pages_skipped"] += 1          # editor's synopsis pages, play title pages
            continue
        rows, info = page_text_rows(rows)
        for k, v in info.items():
            stats[k] += v
        stats["pages_used"] += 1
        base = min(r["l"] for r in rows)
        for r in rows:
            x = r["x"]
            numbered = NUMBERED.match(x)
            if r["l"] - base > 120 or numbered or SPEAKER_VERSE.match(x) or "*" in x[:12]:
                flush()                                 # verse line (indented / numbered / sung)
                x = NUMBERED.sub("", x)
                x = clean_piece(x)
                if x:
                    out.append(x)
                    stats["verse_lines"] += 1
            else:                                       # stage direction / speaker cue (prose)
                piece = clean_piece(x)
                cue = (len(piece) < 70 and piece.endswith(":")
                       and (not prose or prose[-1].rstrip()[-1:] in ".:!?"))
                if r["l"] - base > 40 or cue:
                    flush()                             # indented first line / speaker cue
                prose.append(piece)
                stats["prose_lines"] += 1
                if piece.endswith(":"):
                    flush()                             # a cue/direction ends before the verse
        # prose paragraphs may continue on the next page; verse never spans pages
    flush()
    return [o for o in out if regex.search(r"\p{L}", o)], dict(stats)


def main() -> None:
    rd = raw_dir(CODE)
    xml = download(XML_URL, rd / f"{IA_ID}_abbyy.gz")
    md = download(META_URL, rd / f"{IA_ID}_metadata.json")
    m = json.loads(md.read_text(encoding="utf-8"))["metadata"]
    assert "Erlauer" in m["title"], m["title"]
    pages = load_pages(xml)
    lines, stats = assemble(pages)
    text = normalise_lines(lines)

    meta = {
        "language": "Macaronic Latin + Early New High German (Bavarian-Austrian, Carinthian), "
                    "with a pseudo-Hebrew chant",
        "title": "Erlauer Spiele (six plays: Ludus in cunabilis Christi, Ludus trium magorum, "
                 "Visitacio sepulchri, Ludus Marie Magdalene in gaudio, Ludus Judeorum circa "
                 "sepulchrum, Marienklage)",
        "author": "anonymous",
        "date_composed": "manuscript 15th c. (Kummer 1882 dates it only by script and "
                         "watermarks to the 15th c.; a closer date was not verified here); the "
                         "plays are partly older; Kummer localises their present form to western "
                         "Carinthia (Gmünd/Millstatt area, mention of the Mur valley)",
        "edition": "Karl Ferdinand Kummer (ed.), Erlauer Spiele. Sechs altdeutsche Mysterien "
                   "nach einer Handschrift des XV. Jahrhunderts, Wien: Alfred Hölder 1882; "
                   f"Internet Archive item {IA_ID} ({m.get('ocr', 'OCR')}; Google scan of the "
                   "Oxford copy)",
        "source_urls": [f"https://archive.org/details/{IA_ID}", XML_URL, META_URL],
        "licence": "Public domain (published 1882; Internet "
                   f"Archive possible-copyright-status: {m.get('possible-copyright-status', 'n/a')})",
        "prose_or_verse": "VERSE (German rhymed couplets and Latin hymn stanzas) with Latin "
                          "prose stage directions; drama",
        "layout_stats": stats,
        "cleaning_steps": [
            f"parsed the ABBYY XML (line text + coordinates); scan pages {FIRST}-{LAST} "
            "(Kummer pp. 5-167, the six plays)",
            "skipped the editor's synopsis pages ('Inhaltsübersicht'), the play title pages and "
            f"two pages that hold only apparatus ({sorted(SKIP)}: manuscript additions quoted "
            "in the notes)",
            "per page: dropped 'Digitized by Google', running heads (page number / verse "
            "range, top of page), marginal folio numbers (right margin), number-only lines and "
            "OCR specks without letters/digits; "
            "printed lines split by the OCR merged by row",
            f"cut off the editor's apparatus and commentary below the text: everything from the "
            f"first line that follows a vertical gap > {NOTE_GAP} px (top-to-top), when the following "
            "block starts like a note ('53)', 'a)', '858 Vgl. ...', 'Von 627-651 sind ...') or "
            "carries the notes' vocabulary (Vgl., Sp., S. 12, Hs., Anm., sigla of other plays) "
            "in its first line, or (if no verse-indented line follows) in >= 40 % of its "
            "lines",
            "verse = lines indented > 120 px from the page's left text margin, lines starting "
            "with a verse number, sung lines marked '*' and verses with an inline speaker label "
            "('Maria: * Du pist ...'): one verse per output line, verse numbers removed",
            "other lines = Latin stage directions: joined into one paragraph per output line, "
            "line-end hyphens rejoined; short speaker cues ending in ':' ('Medicus dicit:') "
            "are their own line",
            "removed footnote reference marks ('careret.a)', 'etc.*)', and digits OCR'd from "
            "superscript marks after punctuation: 'Gabriel.6', 'dicit:4'), the editor's '*' "
            "(sung lines) and '||' (manuscript line/page break) signs, parentheses, and "
            "manuscript folio references at line end ('8a.', '1 b.')",
            "square brackets (the editor's marking of words he would delete) removed, the "
            "manuscript words kept",
            "a stand-alone '0' before a word (OCR of the interjection 'O') -> 'O'",
            "NFC; whitespace collapsed",
        ],
        "caveats": [
            "UNCORRECTED OCR (ABBYY FineReader 11 on a Google scan): expect character errors, "
            "esp. umlauts/u with diacritics ('mftgen' for 'mügen', 'h&ls' for 'häls'), c/e, "
            "u/n, l/i confusions, 'Tune' for 'Tunc', digits inside words ('6eri' = fieri, "
            "'paterno8ter') -- left as they are",
            "apparatus removal is layout-based: a few commentary lines may survive on pages "
            "where the gap before the notes is small, and a few text lines may be lost where "
            "a large gap occurs inside the text (e.g. before a scene heading)",
            "verse/prose decision by indentation; some Latin sung verses printed flush left "
            "are treated as prose lines",
            "Kummer's text is a normalised critical text, not a diplomatic transcription: "
            "abbreviations of the Latin stage directions (and the few German ones) expanded; "
            "orthography normalised after Weizsäcker (initial cz -> z, j/v/w only consonantal, "
            "i/u only vocalic, y -> i), but superscript vowels and s/ss/ß/z as in the MS; "
            "modern punctuation and capitals; the Jews' chants and Lucifer's verses IV 132-137 "
            "printed diplomatically; the editor's supplements (printed in italics) cannot be "
            "told apart in the OCR and are included",
            "the Latin share consists mostly of rubrics/stage directions and liturgical chant "
            "incipits; German dominates; genuine intra-line mixing occurs in places",
            "the Jews' chants ('Schiroli kakma nedana ...', 'amyn dakado kados ...') are "
            "pseudo-Hebrew gibberish -- kept, as part of the text",
        ],
    }
    write_corpus(CODE, text, meta, [xml, md])


if __name__ == "__main__":
    main()
