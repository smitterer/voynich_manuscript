"""Middle High German corpus: Konrad von Megenberg, "Das Buch der Natur" (1348-50).

Source: Bibliotheca Augustana (Ulrich Harsch, digital version 2023) of the edition
Franz Pfeiffer, Stuttgart: Karl Aue, 1861.

Run: uv run python -I src/corpora/fetch_gmh.py
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import regex  # noqa: E402

from common import download, normalise_lines, raw_dir, write_corpus  # noqa: E402

CODE = "gmh"
BASE = "https://www.hs-augsburg.de/~harsch/germanica/Chronologie/14Jh/KonradMegenberg/"
INDEX = "kon_0000.html"
# Books used (whole books only). Book III (animals, ~60k words) is left out so that the corpus
# stays within ~90k words and keeps the parts closest to the Voynich MS topics:
# I man/body/medicine, II heavens/planets/weather, IV trees, V herbs, VI stones, VII metals,
# VIII wondrous springs. The rhymed prooemium and the epilogue (partly verse) are skipped.
BOOKS = ("1", "2", "4", "5", "6", "7", "8")


def page_list(index_html: str) -> list[str]:
    links = regex.findall(r'href="(kon_[^"]+)"', index_html)
    seen, out = set(), []
    for ln in links:
        if ln in ("kon_0000.html", "kon_intr.html", "kon_quel.html", "kon_caus.html"):
            continue
        if not ln.endswith(".html"):
            ln = ln.replace("html", ".html")  # one broken link: kon_104902html
        if ln not in seen:
            seen.add(ln)
            out.append(ln)
    return out


def decode_page(data: bytes) -> str:
    """Pages are declared UTF-8, but a few contain stray Windows-1252 bytes (0x9C = 'œ').

    Decode as UTF-8 and map any undecodable single byte through cp1252.
    """
    s = data.decode("utf-8", errors="surrogateescape")
    return regex.sub(r"[\udc80-\udcff]",
                     lambda m: bytes([ord(m.group(0)) - 0xDC00]).decode("cp1252", errors="replace"),
                     s)


def extract(page_html: str) -> list[str]:
    """Return running-text paragraphs of one chapter page.

    The running text sits in <h3> (first paragraph, with a red initial) and <p> elements of the
    content table; chapter numbers/titles are <h4>, book titles <h1>/<h2>. Only h3/p with real
    text inside the "contentus" div are kept.
    """
    m = regex.search(r'<div class="contentus">(.*?)<!--\s*finis contentus', page_html, regex.S)
    if not m:
        return []
    body = m.group(1)
    paras = []
    for tag, inner in regex.findall(r"<(h3|p)\b[^>]*>(.*?)</\1>", body, regex.S | regex.I):
        t = regex.sub(r"<[^>]+>", "", inner)
        t = html.unescape(html.unescape(t))   # some pages double-escape "&amp;#156;" (= œ)
        t = regex.sub(r"&#0*156;?", "\u0153", t)    # leftover/malformed entity for œ
        t = t.replace("\u00ad", "")              # soft hyphens
        t = regex.sub(r"\s+", " ", t).strip()
        if not t or regex.fullmatch(r"[\s_ .]*", t):
            continue
        paras.append(t)
    return paras


def main() -> None:
    rd = raw_dir(CODE)
    idx = download(BASE + INDEX, rd / INDEX)
    pages = page_list(decode_page(idx.read_bytes()))
    raw_files = [idx]
    lines: list[str] = []
    used_pages = []
    for p in pages:
        # book id = first character after "kon_" (1..8); prooemium/epilogue are skipped
        book = p[4]
        f = download(BASE + p, rd / p)   # every page is kept in raw/, selected ones are used
        if book not in BOOKS:
            continue
        raw_files.append(f)
        used_pages.append(p)
        lines.extend(extract(decode_page(f.read_bytes())))
    print(f"pages used: {len(used_pages)} of {len(pages)}")

    cleaned = []
    for t in lines:
        # editorial brackets/sigla, if any: drop bracketed editor insertions like [Von dem Menschen]
        t = regex.sub(r"\s*\[[^\]]{0,80}\]\s*", " ", t)
        cleaned.append(t)
    text = normalise_lines(cleaned)

    meta = {
        "language": "Middle High German (East Franconian/Bavarian, mid-14th c.)",
        "title": "Das Buch der Natur",
        "author": "Konrad von Megenberg",
        "date_composed": "1348-1350",
        "edition": "Franz Pfeiffer (ed.), Das Buch der Natur von Konrad von Megenberg. Die erste "
                   "Naturgeschichte in deutscher Sprache, Stuttgart: Karl Aue, 1861; digital "
                   "version Bibliotheca Augustana (Ulrich Harsch, 2023)",
        "source_urls": [BASE + INDEX],
        "licence": "Text of the 1861 edition is in the public domain (editor d. 1868). The "
                   "Bibliotheca Augustana transcription is offered free for non-commercial use; "
                   "used here for research only, not redistributed beyond the local project.",
        "prose_or_verse": "prose",
        "cleaning_steps": [
            "Downloaded index + chapter pages (kon_*.html) in book order",
            "Kept only <h3>/<p> running-text elements inside the 'contentus' div; dropped "
            "navigation, book/chapter titles (<h1>/<h2>/<h4>), chapter numbers, separator lines",
            "HTML entities unescaped (twice: some pages double-escape); '&#156;' and raw cp1252 "
            "byte 0x9C -> 'œ' as printed in the edition",
            "Removed short bracketed editorial insertions [..]",
            "Used whole books I, II, IV, V, VI, VII, VIII; skipped Book III (animals) for length "
            "and the rhymed prooemium/epilogue (verse); all pages are kept in raw/",
            "Removed soft hyphens; one bracketed editorial insertion removed",
            "NFC normalisation, whitespace collapsed, one paragraph per line",
        ],
        "caveats": [
            "Pfeiffer's 1861 critical text, normalised towards a Bavarian MHG standard with "
            "circumflexes for long vowels (â, ê, î, ô, û) — editorial, not diplomatic orthography",
            "Not the complete work: Book III (animals, ~60k words) omitted; the books used are "
            "each complete and in edition order (I, II, IV-VIII)",
            "Round brackets are part of the edition's punctuation (Megenberg's own glosses, e.g. "
            "'(daz ist der pischof)') and are kept",
            "Topic close to the Voynich MS: natural history, herbs, medicine, astronomy",
        ],
        "pages_used": f"{len(used_pages)} chapter pages of books {', '.join(BOOKS)}",
    }
    write_corpus(CODE, text, meta, raw_files)


if __name__ == "__main__":
    main()
