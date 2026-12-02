"""Hebrew comparison corpus: Maimonides, Mishneh Torah (selected hilkhot), unvocalised.

Medieval Hebrew legal/philosophical prose (completed c. 1178-1180). Selection:
  - Sefer ha-Madda` (all five hilkhot; incl. Hilkhot De`ot ch. 4 = dietetics/medicine,
    Yesodei ha-Torah ch. 3-4 = cosmology, spheres, elements)
  - Hilkhot Qiddush ha-Hodesh (calendar and lunar/solar astronomy)
  - Hilkhot Ma'akhalot Asurot (animals, birds, fish, insects; food rules)
Source: Sefaria API, version "Wikisource Mishneh Torah" (Hebrew Wikisource edition, CC-BY-SA).

Run: uv run python -I src/corpora/fetch_heb.py
"""

from __future__ import annotations

import json
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import regex  # noqa: E402

from common import download, normalise_lines, raw_dir, write_corpus  # noqa: E402

CODE = "heb"
VERSION = "Wikisource Mishneh Torah"
BOOKS = [
    "Mishneh Torah, Foundations of the Torah",
    "Mishneh Torah, Human Dispositions",
    "Mishneh Torah, Torah Study",
    "Mishneh Torah, Foreign Worship and Customs of the Nations",
    "Mishneh Torah, Repentance",
    "Mishneh Torah, Sanctification of the New Month",
    "Mishneh Torah, Forbidden Foods",
]

NIQQUD = regex.compile(r"[֑-ֽֿ-ׇ]")  # cantillation + vowel points, not maqaf
MAQAF = "־"
ENUM = regex.compile(r"\((?:[א-ת]{1,3}['\"׳״]?)\)\s*")  # list numbers (א) (יב)
TAG = regex.compile(r"<[^>]+>")


def url_for(book: str) -> str:
    ref = urllib.parse.quote(book.replace(" ", "_"), safe=",_")
    ver = urllib.parse.quote("hebrew|" + VERSION, safe="|")
    return f"https://www.sefaria.org/api/v3/texts/{ref}?version={ver}"


def clean_para(p: str) -> str:
    p = TAG.sub(" ", p)
    p = regex.sub(r"&[a-z]+;|&#\d+;", " ", p)
    p = NIQQUD.sub("", p)
    p = p.replace(MAQAF, " ")
    p = ENUM.sub("", p)
    p = p.replace("[", "").replace("]", "").replace("(", "").replace(")", "")
    p = p.replace("*", " ")  # wiki note markers
    p = regex.sub(r"([.:,;?!])(?=[\u05D0-\u05EA])", r"\1 ", p)  # "הן:לעולם" -> "הן: לעולם"
    return p


def main() -> None:
    rd = raw_dir(CODE)
    raw_files, lines, sources, versions = [], [], [], set()
    for book in BOOKS:
        url = url_for(book)
        fn = book.replace("Mishneh Torah, ", "MT_").replace(" ", "_") + ".json"
        path = download(url, rd / fn, pause=1.0)
        raw_files.append(path)
        sources.append(url)
        d = json.loads(path.read_text(encoding="utf-8"))
        v = d["versions"][0]
        if v["versionTitle"] != VERSION or v.get("language") != "he":
            raise SystemExit(f"unexpected version for {book}: {v['versionTitle']}")
        versions.add((v["versionTitle"], v.get("license"), v.get("versionSource")))
        for chapter in v["text"]:
            for para in chapter:
                if isinstance(para, list):
                    raise SystemExit(f"unexpected nesting in {book}")
                lines.append(clean_para(para))
    text = normalise_lines(lines)
    bad = regex.findall(r"[A-Za-z<>&֑-ֽֿ-ׇ]", text)
    if bad:
        raise SystemExit(f"leftover markup/points: {bad[:20]}")
    vt = VERSION
    lics = sorted({lic for _, lic, _ in versions})
    if len(lics) != 1:
        raise SystemExit(f"mixed licences: {lics}")
    lic = lics[0]
    vsrcs = sorted({src for _, _, src in versions if src})
    meta = {
        "language": "Hebrew (medieval rabbinic/Mishnaic-style prose)",
        "title": "Mishneh Torah: Sefer ha-Madda` (Yesodei ha-Torah, De`ot, Talmud Torah, `Avodah Zarah, "
                 "Teshuvah), Hilkhot Qiddush ha-Hodesh, Hilkhot Ma'akhalot Asurot",
        "author": "Moses Maimonides (Moshe ben Maimon, 1138-1204)",
        "date_composed": "c. 1170-1180 CE (completed c. 1178/80)",
        "edition": f"Sefaria API v3, versionTitle '{vt}' (Hebrew Wikisource edition of the Mishneh Torah), "
                   "versionSource(s) " + "; ".join(vsrcs),
        "source_urls": sources,
        "licence": f"Text public domain (12th c.); digital edition '{vt}' licensed {lic} per Sefaria.",
        "prose_or_verse": "prose",
        "cleaning_steps": [
            "took version text from Sefaria JSON (chapters -> halakhot), one halakha per line, books in order",
            "stripped HTML tags/entities (none present at retrieval)",
            "removed cantillation and vowel points U+0591-U+05BD, U+05BF-U+05C7 (none present: "
            "the edition is unvocalised); maqaf U+05BE replaced by a space (none present)",
            "removed parenthesised list enumerators like (א) (ב) in Ma'akhalot Asurot",
            "removed bracket characters [ ] ( ) but kept the enclosed words (editorial insertions/variants)",
            "removed '*' (wiki note markers, ~20)",
            "inserted a space after . : , ; ? ! when directly followed by a Hebrew letter (e.g. 'הן:לעולם')",
            "NFC, whitespace collapsed",
        ],
        "caveats": [
            "Unvocalised modern digital edition (Hebrew Wikisource, community-edited); punctuation "
            "(periods, colons) and some spelling are editorial, abbreviations use ASCII \" and ' "
            "(gershayim/geresh) e.g. ה\"ז, כ\"ד",
            "Qiddush ha-Hodesh contains many numbers written with Hebrew letters (astronomical tables in "
            "running text) -- inflates short 'words'",
            "Legal-philosophical register; Hebrew prefixes (ו, ה, ב, ל, מ, ש, כ) are written attached, "
            "so word counts are not comparable 1:1 with European languages",
        ],
    }
    write_corpus(CODE, text, meta, raw_files)


if __name__ == "__main__":
    main()
