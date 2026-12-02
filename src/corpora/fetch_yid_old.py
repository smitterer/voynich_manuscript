"""OLD (early Western) YIDDISH in Hebrew script, from the only openly licensed machine-readable
early-Yiddish texts found (Yiddish Wikisource, transcriptions taken from Jerold C. Frakes'
anthology 'Early Yiddish Texts 1100-1750', Oxford 2004 -- 'עלטערע יידישע טעקסטן'):

  1. Chad Gadya, Yiddish version from a 15th-c. manuscript (earliest known Chad Gadya MS)
     -- prose-like stanzas; only the Yiddish rendering is kept, the Aramaic source lines are not.
  2. 'Ayn sheyn purim shpil' (Purim play), manuscript written 1697 in Altdorf near Nuremberg
     (Franconia) -- rhymed verse, one verse per line.

Revisions are pinned (each page has a single revision). Vowel points / rafe are stripped.

Run: uv run python -I src/corpora/fetch_yid_old.py
"""

from __future__ import annotations

import html
import sys
import unicodedata
import urllib.parse
from pathlib import Path

import regex

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import download, normalise_lines, raw_dir, write_corpus  # noqa: E402

CODE = "yid_old"
WIKI = "https://yi.wikisource.org"
TEXTS = [
    # (key, page title, pinned revision id)
    ("chad_gadya", "חד גדיא כתב־יד פון 15טן י״ה", 18823),
    ("purim_shpil", "איין שיין פורי׳ שפיל", 18833),
]

POINTS = regex.compile(r"[֑-ׇֽֿׁׂׅׄ]")  # niqqud, rafe, accents
BOLD = regex.compile(r"'''.*?'''")
VERSNO = regex.compile(r"\{\{שורה\|(\d+)\}\}\s*")


def raw_url(title: str, oldid: int) -> str:
    return (f"{WIKI}/w/index.php?title={urllib.parse.quote(title.replace(' ', '_'))}"
            f"&oldid={oldid}&action=raw")


def strip_points(s: str) -> tuple[str, int]:
    n = len(POINTS.findall(s))
    return POINTS.sub("", s), n


def chad_gadya(wt: str) -> tuple[list[str], dict]:
    """Keep the non-bold paragraphs (Yiddish); bold paragraphs are the Aramaic text being
    translated; drop the editorial header, title template, closing Hebrew formula, categories."""
    out, stats = [], {"aramaic_lines_dropped": 0, "closing_hebrew_dropped": []}
    for para in regex.split(r"\n\s*\n", wt):
        p = para.strip()
        if not p or p.startswith(("<small>", "{{", "[[")):
            continue
        if p.startswith("'''"):
            stats["aramaic_lines_dropped"] += 1
            continue
        if p in ("חסל סידור פסח", "כהלכתו"):        # Hebrew closing formula of the Haggadah
            stats["closing_hebrew_dropped"].append(p)
            continue
        assert p.startswith("דא קאם"), p
        p = regex.sub(r"<([^<>]*)>", r"\1", p)      # editor's supplied letters <..>: keep letters
        out.append(p)
    assert len(out) == 10 and stats["aramaic_lines_dropped"] == 10, (len(out), stats)
    return out, stats


def purim_shpil(wt: str) -> tuple[list[str], dict]:
    """Keep the verse lines ('::' lines) after the play title; drop the Hebrew title page /
    colophon / prose preface, bold speaker labels and bold Hebrew stage directions,
    verse-number templates."""
    stats = {"verse_lines": 0, "direction_only_lines": 0, "marker_mismatches": [],
             "scribal_reference_dropped": 0}
    start = wt.index("{{קעפל|איין שיין פורי׳ שפיל")
    body = wt[start:]
    out = []
    count = 0
    for ln in body.split("\n"):
        s = ln.strip()
        if not s or s.startswith(("{{קעפל", "[[")):
            continue
        assert s.startswith("::"), s
        s = s[2:]
        count += 1
        m = VERSNO.search(s)
        if m and int(m.group(1)) != count:
            stats["marker_mismatches"].append((int(m.group(1)), count))
        s = VERSNO.sub("", s)
        s = html.unescape(s)
        if s.startswith("עיין לעיל דף ה׳"):           # scribe's cross-reference 'see above, p. 5'
            s = s.replace("עיין לעיל דף ה׳", "", 1)
            stats["scribal_reference_dropped"] += 1
        s = BOLD.sub(" ", s)                          # speaker names / Hebrew stage directions
        s = s.replace("<<", "").replace(">>", "")
        assert "'''" not in s and "{{" not in s and "<" not in s and "[" not in s, ln
        s = regex.sub(r"\s+", " ", s).strip()
        if not regex.search(r"\p{L}", s):
            stats["direction_only_lines"] += 1
            continue
        out.append(s)
    stats["verse_lines"] = len(out)
    stats["source_lines"] = count
    return out, stats


def main() -> None:
    rd = raw_dir(CODE)
    raw_files, lines, info = [], [], {}
    removed_points = 0
    for key, title, oldid in TEXTS:
        f = download(raw_url(title, oldid), rd / f"{key}.oldid{oldid}.wikitext")
        raw_files.append(f)
        wt = f.read_text(encoding="utf-8")
        part, stats = chad_gadya(wt) if key == "chad_gadya" else purim_shpil(wt)
        pts = 0
        clean = []
        for ln in part:
            ln, n = strip_points(ln)
            pts += n
            clean.append(ln)
        removed_points += pts
        stats["vowel_points_removed"] = pts
        info[key] = stats
        lines.extend(clean)
    text = normalise_lines(lines)
    assert not POINTS.search(text)

    meta = {
        "language": "Old/early Western Yiddish (Judeo-German) in Hebrew script, unvocalised",
        "title": "Chad Gadya (Yiddish version, 15th-c. manuscript) + Ayn sheyn purim shpil "
                 "(Purim play, manuscript of 1697)",
        "author": "anonymous (both)",
        "date_composed": "Chad Gadya: 15th-c. manuscript; Purim play: manuscript dated 1697 "
                         "(5457), written at Altdorf near Nuremberg",
        "edition": "Yiddish Wikisource pages, each transcribed from Jerold C. Frakes (ed.), "
                   "Early Yiddish Texts 1100-1750 (Oxford University Press 2004) "
                   "('רעדאַקציע פון דזשעראָלד פרייקס׳ן'); revisions "
                   + ", ".join(f"{t} = oldid {o}" for _, t, o in TEXTS),
        "source_urls": [raw_url(t, o) for _, t, o in TEXTS]
                       + [f"{WIKI}/w/index.php?oldid={o}" for _, _, o in TEXTS],
        "licence": "Underlying texts public domain (15th c.; 1697). Wikisource pages under "
                   "CC BY-SA 4.0 (Wikimedia terms) -- attribute yi.wikisource contributor "
                   "(Alephreish, 2014). NB: the transcriptions follow Frakes' 2004 edition; "
                   "Wikisource hosts them as public-domain texts, but the edition itself is a "
                   "copyrighted publication -- research use only.",
        "prose_or_verse": "mostly VERSE: the Purim play (rhymed couplets, ~95 % of the words); "
                          "the Chad Gadya part is cumulative prose-like stanzas",
        "niqqud": "The source has sporadic vowel points (patah, qamats, segol, tsere, dagesh, "
                  "shuruk dot) and frequent rafe over פֿ/בֿ/כֿ as in the early prints/MSS; all "
                  f"were stripped ({removed_points} marks removed). Geresh ׳, gershayim ״ and "
                  "maqaf ־ are kept.",
        "part_stats": info,
        "cleaning_steps": [
            "downloaded raw wikitext of the two pinned revisions (action=raw&oldid)",
            "Chad Gadya: kept the 10 Yiddish stanzas (plain paragraphs, one per line); dropped "
            "the 10 bold Aramaic source stanzas, the editorial header (<small>), the title "
            "template and the Hebrew closing formula 'חסל סידור פסח / כהלכתו'; editor's "
            "angle-bracket supplements '<..>' unbracketed (letters kept)",
            "Purim play: dropped everything before the play's title template (Hebrew title "
            "page, Hebrew colophon with date and scribe, Hebrew prose preface); kept the "
            "'::' verse lines, one verse per output line",
            "removed verse-number templates {{שורה|n}}, bold speaker labels ('''המן''', "
            "'''<<סופר>>''') and bold Hebrew stage directions; lines left without letters "
            "(pure stage directions) dropped; one scribal cross-reference 'עיין לעיל דף ה׳' "
            "removed",
            "stripped vowel points, rafe and cantillation marks (U+0591-05BD, 05BF, 05C1-05C2, "
            "05C4-05C5, 05C7)",
            "virgules '/' and other punctuation of the edition kept; NFC; whitespace collapsed",
        ],
        "caveats": [
            "FAR from 1400-1450 for most of the text: the bulk (Purim play) is from 1697; only "
            "the short Chad Gadya (~0.5k words) is 15th c. No openly licensed machine-readable "
            "Hebrew-script text of Dukus Horant (1382), Bovo-Bukh (1507/1541), Shmuel-Bukh or "
            "Mayse-Bukh (1602) was found (checked yi/he Wikisource, Sefaria, archive.org, "
            "GitHub, Zenodo); Sefaria's Tze'enah u-Re'enah 'Hanau 1622' version covers only "
            "Esther ch. 1 (~1.8k words); the Bibliotheca Augustana Dukus Horant is a "
            "non-reversible Latin-letter transliteration",
            "verse (rhymed, with dialogue), not prose; Franconian (southern Germany) Western "
            "Yiddish",
            "the Purim play contains Hebrew/Aramaic words and phrases spoken by the characters "
            "(e.g. 'אמן', blessings); only the bold Hebrew stage directions were removed",
            "verse-number markers {{שורה|n}} agree with the running count of source lines up "
            "to 1035; from 1040 on every marker is one lower (a verse seems split over two "
            "source lines near line 1037-1038; part_stats.marker_mismatches lists them); the "
            "output keeps the source line division",
            "transcription depends on Frakes' edition as copied to Wikisource (not checked "
            "against the manuscripts)",
        ],
    }
    write_corpus(CODE, text, meta, raw_files)


if __name__ == "__main__":
    main()
