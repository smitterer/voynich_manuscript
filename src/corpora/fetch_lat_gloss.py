"""Medieval Latin GLOSSARY, one entry per line: Sinonoma Bartholomei (synonym list of
medical/botanical terms, 14th c., attributed to John Mirfeld), ed. J. L. G. Mowat,
Anecdota Oxoniensia, Mediaeval and Modern Series I.1, Oxford: Clarendon Press 1882.

Source: Internet Archive scan 'sinonomabarthol00mowagoog' (Google scan of an Oxford copy,
ABBYY FineReader OCR). The ABBYY XML (_abbyy.gz) is used because it carries character
coordinates, font size per run and a superscript flag, which allow the medieval text to be
separated from Mowat's apparatus without guessing from plain text:

- body text is set at fs ~20, Mowat's footnotes at fs 15-16  -> lines with median fs < 18
  are dropped (as is everything on a page below the first footnote line);
- footnote reference numbers are superscript runs -> dropped (runs <= 3 chars);
- running heads ('SINONOMA BARTHOLOMEI.', page numbers) and the signature marks are dropped;
- entries are rebuilt from the hanging-indent layout: the paragraph sign (OCR 'C', 'ft', ...)
  hangs in the margin, the lemma starts ~100 px further right, continuation lines are indented
  another ~100 px. A line starts a new entry iff its first word (after the mark) begins
  within 60 px of the leftmost first-word x shared by >= 2 lines of its column block (a
  paragraph sign glued to the lemma, e.g. 'CArmoyse', also starts an entry).

Output: data/corpora/lat_gloss.txt (one entry per line) and data/corpora/lat_gloss_pages.tsv
(page_id <TAB> entry; page_id = printed page 'p009'..'p044' on which the entry starts),
verified to have the same line sequence.

Run: uv run python -I src/corpora/fetch_lat_gloss.py
"""

from __future__ import annotations

import gzip
import statistics
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import regex

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import OUT_BASE, download, normalise_lines, raw_dir, write_corpus  # noqa: E402

CODE = "lat_gloss"
IA_ID = "sinonomabarthol00mowagoog"
BASE = f"https://archive.org/download/{IA_ID}"
NS = "{http://www.abbyy.com/FineReader_xml/FineReader6-schema-v1.xml}"
FIRST_PAGE, LAST_PAGE = 19, 54        # ABBYY page indices; printed page = index - 10
PAGE_OFFSET = 10
BODY_FS = 18.0                        # body ~20, footnotes 15-16
INDENT = 60                           # px tolerance for "entry start" column position

HEADER = regex.compile(r"^[\p{Lu}\s.]{6,}$")             # 'SINONOMA BARTHOLOMEI.'
INCIPIT = regex.compile(r"Incipiunt\s+Sino")
EXPLICIT = regex.compile(r"Expliciunt\s+Sinonoma")
LACUNA = regex.compile(r"\[\s*[.\s]*\]|\[\s*\?\s*\]")     # '[ . . . ]', '[?]'
GREEK = regex.compile(r"\p{Greek}")
LETTER = regex.compile(r"\p{L}")
SMALL_ABOVE_FOOT: list[str] = []      # diagnostics: small-type lines dropped inside the body


class Word:
    __slots__ = ("text", "l", "sup")

    def __init__(self, text: str, l: int, sup: bool):
        self.text, self.l, self.sup = text, l, sup


def line_words(line) -> tuple[list[Word], float]:
    """Split an ABBYY <line> into words (wordStart / spaces), tracking x and superscript."""
    words: list[Word] = []
    sizes: list[float] = []
    for f in line.iter(NS + "formatting"):
        sup = f.get("superscript") == "true"
        fs = float((f.get("fs") or "0").rstrip("."))
        for c in f.iter(NS + "charParams"):
            ch = c.text or ""
            if not sup and ch.strip():
                sizes.append(fs)
            if not ch.strip():
                words.append(Word("", 0, sup))   # space -> word boundary
                continue
            new = (c.get("wordStart") == "true" or not words or words[-1].text == ""
                   or words[-1].sup != sup)
            if new:
                words.append(Word(ch, int(c.get("l", "0")), sup))
            else:
                words[-1].text += ch
    words = [w for w in words if w.text]
    return words, (statistics.median(sizes) if sizes else 0.0)


def page_lines(page) -> list[dict]:
    """Body lines of one page: [{'block':id,'col':0/1,'t':y,'words':[Word]}] in reading order."""
    width = int(page.get("width"))
    raw = []
    for bi, b in enumerate(page.iter(NS + "block")):
        if b.get("blockType") != "Text":
            continue
        bl = int(b.get("l"))
        col = 0 if (bl + int(b.get("r"))) / 2 < width / 2 else 1
        for line in b.iter(NS + "line"):
            words, fs = line_words(line)
            if words:
                raw.append({"block": bi, "col": col, "bt": int(b.get("t")),
                            "t": int(line.get("t")), "fs": fs, "words": words})
    # footnote zone: from the first small-type line (with >= 3 letters) downwards
    small = [r["t"] for r in raw if r["fs"] < BODY_FS
             and len(LETTER.findall("".join(w.text for w in r["words"]))) >= 3]
    foot_y = min(small) if small else 10 ** 9
    body = []
    for r in raw:
        text = " ".join(w.text for w in r["words"])
        if r["t"] >= foot_y - 20:
            continue
        if r["fs"] < BODY_FS:
            SMALL_ABOVE_FOOT.append(text)
            continue
        if HEADER.match(text) or len(LETTER.findall(text)) < 3 and len(r["words"]) <= 2:
            continue                                     # running head / page number
        body.append(r)
    body.sort(key=lambda r: (r["col"], r["bt"], r["t"]))
    return body


def column_ref(xs: list[int]) -> int:
    """Leftmost first-word x shared by >= 2 lines of a block (robust to one OCR outlier,
    e.g. a paragraph sign glued to the lemma: 'CArmoyse')."""
    xs = sorted(xs)
    for x in xs:
        if sum(1 for y in xs if x <= y <= x + INDENT) >= 2:
            return x
    return xs[0]


def clean_token(t: str) -> str:
    t = t.replace("[", "").replace("]", "")
    t = regex.sub(r"(?<=\p{L})[*?^'\"°§$¹²³\d]+", "", t)   # footnote marks glued to words
    return t


def clean_entry(words: list[str]) -> str:
    s = " ".join(words)
    s = LACUNA.sub(" ", s)
    s = regex.sub(r"\[([^\]]*?)\?\]", r"[\1]", s)              # '[quando?]' -> '[quando]'
    toks = []
    for t in s.split():
        if GREEK.search(t):
            continue
        t = clean_token(t)
        if not LETTER.search(t):                               # digits, '*', braces, marks
            if regex.fullmatch(r"[.,:;]", t) and toks:
                toks[-1] += t
            continue
        toks.append(t)
    return " ".join(toks)


def build(abbyy: Path) -> tuple[list[tuple[str, str]], dict]:
    with gzip.open(abbyy, "rb") as fh:
        root = ET.parse(fh).getroot()
    pages = list(root.iter(NS + "page"))
    entries: list[list] = []          # [page_id, [words]]
    stats = {"lines": 0, "dropped_marks": 0, "dropped_superscripts": 0}
    started = done = False
    for idx in range(FIRST_PAGE, LAST_PAGE + 1):
        pid = f"p{idx - PAGE_OFFSET:03d}"
        body = page_lines(pages[idx])
        # leftmost first-word x per block (= lemma position of entry-start lines)
        firsts: dict[int, list[int]] = {}
        prepared = []
        for r in body:
            ws = [w for w in r["words"] if not (w.sup and len(w.text) <= 3)]
            stats["dropped_superscripts"] += len(r["words"]) - len(ws)
            if not ws:
                continue
            # paragraph sign hanging in the margin: a 1-2 char token followed by the lemma
            mark = (len(ws) > 1 and len(ws[0].text) <= 2 and ws[1].l - ws[0].l > 40
                    and (ws[0].text in {"C", "ft", "(", "«", "<J", "C.", "(J", "€", "c"}
                         or not ws[0].text.isalpha()))
            glued = not mark and regex.match(r"^C\p{Lu}\p{Ll}", ws[0].text) is not None
            if mark:
                stats["dropped_marks"] += 1
                ws = ws[1:]
            elif glued:                          # 'CArmoyse' = paragraph sign + lemma
                stats["dropped_marks"] += 1
                stats["glued_marks"] = stats.get("glued_marks", 0) + 1
                ws[0].text = ws[0].text[1:]
            prepared.append((r, ws, glued))
            if not glued:
                firsts.setdefault(r["block"], []).append(ws[0].l)
        for r, ws, glued in prepared:
            text = " ".join(w.text for w in ws)
            if not started:
                if INCIPIT.search(text):
                    started = True
                continue
            if EXPLICIT.search(text):
                done = True
                break
            stats["lines"] += 1
            ref = column_ref(firsts.get(r["block"], [ws[0].l]))
            is_start = glued or ws[0].l - ref < INDENT or not entries
            if is_start:
                entries.append([pid, [w.text for w in ws]])
            else:
                prev = entries[-1][1]
                if prev and prev[-1].endswith("-") and len(prev[-1]) > 1:
                    prev[-1] = prev[-1][:-1] + ws[0].text       # re-join hyphenation
                    prev.extend(w.text for w in ws[1:])
                else:
                    prev.extend(w.text for w in ws)
        if done:
            break
    assert started and done, "incipit/explicit not found"
    rows = [(pid, clean_entry(ws)) for pid, ws in entries]
    rows = [(pid, e) for pid, e in rows if e]
    return rows, stats


def main() -> None:
    rd = raw_dir(CODE)
    abbyy = download(f"{BASE}/{IA_ID}_abbyy.gz", rd / f"{IA_ID}_abbyy.gz")
    djvu = download(f"{BASE}/{IA_ID}_djvu.txt", rd / f"{IA_ID}_djvu.txt")
    metaf = download(f"https://archive.org/metadata/{IA_ID}", rd / f"{IA_ID}_metadata.json")
    rows, stats = build(abbyy)
    text = normalise_lines(e for _, e in rows)
    norm = text.splitlines()
    assert len(norm) == len(rows)
    rows = [(pid, ln) for (pid, _), ln in zip(rows, norm)]
    pages = list(dict.fromkeys(p for p, _ in rows))
    stats["small_type_lines_dropped_above_footnotes"] = len(SMALL_ABOVE_FOOT)
    print(stats)
    for t in SMALL_ABOVE_FOOT:
        print("  small-type line dropped:", t[:80])
    meta = {
        "language": "Latin (medieval), with Middle English / Anglo-Norman vernacular synonyms "
                    "inside entries",
        "title": "Sinonoma Bartholomei (medico-botanical synonym glossary), complete",
        "author": "anonymous compiler; attributed to John Mirfeld (d. 1407), Breviarium "
                  "Bartholomei appendix",
        "date_composed": "late 14th c. (MS Oxford, Pembroke College 2)",
        "edition": "J. L. G. Mowat (ed.), Sinonoma Bartholomei: a glossary from a fourteenth-"
                   "century manuscript in the library of Pembroke College, Oxford (Anecdota "
                   "Oxoniensia, Mediaeval and Modern Series I.1), Oxford: Clarendon Press, "
                   "1882, pp. 9-44; Internet Archive item "
                   f"'{IA_ID}' (Google scan of an Oxford University copy), ABBYY FineReader XML",
        "source_urls": [f"{BASE}/{IA_ID}_abbyy.gz", f"https://archive.org/details/{IA_ID}"],
        "licence": "Public domain (published 1882; editor J. L. G. Mowat d. 1894; Internet "
                   "Archive metadata: possible-copyright-status NOT_IN_COPYRIGHT)",
        "prose_or_verse": "glossary (one lemma + synonyms/definition per entry)",
        "line_unit": "one glossary entry per output line (rebuilt from the printed layout; "
                     "NOT manuscript lines)",
        "pages_file": f"data/corpora/{CODE}_pages.tsv",
        "page_id_meaning": "printed page of Mowat 1882 on which the entry starts "
                           "('p009'-'p044')",
        "page_count": len(pages),
        "line_count": len(rows),
        "build_stats": stats,
        "cleaning_steps": [
            "parsed the ABBYY FineReader XML (character coordinates, font size, superscript "
            "flag) of the pages from 'Incipiunt Sinonoma Bartholomei' (p. 9) to 'Expliciunt "
            "Sinonoma Bartholomei' (p. 44); incipit and explicit lines themselves dropped",
            "dropped Mowat's footnotes (lines with median font size < 18 vs body ~20, and "
            "everything below the first footnote line of a page), running heads, page numbers, "
            "signature marks",
            "dropped superscript runs of <= 3 characters (footnote reference numbers) and "
            "footnote marks glued to words (*, ?, digits, quotes); dropped tokens without "
            "letters and tokens containing Greek letters (OCR of Greek etymologies)",
            "dropped the paragraph sign (OCR 'C', 'ft', '(' ...) hanging in the margin",
            "entries rebuilt from the hanging indent: line starts a new entry iff its first "
            "word is within 60 px of the leftmost first-word x of its column block; "
            "continuation lines appended, line-end hyphens re-joined",
            "editorial lacuna marks '[ . . . ]' and '[?]' removed; other square brackets "
            "(Mowat's supplements, e.g. 'ord[ei]') removed, the supplied letters kept",
            "two columns per page read left then right; NFC, whitespace collapsed",
            f"page mapping written to data/corpora/{CODE}_pages.tsv and verified to have the "
            f"same line sequence as data/corpora/{CODE}.txt",
        ],
        "caveats": [
            "BELOW the 10,000-word target (complete text, ~8.7k words): Sinonoma Bartholomei "
            "was chosen over Alphita (Mowat 1887, larger) because all Alphita OCRs on "
            "archive.org are poor where it matters: the ABBYY OCR of the Oxford scan "
            "(sinonomabarthol01mowagoog) garbles the italic lemmata (e.g. 'Aoada' for "
            "Acacia, c->o) and glues margin line numbers into words ('medicisas' = medicis "
            "25); the Tesseract OCRs interleave both columns with the variant apparatus and "
            "notes. Topping up with Alphita would also mix two editorial orthographies "
            "(Alphita 'uel', 'quedam' vs. Sinonoma 'vel', 'quaedam')",
            "OCR text (ABBYY FineReader, Google scan), not hand-corrected: scattered character "
            "errors (e.g. 'Sinoiioma', 'AlkifnM', 'qusedam' for quaedam)",
            "vernacular (Middle English, some Anglo-Norman) synonyms are part of the medieval "
            "entries and are kept (e.g. 'Absintheum, i. wermode')",
            "editorial orthography of Mowat's edition (expanded abbreviations, ae for e in some "
            "words, punctuation and capitalised lemmata are editorial)",
            "entry segmentation is geometric: a few brace groups ('Alumen ... } idem') and "
            "entries the OCR merged across a line may be split or joined differently from print",
            "lines with abnormal OCR font size (< 18) inside the body would be lost as "
            "footnotes; none were seen in spot checks, but this was not verified for every page",
        ],
    }
    write_corpus(CODE, text, meta, [abbyy, djvu, metaf])
    tsv = OUT_BASE / f"{CODE}_pages.tsv"
    tsv.write_text("".join(f"{a}\t{b}\n" for a, b in rows), encoding="utf-8")
    ref = (OUT_BASE / f"{CODE}.txt").read_text(encoding="utf-8").splitlines()
    back = [ln.split("\t", 1)[1] for ln in tsv.read_text(encoding="utf-8").splitlines()]
    assert back == ref, f"line sequence differs from {CODE}.txt"
    print(len(rows), "entries,", len(pages), f"pages; identical to {CODE}.txt")


if __name__ == "__main__":
    main()
