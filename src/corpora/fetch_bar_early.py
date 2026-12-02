"""Early-15th-c. BAVARIAN prose: Hans Schiltberger, Reisebuch (Munich/Freising, written after
his return in 1427), text of the Nuremberg manuscript as edited by Valentin Langmantel,
Bibliothek des Litterarischen Vereins in Stuttgart 172, Tübingen 1885.

Source: German Wikisource, ProofreadPage transcription (all pages 'fertig', i.e. proofread
twice) of the Langmantel edition, pages 'Seite:Hans Schiltbergers Reisebuch.djvu/007' .. '/118'
(= edition pp. 1-112, the whole travel account; the variant apparatus 'Lesarten', the editor's
essays, glossary and indexes on pp. 113-197 are not used).

Run: uv run python -I src/corpora/fetch_bar_early.py
"""

from __future__ import annotations

import html
import json
import sys
import urllib.parse
from pathlib import Path

import regex

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import download, normalise_lines, raw_dir, write_corpus  # noqa: E402

CODE = "bar_early"
API = "https://de.wikisource.org/w/api.php"
WORK = "Hans Schiltbergers Reisebuch nach der Nürnberger Handschrift"
PAGE = "Seite:Hans Schiltbergers Reisebuch.djvu/{:03d}"
FIRST, LAST = 7, 118          # djvu pages of the text proper (edition pp. 1-112)
BATCH = 50                    # API limit for titles= per request

HEADING = regex.compile(r"\{\{LineCenterSize\|[^|{}]*\|[^|{}]*\|(.*?)\}\}\s*$")
CHAPNO = regex.compile(r"^\[?\s*\d+\.\s*(?:\(\d+\.?\)\.?)?\s*")


def api_url(params: dict) -> str:
    return API + "?" + urllib.parse.urlencode(params)


def strip_templates(s: str, names: tuple[str, ...]) -> str:
    """Remove {{Name ...}} templates (with nested templates) for the given names."""
    out, i = [], 0
    pat = regex.compile(r"\{\{\s*(?:" + "|".join(map(regex.escape, names)) + r")\b")
    while True:
        m = pat.search(s, i)
        if not m:
            out.append(s[i:])
            return "".join(out)
        out.append(s[i:m.start()])
        depth, j = 0, m.start()
        while j < len(s):
            if s.startswith("{{", j):
                depth += 1
                j += 2
            elif s.startswith("}}", j):
                depth -= 1
                j += 2
                if depth == 0:
                    break
            else:
                j += 1
        i = j


def clean_body(wt: str) -> str:
    s = regex.sub(r"<noinclude>.*?</noinclude>", "", wt, flags=regex.S)
    s = regex.sub(r"<ref\b[^>]*/>", "", s)
    s = regex.sub(r"<ref\b[^>]*>.*?</ref>", "", s, flags=regex.S)   # footnotes (editor, WS)
    s = strip_templates(s, ("CRef",))                               # footnote template
    s = regex.sub(r"\[\[Datei:[^\]]*\]\]", "", s)                    # inline symbol image
    s = s.replace("''", "")                                         # italics
    return s


def parse_page(wt: str) -> tuple[list[tuple[str, str]], bool]:
    """Return ([(kind, text)], ends_paragraph). kind = 'p' (paragraph) or 'h' (heading)."""
    s = clean_body(wt)
    ends_par = "{{PRZU}}" in s
    s = s.replace("{{PRZU}}", "")
    items: list[tuple[str, str]] = []
    for block in regex.split(r"\n\s*\n", s):
        lines = [ln.strip() for ln in block.split("\n") if ln.strip()]
        if not lines:
            continue
        buf: list[str] = []
        for ln in lines:
            m = HEADING.match(ln)
            if m:
                if buf:
                    items.append(("p", " ".join(buf)))
                    buf = []
                items.append(("h", m.group(1)))
            else:
                assert "{{" not in ln and "<" not in ln and "[[" not in ln, ln
                buf.append(ln)
        if buf:
            items.append(("p", " ".join(buf)))
    return items, ends_par


def heading_text(h: str) -> str | None:
    """Keep manuscript rubrics, drop the editor's bracketed chapter summaries."""
    t = html.unescape(h).strip()
    if regex.fullmatch(r"\[.*\]\.?", t):
        return None
    t = CHAPNO.sub("", t).strip()
    if not t or (t.startswith("[") and t.rstrip(".").endswith("]")):
        return None
    if t.startswith("[") and "]" not in t[:-1]:
        return None
    return t


def main() -> None:
    rd = raw_dir(CODE)
    raw_files = []
    main_url = api_url({"action": "query", "titles": WORK, "prop": "revisions|info",
                        "rvprop": "ids|timestamp|content", "rvslots": "main",
                        "format": "json", "formatversion": "2"})
    raw_files.append(download(main_url, rd / "main_page.json"))
    pages: dict[int, dict] = {}
    for b0 in range(FIRST, LAST + 1, BATCH):
        nums = list(range(b0, min(b0 + BATCH - 1, LAST) + 1))
        url = api_url({"action": "query", "titles": "|".join(PAGE.format(n) for n in nums),
                       "prop": "revisions", "rvprop": "ids|timestamp|content",
                       "rvslots": "main", "format": "json", "formatversion": "2"})
        f = download(url, rd / f"pages_{nums[0]:03d}-{nums[-1]:03d}.json")
        raw_files.append(f)
        for p in json.loads(f.read_text(encoding="utf-8"))["query"]["pages"]:
            pages[int(p["title"].rsplit("/", 1)[1])] = p
    assert sorted(pages) == list(range(FIRST, LAST + 1)), "missing pages"

    revids, quality = {}, set()
    paras: list[str] = []
    open_par: list[str] = []
    dropped_headings = 0
    for n in range(FIRST, LAST + 1):
        rev = pages[n]["revisions"][0]
        wt = rev["slots"]["main"]["content"]
        revids[f"{n:03d}"] = rev["revid"]
        quality.add(regex.search(r'pagequality level="(\d)"', wt).group(1))
        items, ends_par = parse_page(wt)
        for k, (kind, txt) in enumerate(items):
            if kind == "h":
                if open_par:
                    paras.append(" ".join(open_par))
                    open_par = []
                t = heading_text(txt)
                if t is None:
                    dropped_headings += 1
                else:
                    paras.append(t)
                continue
            # a paragraph that starts a page continues the open paragraph of the previous page
            open_par.append(txt)
            if k < len(items) - 1:
                paras.append(" ".join(open_par))
                open_par = []
        if ends_par and open_par:
            paras.append(" ".join(open_par))
            open_par = []
    if open_par:
        paras.append(" ".join(open_par))

    cleaned = []
    for p in paras:
        p = html.unescape(p)
        p = regex.sub(r"\(\d+\.?\)\s*", "", p)        # editor's chapter numbers of Neumann's ed.
        p = p.replace("[", "").replace("]", "")    # editorial supplements: keep words, drop brackets
        p = regex.sub(r"\s+([,.;:!?])", r"\1", p)
        cleaned.append(p)
    text = normalise_lines(cleaned)

    main_rev = json.loads((rd / "main_page.json").read_text(encoding="utf-8"))["query"]["pages"][0]
    meta = {
        "language": "Early New High German, Bavarian (Munich; Central Bavarian), first half "
                    "of the 15th c.",
        "title": "Hans Schiltbergers Reisebuch (Nuremberg manuscript), complete travel "
                 "account, introduction + chapters 1-67",
        "author": "Hans (Johannes) Schiltberger of Munich/Freising",
        "date_composed": "after his return in 1427 (c. 1427-1430); the Nuremberg manuscript "
                         "used by Langmantel is 15th c.",
        "edition": "Valentin Langmantel (ed.), Hans Schiltbergers Reisebuch nach der Nürnberger "
                   "Handschrift, Bibliothek des Litterarischen Vereins in Stuttgart 172, "
                   "Tübingen 1885; German Wikisource ProofreadPage transcription, page status "
                   f"level(s) {sorted(quality)} (4 = proofread twice), main page revision "
                   f"{main_rev['revisions'][0]['revid']}",
        "source_urls": ["https://de.wikisource.org/wiki/" + WORK.replace(" ", "_"),
                        main_url, API + " (titles=Seite:Hans Schiltbergers Reisebuch.djvu/007"
                        "..118, prop=revisions)"],
        "page_revisions": revids,
        "licence": "Text public domain (15th c.; edition published 1885). "
                   "Wikisource transcription: CC BY-SA 4.0 / public domain marking per "
                   "Wikimedia terms -- attribute de.wikisource contributors.",
        "prose_or_verse": "prose (travel account / description of the Ottoman, Mongol and "
                          "Middle Eastern world)",
        "cleaning_steps": [
            "downloaded via the MediaWiki API the main page and the 112 transcluded page "
            "wikitexts 'Seite:...djvu/007'..'/118' (= edition pp. 1-112); revision ids recorded "
            "in page_revisions",
            "dropped <noinclude> header/footer (page status, citation template)",
            "removed all footnotes: <ref>...</ref>, <ref name/follow=...> continuations, "
            "{{CRef}} templates (editor's notes and Wikisource 'Vorlage:' notes)",
            "chapter headings: the editor's chapter numbers '12. (11.)' removed; headings that "
            "are the editor's bracketed modern-German summaries ('[Bajasid erobert ...]', also "
            f"'[Einleitung.]') dropped ({dropped_headings}); manuscript rubrics (unbracketed, "
            "e.g. 'Von dem grossen zug den chönig Sigmundt ... ist hernach ze merckenn.') kept "
            "as their own line",
            "square brackets of the editor's supplements removed, the supplied letters/words "
            "kept (e.g. '[E]s' -> 'Es', '[man die]' -> 'man die')",
            "removed the editor's parenthesised concordance numbers '(58)' (chapter numbers "
            "of Neumann's edition) at paragraph starts",
            "removed two inline images of an abbreviation symbol (p. 94) and italic markup",
            "paragraphs: blank lines in the wikitext; a paragraph continues across a page "
            "break unless the page ends with {{PRZU}}; one paragraph (or rubric) per line",
            "HTML entities unescaped; space before punctuation removed; NFC; whitespace "
            "collapsed",
        ],
        "caveats": [
            "Langmantel prints the Nuremberg manuscript with light normalisation (modern "
            "punctuation and capitalisation of names; manuscript spelling otherwise kept: "
            "'pin', 'chönig', 'pey', 'thausent', 'ain')",
            "Roman numerals of the manuscript (XII, M°CCCLXXXXIIII) are kept and count as words",
            "Some foreign words and quoted Turkish/Tatar/Armenian phrases occur (e.g. the "
            "Islamic creed 'Thary bir dur ...', place names)",
            "Topic is travel/ethnography, not medicine; prose preferred over the medical but "
            "diplomatic-only alternatives (see report)",
            "Wikisource page revisions can change; the raw API JSON in raw/ is the version used",
        ],
        "pages_used": f"djvu pages {FIRST:03d}-{LAST:03d} (edition pp. 1-112)",
    }
    write_corpus(CODE, text, meta, raw_files)


if __name__ == "__main__":
    main()
