"""German FORMULAIC verse, one verse per line (H-140, code ger_form): the 'Liederbuch' of
Clara Haetzlerin (Augsburg 1470/71, Prague, National Museum X A 12), selection of the
Bibliotheca Augustana (Ulrich Harsch 2008) after the edition of Carl Haltaus (1840).

Content: the formulaic front matter (Priameln, ABC-praise and ABC-abuse litanies, a rhymed
saints'-day farming calendar, ages-of-man and 'worth' series, proverb rules), Minnereden,
dawn songs (Tagelieder), love and New-Year songs, rhymed rules of conduct (Cato, Tischzucht)
and Freidank sayings.

One output line = one verse (<h3> line of the Augustana page). Pages are the Augustana pages:
one piece of the Liederbuch each, except Bl. 2r-5v, where one page holds several short
numbered pieces of one manuscript leaf. data/corpora/ger_form_pages.tsv (page_id <TAB> line)
is verified to have the same line sequence as data/corpora/ger_form.txt.

Run: uv run python -I src/corpora/fetch_ger_form.py
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

import regex

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import OUT_BASE, download, normalise_lines, raw_dir, write_corpus  # noqa: E402

CODE = "ger_form"
BASE = "https://www.hs-augsburg.de/~harsch/germanica/Chronologie/15Jh/Haetzlerin/"
INDEX = "hae_l000.html"
EXTRA = ("hae_intr.html", "hae_quel.html")       # kept in raw/ for the record, not parsed
NOT_TEXT = {
    "hae_manu.html": "facsimile page",
    "hae_001r.html": "title leaf (no verse)",
    "hae_001v.html": "owner's note (no verse)",
    "hae_003v.html": "'Das Register der Rede' = table of contents (list of titles)",
    "hae_103k.html": "'Nota du Hußwirt': household account in prose entries ('Jtem vmb prott "
                     "... lib. dn.'), roman numerals and money abbreviations, not verse",
    "hae_359v.html": "colophon (no verse)",
    "hae_360r.html": "owner's note (no verse)",
    "hae_360v.html": "owner's name (no verse)",
}
SUP = {"v": "ͮ", ":": "̈"}             # superscript v / diaeresis over the letter before


def decode_page(data: bytes) -> str:
    """Declared UTF-8; map any stray single byte through cp1252 (as in fetch_gmh.py)."""
    s = data.decode("utf-8", errors="surrogateescape")
    return regex.sub(r"[\udc80-\udcff]",
                     lambda m: bytes([ord(m.group(0)) - 0xDC00]).decode("cp1252", errors="replace"),
                     s)


def page_list(index_html: str) -> list[str]:
    out: list[str] = []
    for ln in regex.findall(r'href="(hae_[0-9a-z]+\.html)', index_html):
        if ln not in out and ln not in (INDEX, *EXTRA):
            out.append(ln)
    return out


def page_id(fname: str, h2: str) -> str:
    """'Bl. 106v-107r (II, 31)' -> 'II_031'; front matter 'Bl. 2r - 2v' -> 'Bl_002r'."""
    m = regex.search(r"\((I{1,2}),\s*(\d+)\)", h2)
    if m:
        return f"{m.group(1)}_{int(m.group(2)):03d}"
    m = regex.search(r"Bl\.\s*(\d+)([rv])", h2)
    assert m, (fname, h2)
    return f"Bl_{int(m.group(1)):03d}{m.group(2)}"


def clean_verse(inner: str, stats: dict) -> str | None:
    """One <h3> verse -> text, or None if the line is not text of the songbook."""
    # a line set wholly in italics = marginal entry / rubric instruction ('oder sprich also:')
    bare = regex.sub(r"&#0*13[9];|&#0*155;|\s", "", inner)
    if regex.fullmatch(r"<i>.*</i>", bare, regex.S):
        stats["italic_lines_dropped"] += 1
        return None
    s = regex.sub(r'<span class="super">([^<]*)</span>',
                  lambda m: SUP.get(m.group(1), m.group(1)), inner)
    s = regex.sub(r"<[^>]+>", "", s)              # <u> expansions, rubric initials, <i> letters
    s, k = regex.subn(r"(?<!&)#(\d{3,5});", r"&#\1;", s)   # one entity lacks its '&' (re#7813;)
    stats["malformed_entities_fixed"] += k
    s = html.unescape(s)
    s, k = regex.subn(r"\s*\[[^\]]*\]\s*", " ", s)   # [288r] folio marks, [er]/[gat] conjectures
    stats["bracket_insertions_removed"] += k
    s, k = regex.subn(r"\s+\((?:Christus|Christenl\.|Christi)\)", "", s)  # editor's glosses
    stats["glosses_removed"] += k
    s = regex.sub(r"(?<=\p{L})\(([^()\s]+)\)", r"\1", s)        # d(omi)n(u)m -> dominum
    s = regex.sub(r"(?<=\p{L})\(([^()\s]+)\)", r"\1", s)
    s = regex.sub(r"\s*‹\s*›\s*", " ", s)         # empty supplement marks left after [..]
    stats["supplement_marks"] += s.count("‹")
    s = s.replace("‹", "").replace("›", "")       # editor's supplied letters/words: keep text
    s = s.replace("­", "")
    s = regex.sub(r"\s+", " ", s).strip()
    if not s:
        return None
    assert not regex.search(r"[()\[\]<>{}|=#*]|\d", s), f"leftover markup: {s!r}"
    return s


def extract(page_html: str, fname: str, stats: dict) -> tuple[str, list[str]]:
    m = regex.search(r"<!--\s*contentus\s*-->(.*?)<!--\s*finis contentus", page_html, regex.S)
    assert m, fname
    body = m.group(1)
    h2 = html.unescape(regex.sub(r"<[^>]+>", "", regex.search(r"<h2[^>]*>(.*?)</h2>", body,
                                                                 regex.S).group(1)))
    verses = []
    for inner in regex.findall(r"<h3\b[^>]*>(.*?)</h3>", body, regex.S | regex.I):
        v = clean_verse(inner, stats)
        if v is not None:
            verses.append(v)
    return page_id(fname, h2), verses


def main() -> None:
    rd = raw_dir(CODE)
    idx = download(BASE + INDEX, rd / INDEX)
    raw_files = [idx] + [download(BASE + e, rd / e) for e in EXTRA]
    pages = page_list(decode_page(idx.read_bytes()))
    stats = {"italic_lines_dropped": 0, "bracket_insertions_removed": 0, "glosses_removed": 0,
             "supplement_marks": 0, "malformed_entities_fixed": 0}
    rows: list[tuple[str, str]] = []
    used, skipped = [], []
    for p in pages:
        f = download(BASE + p, rd / p, pause=0.3)
        raw_files.append(f)
        if p in NOT_TEXT:
            skipped.append(p)
            continue
        pid, verses = extract(decode_page(f.read_bytes()), p, stats)
        assert verses, f"no verse on {p}"
        assert all(r[0] != pid for r in rows), f"duplicate page id {pid}"
        used.append(p)
        rows.extend((pid, v) for v in verses)
    assert set(skipped) == set(NOT_TEXT), set(NOT_TEXT) ^ set(skipped)
    text = normalise_lines(v for _, v in rows)
    norm = text.splitlines()
    assert len(norm) == len(rows), "empty lines would shift the page mapping"
    rows = [(sec, ln) for (sec, _), ln in zip(rows, norm)]
    sections = list(dict.fromkeys(sec for sec, _ in rows))
    per = [sum(1 for s, _ in rows if s == p) for p in sections]
    print(f"pages used: {len(used)}, skipped: {len(skipped)}; {stats}")
    meta = {
        "language": "Early New High German (East Swabian/Augsburg scribal language, 1470/71)",
        "title": "Liederbuch der Clara Hätzlerin (selection of the Bibliotheca Augustana): "
                 "Priameln, ABC-litanies, rhymed calendar and proverb series, Minnereden, "
                 "Tagelieder, love songs, rhymed rules of conduct",
        "author": "anonymous authors; compiled/written by Clara Hätzlerin (Augsburg) for Jörg "
                  "Roggenburg",
        "date_composed": "manuscript 1470/71 (colophon 'Anno dni Augspurg etc. lxxi'); texts "
                         "14th-15th c., some older (Freidank sayings, 13th c.)",
        "edition": "Carl Haltaus (ed.), Liederbuch der Clara Hätzlerin. Aus der Handschrift des "
                   "böhmischen Museums zu Prag, Quedlinburg/Leipzig: Basse 1840 (reprint ed. "
                   "Hanns Fischer, Berlin 1966); digital version Bibliotheca Augustana (Ulrich "
                   "Harsch 2008), folio references to Prague NM X A 12",
        "source_urls": [BASE + INDEX, BASE + "hae_quel.html"],
        "licence": "Text of the 1840 edition is in the public domain. The Bibliotheca Augustana "
                   "transcription is offered free for non-commercial use; used here for "
                   "research only, not redistributed beyond the local project.",
        "prose_or_verse": "verse (rhymed couplets and strophic song verse; the front matter "
                          "partly short list-verses of Priameln and ABC series)",
        "line_unit": "one verse per output line (one <h3> line of the edition page)",
        "pages_file": f"data/corpora/{CODE}_pages.tsv",
        "page_id_meaning": "one piece of the Liederbuch, '<part>_<nnn>' = Haltaus numbering "
                           "(I = part 1 songs, II = part 2 Reden, e.g. 'II_031'); for the "
                           "front matter (Bl. 2r-5v, several short numbered pieces per leaf) "
                           "the manuscript leaf, 'Bl_<nnn><r|v>'",
        "page_count": len(sections),
        "line_count": len(rows),
        "lines_per_page_min_median_max": [min(per), sorted(per)[len(per) // 2], max(per)],
        "pages_skipped": NOT_TEXT,
        "cleaning_stats": stats,
        "cleaning_steps": [
            "downloaded the Augustana index (hae_l000.html) and every page it links, in index "
            "order; all pages kept in raw/; pages without songbook verse skipped (see "
            "pages_skipped)",
            "kept only the <h3> verse lines inside the 'contentus' div; dropped navigation, "
            "<h1>/<h2> headings (folio and Haltaus number), <h4> piece titles and piece "
            "numbers (rubrics such as 'Von schaiden', 'Ain tagweis', '9.'), <h6> verse numbers "
            "(every 5th verse) and separator lines",
            "dropped verse lines set wholly in italics (marginal entries and the rubric 'oder "
            "sprich also:'); single italic letters inside a verse are kept",
            "superscript letters: <span class=super>v</span> -> combining small v (U+036E) on "
            "the letter before ('wav' = w + a + superscript v), superscript ':' -> combining "
            "diaeresis (U+0308); other superscripts kept inline",
            "underlined abbreviation expansions (<u>m</u>) kept as plain letters; red initials "
            "merged into their word",
            "editor's supplements in ‹...› kept as text, the marks removed; square-bracket "
            "insertions removed entirely (folio marks '[288r]', editor's conjectures '[er]', "
            "'[gat]', the deleted dittography '[treiben]')",
            "editor's glosses '(Christus)', '(Christenl.)', '(Christi)' after the nomina sacra "
            "removed; in-word expansion parentheses dissolved ('d(omi)n(u)m' -> 'dominum')",
            "HTML entities unescaped (&#139;/&#155; are the edition's ‹ ›; one entity "
            "written without '&', 're#7813;', repaired to 'reẅ'), NFC, whitespace "
            "collapsed; spelling, capitals and punctuation of the edition kept",
            f"page mapping written to data/corpora/{CODE}_pages.tsv and verified to have the "
            f"same line sequence as data/corpora/{CODE}.txt",
        ],
        "caveats": [
            f"A selection, not the complete Liederbuch: {len(used)} Augustana pages (front "
            "matter Bl. 2r-5v, part I songs and Priameln, part II Reden); Haltaus prints many "
            "more pieces. The selection is the digitiser's, not random",
            "Formula density is uneven: the front matter (Bl. 2r-5v, about 170 verses) is "
            "highly formulaic list-verse (ABC praise/abuse series, one word per line; 'Am "
            "mentag/afftermentag/mittwoch ...'; 'X Jar ain kitz, XX Jar ain kalb ...'; 'Ain "
            "zaun wert dr‹iü› Jar ... drey'; saints'-day farming calendar), the bulk is "
            "conventional love lyric and Minnereden in rhymed couplets, formulaic by genre "
            "(stock phrases 'mein hertz', 'lieb', 'schaiden', 'fräd') but not litany-like",
            "Line length varies strongly by genre: one-word lines in the ABC series, 3-8 "
            "words in songs and couplets",
            "Refrains and repetition: Tagelieder and songs repeat refrain verses in each "
            "stanza; I_115/I_116/I_117 are three songs composed 'each on the other' (same "
            "opening 'Mein hordt, ... schaiden'), similar but not duplicates; series pieces "
            "repeat a frame word on every line ('Am ...', 'Ain ... drey ...', 'Jar ain ...' "
            "anaphora). Expect elevated line-to-line word identity in those pages",
            "Rhyme: adjacent lines in couplets share their endings by construction (rhyme), "
            "which affects any letter-level similarity to the line above",
            "Not one dialect/author: Swabian scribal orthography of 1470/71 over texts of "
            "different origin; Haltaus' text is close to the manuscript (u/v, i/j, 'ů', "
            "superscript letters), not normalised MHG",
            "Combining marks (U+036E, U+0308, and 'ů' as precomposed U+016F) are part of the "
            "words; downstream normalisation decides whether they count as separate letters",
            "Region and date fit the H-140 wish list (Augsburg, 1470/71); genre is mixed "
            "formulaic verse rather than charms/Segen -- no clean >= 8,000-word "
            "Segen/charm collection with one formula per line was found",
        ],
    }
    write_corpus(CODE, text, meta, raw_files)
    tsv = OUT_BASE / f"{CODE}_pages.tsv"
    tsv.write_text("".join(f"{a}\t{b}\n" for a, b in rows), encoding="utf-8")
    ref = (OUT_BASE / f"{CODE}.txt").read_text(encoding="utf-8").splitlines()
    back = [ln.split("\t", 1)[1] for ln in tsv.read_text(encoding="utf-8").splitlines()]
    assert back == ref, f"line sequence differs from {CODE}.txt"
    print(len(rows), "lines,", len(sections), f"sections; identical to {CODE}.txt")


if __name__ == "__main__":
    main()
