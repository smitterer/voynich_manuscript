"""Arabic comparison corpus: Ibn al-Baytar, al-Jami' li-mufradat al-adwiya wa-l-aghdhiya.

13th-century (d. 646 AH / 1248 CE) alphabetical pharmacopoeia of simple drugs and foods
(plants, minerals, animal products) -- topically the closest available Arabic text to the
Voynich herbal section. Source: OpenITI corpus (cleaned primary version, JK009278 =
al-Jami' al-Kabir digitisation of the Dar al-Kutub al-'Ilmiyya edition, Beirut 2001).

Kept: introduction + letters alif .. (first letters of the alphabet) up to the first letter
boundary at which the cleaned text reaches TARGET words.

Run: uv run python -I src/corpora/fetch_ara.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import regex  # noqa: E402

from common import download, normalise_lines, raw_dir, word_count, write_corpus  # noqa: E402

CODE = "ara"
COMMIT = "1adcbe3b330ff3ef12befa264e3b0403655558e4"
FNAME = "0646IbnBaytarAndalusi.JamicLiMufradat.JK009278-ara1"
URL = ("https://raw.githubusercontent.com/OpenITI/0650AH/" + COMMIT +
       "/data/0646IbnBaytarAndalusi/0646IbnBaytarAndalusi.JamicLiMufradat/" + FNAME)
TARGET = 70_000  # stop at the first letter-section boundary at or after this many words

TASHKIL = regex.compile(r"[ً-ٰٟـۖ-ۭ]")
PAGE = regex.compile(r"\bPageV\d+P\d+\b")
MILESTONE = regex.compile(r"\bms\d+\b")
LETTER_HEAD = regex.compile(r"^# \| 1 \( (.+?) \) 1\s*$")
ENTRY_HEAD = regex.compile(r"^# \| 2 \( (.+?) \) 2(.*)$")


def clean(raw: str) -> tuple[str, list[str]]:
    body = raw.split("#META#Header#End#", 1)[1]
    sections: list[tuple[str, list[str]]] = []  # (letter heading, paragraphs)
    para: list[str] = []

    def flush():
        if para and sections:
            sections[-1][1].append(" ".join(para))
        para.clear()

    for ln in body.splitlines():
        ln = ln.rstrip()
        if not ln.strip() or ln.strip() == "#":
            continue
        m = LETTER_HEAD.match(ln)
        if m:
            flush()
            sections.append((m.group(1), []))
            continue
        m = ENTRY_HEAD.match(ln)
        if m:  # entry heading -> lemma at start of a new paragraph ("lemma : ..."), as in alif
            flush()
            para.append(m.group(1) + m.group(2))
            continue
        if ln.startswith("~~"):
            para.append(ln[2:])
        elif ln.startswith("# "):
            flush()
            para.append(ln[2:])
        else:
            para.append(ln)
    flush()

    kept_lines: list[str] = []
    kept_letters: list[str] = []
    total = 0
    for head, paras in sections:
        lines = []
        for p in paras:
            p = PAGE.sub(" ", p)
            p = MILESTONE.sub(" ", p)
            p = TASHKIL.sub("", p)
            # '|' marks paragraph breaks inside an OpenITI paragraph
            for piece in p.split("|"):
                piece = regex.sub(r"\s+", " ", piece).strip()
                if piece and regex.search(r"\p{L}", piece):
                    lines.append(piece)
        kept_lines.extend(lines)
        kept_letters.append(head)
        total += word_count("\n".join(lines))
        if total >= TARGET:
            break
    return normalise_lines(kept_lines), kept_letters


def main() -> None:
    rd = raw_dir(CODE)
    raw_path = download(URL, rd / (FNAME + ".txt"))
    raw = raw_path.read_text(encoding="utf-8")
    text, letters = clean(raw)
    # sanity: no Latin letters / markup left
    leftovers = regex.findall(r"[A-Za-z#~|]+", text)
    if leftovers:
        raise SystemExit(f"markup left: {leftovers[:20]}")
    meta = {
        "language": "Arabic (Classical)",
        "title": "al-Jāmiʿ li-mufradāt al-adwiya wa-l-aghdhiya (Compendium of Simple Drugs and Foods), "
                 "introduction + sections: " + ", ".join(letters),
        "author": "Ibn al-Bayṭār (ʿAbd Allāh ibn Aḥmad al-Mālaqī, d. 646 AH / 1248 CE)",
        "date_composed": "c. 1240s CE (before 1248)",
        "edition": "OpenITI corpus, 0650AH repo, version 0646IbnBaytarAndalusi.JamicLiMufradat."
                   "JK009278-ara1 (cleaned primary version: paratext removed by OpenITI 2023); "
                   "digitised from al-Jāmiʿ al-Kabīr, based on Dār al-Kutub al-ʿIlmiyya, Beirut 2001; "
                   f"git commit {COMMIT}",
        "source_urls": [URL, "https://zenodo.org/records/18613982"],
        "licence": "Underlying 13th-c. text public domain; OpenITI digital corpus released under "
                   "CC BY-NC-SA 4.0 (Zenodo record 18613982) -- research use, attribute OpenITI.",
        "prose_or_verse": "prose",
        "cleaning_steps": [
            "dropped OpenITI #META header",
            "joined '~~' continuation lines into paragraphs; '#' starts a paragraph; '|' split into separate lines",
            "removed page markers PageV..P... and milestone markers ms####",
            "dropped letter-section headings '( حرف ... )'; entry headings '( lemma : )' kept as the lemma "
            "at the start of the entry paragraph (as the alif section already has inline lemmas)",
            "stripped tashkil/diacritics U+064B-U+065F, U+0670, tatweel U+0640, Quranic marks U+06D6-U+06ED",
            f"kept introduction + letter sections in order until >= {TARGET} words (clean letter boundary)",
            "NFC, whitespace collapsed",
        ],
        "caveats": [
            "Modern printed edition (2001) via an online library digitisation; orthography and punctuation "
            "are the modern editor's (punctuation tokenised with spaces, e.g. ' ، ', ' . ', ' : ')",
            "Pharmacological compilation: long verbatim quotations of Dioscorides and Galen (Arabic "
            "translations, 9th c.) and other authorities with attribution formulas "
            "('ديسقوريدوس في المقالة الأولى :') -- vocabulary heavy in plant/drug names, many loanwords",
            "Truncated: only the first letter sections of an alphabetical work (whole work ~365k words)",
            "Digitisation not collated against manuscripts; occasional OCR/typing errors possible",
        ],
    }
    write_corpus(CODE, text, meta, [raw_path])


if __name__ == "__main__":
    main()
