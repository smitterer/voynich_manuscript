"""ITALIAN VERSE, one verse per line (H-150, code ita_verse): Florentine/Tuscan 'cantari' in
ottava rima of the 14th century, from Ezio Levi (ed.), Fiore di leggende. Cantari antichi
(Bari: Laterza 1914, Scrittori d'Italia 59), as proofread on Italian Wikisource.

Selection: the nine poems (14 cantari) that Levi's Nota dates to the 14th century -- Bel
Gherardino, Pulzella gaia, Liombruno, La donna del Vergiù, Gibello, Madonna Elena, and Antonio
Pucci's Gismirante, Bruto di Bretagna, Madonna Lionessa. Left out: 'Istoria di tre giovani
disperati e di tre fate' (15th c.), 'Cerbino' (c. 1500, l'Altissimo), and Pucci's 'Reina
d'Oriente' (4 cantari, 194 octaves: about a quarter of the corpus and past the ~40,000-word cap).

One output line = one verse of the edition. Sections (page_id) = one cantare (poems in two or
four cantari are split by cantare, as in the edition). Every octave is checked to have exactly
eight verses, and the octave numbers ({{o|n|..}}) to run on consecutively (from 1, or from the
previous cantare where the edition numbers through; isolated wrong markers are listed in meta).

Revisions are pinned: each Wikisource page (index pages of the cantari and every 'Pagina:'
scan page) is taken at its last revision on or before CUTOFF, fetched by revision id.

Run: uv run python -I src/corpora/fetch_ita_verse.py
"""

from __future__ import annotations

import json
import sys
import urllib.parse
from pathlib import Path

import regex

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import OUT_BASE, download, normalise_lines, raw_dir, write_corpus  # noqa: E402

CODE = "ita_verse"
WIKI = "https://it.wikisource.org"
API = WIKI + "/w/api.php"
CUTOFF = "2026-12-03T00:00:00Z"
INDEX = "AA. VV. – Fiore di leggende, Cantari antichi, 1914 – BEIC 1818672.djvu"
PAGE = "Pagina:" + INDEX + "/{}"
BATCH = 50

# (page_id, Wikisource title of the cantare). Order = order of the edition.
SECTIONS = [
    ("Bel_Gherardino_1", "Il bel Gherardino/Cantare primo"),
    ("Bel_Gherardino_2", "Il bel Gherardino/Cantare secondo"),
    ("Pulzella_gaia_1", "Pulzella gaia/Cantare primo"),
    ("Pulzella_gaia_2", "Pulzella gaia/Cantare secondo"),
    ("Liombruno_1", "Liombruno/Cantare primo"),
    ("Liombruno_2", "Liombruno/Cantare secondo"),
    ("Donna_del_Vergiu", "La donna del Vergiù"),
    ("Gibello_1", "Gibello/Cantare primo"),
    ("Gibello_2", "Gibello/Cantare secondo"),
    ("Gismirante_1", "Gismirante/Cantare primo"),
    ("Gismirante_2", "Gismirante/Cantare secondo"),
    ("Bruto_di_Bretagna", "Bruto di Bretagna"),
    ("Madonna_Lionessa", "Madonna Lionessa"),
    ("Madonna_Elena", "Madonna Elena"),
]

PAGES_TAG = regex.compile(r'<pages\s+index="([^"]+)"\s+from="?(\d+)"?\s+to="?(\d+)"?\s*/>')
# octave marker {{o|n|o1}}; Pulzella gaia II p. 62-64 have '{{o|96 (100)|o1}}' = running number
# with the printed (wrong) number in parentheses -> the first number is used
OCT = regex.compile(r"^\{\{\s*o\s*\|\s*(\d+)\s*(\(\d+\))?\s*(?:\|[^{}]*)?\}\}$")
EC = regex.compile(r"\{\{\s*[Ee]c\s*\|[^{}|]*\|([^{}|]*)\}\}")
WLINK = regex.compile(r"\[\[[^\[\]|]*\|([^\[\]|]*)\]\]")
AUTH = regex.compile(r"\{\{\s*AutoreCitato\s*\|[^{}|]*\|([^{}|]*)\}\}")


def api_url(params: dict) -> str:
    return API + "?" + urllib.parse.urlencode(params)


def slug(title: str) -> str:
    return regex.sub(r"[^\w.-]+", "_", title).strip("_")


def pinned_revids(titles: list[str], rd: Path, tag: str,
                  raw_files: list[Path]) -> dict[str, int]:
    """Revision id of each title at CUTOFF. The current-revision listing is saved to raw/; a
    title edited after CUTOFF is resolved by a per-title query with rvstart=CUTOFF."""
    out: dict[str, int] = {}
    for b in range(0, len(titles), BATCH):
        chunk = titles[b:b + BATCH]
        url = api_url({"action": "query", "titles": "|".join(chunk), "prop": "revisions",
                       "rvprop": "ids|timestamp", "format": "json", "formatversion": "2"})
        f = download(url, rd / f"revlist_{tag}_{b // BATCH:02d}.json")
        raw_files.append(f)
        for p in json.loads(f.read_text(encoding="utf-8"))["query"]["pages"]:
            assert "revisions" in p, f"missing page {p['title']}"
            r = p["revisions"][0]
            if r["timestamp"] <= CUTOFF:
                out[p["title"]] = r["revid"]
                continue
            u2 = api_url({"action": "query", "titles": p["title"], "prop": "revisions",
                          "rvprop": "ids|timestamp", "rvlimit": "1", "rvstart": CUTOFF,
                          "rvdir": "older", "format": "json", "formatversion": "2"})
            f2 = download(u2, rd / f"revat_{slug(p['title'])}.json")
            raw_files.append(f2)
            out[p["title"]] = json.loads(f2.read_text(encoding="utf-8"))["query"]["pages"][0][
                "revisions"][0]["revid"]
    assert set(out) == set(titles), set(titles) ^ set(out)
    return out


def fetch_by_revid(revids: dict[str, int], rd: Path, tag: str,
                   raw_files: list[Path]) -> dict[str, dict]:
    """Download contents by revision id (batches of 50); return {title: revision}."""
    ids = sorted(revids.values())
    got: dict[str, dict] = {}
    for b in range(0, len(ids), BATCH):
        chunk = ids[b:b + BATCH]
        url = api_url({"action": "query", "revids": "|".join(map(str, chunk)),
                       "prop": "revisions", "rvprop": "ids|timestamp|user|content",
                       "rvslots": "main", "format": "json", "formatversion": "2"})
        f = download(url, rd / f"{tag}_rev{chunk[0]}-{chunk[-1]}.json")
        raw_files.append(f)
        for p in json.loads(f.read_text(encoding="utf-8"))["query"]["pages"]:
            for r in p["revisions"]:
                got[p["title"]] = r
    assert set(got) == set(revids) and all(got[t]["revid"] == revids[t] for t in revids)
    return got


def page_verses(wt: str, where: str, stats: dict) -> list[tuple[int | None, str]]:
    """Return [(octave number or None, verse)] of one scan page: lines inside <poem>, with the
    {{o|n|..}} octave markers turned into numbers attached to the following verse."""
    s = regex.sub(r"<noinclude>.*?</noinclude>", "", wt, flags=regex.S)
    out: list[tuple[int | None, str]] = []
    pending: int | None = None
    for body in regex.findall(r"<poem>(.*?)</poem>", s, flags=regex.S):
        for raw in body.split("\n"):
            ln = raw.strip()
            if not ln:
                continue
            m = OCT.match(ln)
            if m:
                assert pending is None, f"{where}: two octave markers in a row"
                pending = int(m.group(1))
                stats["octave_numbers_with_printed_variant"] += bool(m.group(2))
                continue
            ln = ln.lstrip(":").strip()
            # errata corrige {{ec|printed|corrected}}: take the edition's correction
            ln, k = EC.subn(lambda m: m.group(1), ln)
            stats["errata_applied"] += k
            # {{AutoreCitato|target|shown}}: wiki link to the author page, keep the shown text
            ln, k = AUTH.subn(lambda m: m.group(1), ln)
            stats["author_links_unwrapped"] += k
            ln, k = WLINK.subn(lambda m: m.group(1), ln)       # [[w:target|shown]]
            stats["wiki_links_unwrapped"] += k
            # OCR digit '1' for the elided article 'l (’1 libro, ’1 cavaliere): 2 cases
            ln, k = regex.subn(r"(?<=’)1(?=\s)", "l", ln)
            stats["ocr_1_for_l_fixed"] += k
            assert not regex.search(r"[{}<>\[\]|=\d]", ln), f"{where}: leftover markup {ln!r}"
            out.append((pending, ln))
            pending = None
    assert pending is None, f"{where}: octave marker without verse"
    return out


def main() -> None:
    rd = raw_dir(CODE)
    raw_files: list[Path] = []
    titles = [t for _, t in SECTIONS]
    sec_rev = fetch_by_revid(pinned_revids(titles, rd, "sections", raw_files), rd, "sections", raw_files)
    ranges = {}
    for pid, t in SECTIONS:
        tags = PAGES_TAG.findall(sec_rev[t]["slots"]["main"]["content"])
        assert len(tags) == 1 and tags[0][0] == INDEX, (t, tags)
        ranges[pid] = (int(tags[0][1]), int(tags[0][2]))
    all_pages = [PAGE.format(n) for pid, _ in SECTIONS
                 for n in range(ranges[pid][0], ranges[pid][1] + 1)]
    assert len(all_pages) == len(set(all_pages)), "overlapping page ranges"
    pg_rev = fetch_by_revid(pinned_revids(all_pages, rd, "pages", raw_files), rd, "pages", raw_files)

    quality: dict[str, int] = {}
    rows: list[tuple[str, str]] = []
    oct_counts = {}
    marker_typos: list[str] = []
    last_oct: dict[str, int] = {}
    stats = {"errata_applied": 0, "author_links_unwrapped": 0,
             "octave_numbers_with_printed_variant": 0, "wiki_links_unwrapped": 0,
             "ocr_1_for_l_fixed": 0}
    for pid, _ in SECTIONS:
        verses: list[tuple[int | None, str]] = []
        for n in range(ranges[pid][0], ranges[pid][1] + 1):
            wt = pg_rev[PAGE.format(n)]["slots"]["main"]["content"]
            q = regex.search(r'pagequality level="(\d)"', wt).group(1)
            quality[q] = quality.get(q, 0) + 1
            verses.extend(page_verses(wt, f"{pid} p.{n}", stats))
        # octave check: numbers run first, first+1, ... (first = 1, or the previous cantare of
        # the same poem + 1 where the edition numbers through), each octave has 8 verses
        assert verses and verses[0][0] is not None, f"{pid}: does not start with an octave"
        starts = [i for i, (o, _) in enumerate(verses) if o is not None]
        nums = [verses[i][0] for i in starts]
        first = nums[0]
        poem = pid.rsplit("_", 1)[0] if pid[-1].isdigit() else pid
        assert first == 1 or (pid[-1].isdigit() and int(pid[-1]) > 1
                              and first == last_oct.get(poem, -9) + 1), f"{pid}: starts at {first}"
        # a wrong marker is tolerated only as an isolated typo: both neighbours are right
        for k, n in enumerate(nums):
            want = first + k
            if n != want:
                ok_prev = k == 0 or nums[k - 1] == want - 1
                ok_next = k == len(nums) - 1 or nums[k + 1] == want + 1
                assert ok_prev and ok_next, f"{pid}: octave numbering drifts at {want}: {nums}"
                marker_typos.append(f"{pid}: octave {want} carries marker {{{{o|{n}}}}}")
        last_oct[poem] = first + len(nums) - 1
        bounds = starts + [len(verses)]
        bad = [(nums[k], bounds[k + 1] - bounds[k]) for k in range(len(starts))
               if bounds[k + 1] - bounds[k] != 8]
        assert not bad, f"{pid}: octaves without 8 verses: {bad}"
        oct_counts[pid] = len(nums)
        rows.extend((pid, v) for _, v in verses)
    assert quality.get("1", 0) == quality.get("2", 0) == 0, f"unproofread pages: {quality}"
    text = normalise_lines(v for _, v in rows)
    norm = text.splitlines()
    assert len(norm) == len(rows), "empty verse lines would shift the page mapping"
    rows = [(sec, ln) for (sec, _), ln in zip(rows, norm)]
    sections = list(dict.fromkeys(sec for sec, _ in rows))
    per = sorted(sum(1 for s, _ in rows if s == p) for p in sections)
    wpl = sorted(len(ln.split()) for _, ln in rows)
    dup = len(rows) - len({ln for _, ln in rows})
    print(f"pages by quality level: {quality}; octaves: {oct_counts}; {stats}")
    meta = {
        "language": "Italian (Old Florentine/Tuscan, 14th c.)",
        "title": "Cantari antichi in ottava rima (Fiore di leggende, ed. Levi 1914), selection: "
                 "Il bel Gherardino, Pulzella gaia, Liombruno, La donna del Vergiù, Gibello, "
                 "Gismirante, Bruto di Bretagna, Madonna Lionessa, Madonna Elena",
        "author": "anonymous Florentine cantastorie; Gismirante, Bruto di Bretagna and Madonna "
                  "Lionessa by Antonio Pucci (d. 1388)",
        "date_composed": "14th c. (Levi's Nota: Bel Gherardino c. 1340-50, Donna del Vergiù "
                         "first half 14th c., Pulzella gaia shortly after Gherardino, Gibello "
                         "before 1390, Liombruno and Madonna Elena end of 14th c., Pucci's "
                         "cantari before 1388)",
        "edition": "Ezio Levi (ed.), Fiore di leggende. Cantari antichi. Serie prima: Cantari "
                   "leggendari, Bari: Laterza 1914 (Scrittori d'Italia 59); Italian Wikisource "
                   f"transcription of the BEIC scan ('{INDEX}'), every page taken at its last "
                   f"revision on or before {CUTOFF} (revision ids in page_revisions)",
        "source_urls": [WIKI + "/wiki/" + urllib.parse.quote("Fiore di leggende, Cantari antichi"
                                                             .replace(" ", "_")),
                        WIKI + "/wiki/" + urllib.parse.quote(("Indice:" + INDEX)
                                                             .replace(" ", "_")),
                        API],
        "licence": "Text public domain (14th-c. poems; Levi's 1914 edition, editor d. 1941); "
                   "Wikisource transcription under CC BY-SA 4.0 (Wikimedia terms) -- attribute "
                   "it.wikisource contributors",
        "prose_or_verse": "verse (narrative cantari in ottava rima: hendecasyllables, rhyme "
                          "ABABABCC, octaves of 8 verses)",
        "line_unit": "one verse per output line, as set in the edition",
        "pages_file": f"data/corpora/{CODE}_pages.tsv",
        "page_id_meaning": "one cantare (canto) of the edition: '<poem>_<n>' for poems in "
                           "several cantari (e.g. 'Gibello_2'), '<poem>' for one-cantare poems",
        "page_count": len(sections),
        "line_count": len(rows),
        "lines_per_page_min_median_max": [per[0], per[len(per) // 2], per[-1]],
        "words_per_line_min_median_max": [wpl[0], wpl[len(wpl) // 2], wpl[-1]],
        "octaves_per_section": oct_counts,
        "duplicate_verse_lines": dup,
        "scan_page_quality_levels": {f"level {k}": v for k, v in sorted(quality.items())},
        "octave_marker_typos": marker_typos,
        "cleaning_stats": stats,
        "section_revisions": {t: sec_rev[t]["revid"] for _, t in SECTIONS},
        "page_revisions": {n.rsplit("/", 1)[1]: pg_rev[n]["revid"] for n in all_pages},
        "cleaning_steps": [
            "for each cantare page and each 'Pagina:' scan page, took the last revision on or "
            f"before {CUTOFF} (current-revision listings kept in raw/) and downloaded the "
            "contents by revision id (API, batches of 50)",
            "page ranges of each cantare read from its <pages index=... from=.. to=..> tag",
            "kept only lines inside <poem>...</poem>; dropped <noinclude> page headers "
            "(running heads, quality marks), headings outside the poem ({{Ct}}/{{ct}}: "
            "'CANTARE PRIMO', roman poem numbers, poem titles) and indentation templates",
            "octave-number templates {{o|n|o1}} removed (not text); used to check that each "
            "octave has exactly 8 verses and that the numbers run on consecutively (from 1, or "
            "from the previous cantare where the edition numbers through, as in Pulzella gaia); "
            "isolated wrong markers tolerated and listed in octave_marker_typos",
            "the leading ':' (first-verse indent of each octave) removed",
            "{{ec|printed|corrected}} errata: the corrected form taken (5 cases, all "
            "punctuation/dash); {{AutoreCitato|..|shown}} and [[w:..|shown]] links reduced to the "
            "shown text",
            "OCR '’1' for the elided article '’l' corrected (2 cases)",
            "NFC, whitespace collapsed; Levi's orthography kept (acute accents 'cittá', 'piú', "
            "'sí'; apostrophes ’ for elision; modern editorial punctuation, dashes and «» of the "
            "edition left in the line, the analysis strips non-letters)",
            "dropped as outside the brief: 'Istoria di tre giovani disperati e di tre fate' "
            "(15th c.), 'Cerbino' (c. 1500), 'Reina d'Oriente' (Pucci, 4 cantari, 194 octaves: "
            "would be about a quarter of the corpus and push it past the ~40,000-word cap; "
            "Pucci stays represented by three cantari)",
            f"page mapping written to data/corpora/{CODE}_pages.tsv and verified to have the "
            f"same line sequence as data/corpora/{CODE}.txt",
        ],
        "caveats": [
            "Critical edition with normalised Florentine spelling (Levi, Scrittori d'Italia), "
            "not a diplomatic transcription of the manuscripts; punctuation, capitals and "
            "accents are editorial (Laterza's acute-accent convention: 'cittá', 'piú')",
            "Wikisource proofreading level: the scan pages are partly validated (SAL 100%, "
            "level 4: Bel Gherardino, Pulzella gaia, Liombruno) and partly proofread once "
            "(SAL 75%, level 3: the other poems); level-0 pages are blank pages",
            "Rhyme: ottava rima ABABABCC -- verses 1/3/5, 2/4/6 and 7/8 of every octave share "
            "their endings, so adjacent lines differ in rhyme but lines two apart rhyme; the "
            "closing couplet (7/8) rhymes with the line directly above. This raises "
            "letter-level similarity to the line above at every 8th verse and to the line two "
            "above throughout",
            "Formulaic but no refrains: cantastorie formulas recur at fixed positions -- 9 of 14 "
            "cantari open with a prayer/invocation octave ('O Gesò Cristo, figliuol "
            "di Maria', 'O gloriosa, o vergine pulzella' (Vergiù) ~ 'O gloriosa Vergine "
            "pulcella' (Gibello), 'I’ prego Cristo, Padre onnipotente' (Gismirante I) ~ 'I’ "
            "priego Cristo padre onnipotente' (Bruto)); Pulzella gaia I and Madonna Elena open "
            "with an address to the audience ('Intendete me ora tutti quanti'); 9 of 14 "
            "cantari close with a "
            "'... al vostro onore/onor' line ('Questo cantare è detto al vostro onore' twice "
            "verbatim). Exact repeated verses: duplicate_verse_lines (8 verses occur twice); "
            "no stanza is duplicated. Strong line-initial anaphora of the narrative connective: "
            "about a quarter of all verses begin with 'e'/'E'/'ed'; 'messer' and 'che' are also "
            "frequent line openers. Direct speech is marked with '—' dashes (about 1,100), "
            "no speaker labels",
            "Uniform metre: hendecasyllables give a narrow words-per-line range (median 6, "
            "3-12), unlike prose corpora",
            "Elision apostrophes are mostly ’ (U+2019, about 2,600) but 31 straight ' and one "
            "‘ occur (transcribers' inconsistency); irrelevant once non-letters are stripped, "
            "but tokens split differently if apostrophes are treated as word breaks",
            "Several poets (anonymous + Antonio Pucci) over about 60 years, all Florentine "
            "popular verse; the selection and the Pucci share are the compiler's (Levi's 12 "
            "cantari), not a random sample",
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
