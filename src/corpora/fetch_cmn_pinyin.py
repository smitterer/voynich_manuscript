"""Mandarin in pinyin with tone digit (H-180): Sanguo yanyi chapters 1-6 (zh.wikisource, revision
ids recorded), every Chinese character -> one pinyin syllable = one written word (pypinyin,
TONE3, neutral tone = 5). One paragraph per line.

Run: uv run --with pypinyin python -I src/corpora/fetch_cmn_pinyin.py
"""

from __future__ import annotations

import json
import sys
import urllib.parse
from pathlib import Path

import regex
from pypinyin import Style, lazy_pinyin

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import download, normalise_lines, raw_dir, write_corpus  # noqa: E402

CODE = "cmn_pinyin"
API = ("https://zh.wikisource.org/w/api.php?action=query&titles={}&prop=revisions"
       "&rvprop=ids%7Ccontent&rvslots=main&format=json&formatversion=2")
HAN = regex.compile(r"\p{Han}+")


def main() -> None:
    rd = raw_dir(CODE)
    raws, revs, lines = [], {}, []
    for ch in range(1, 7):
        title = f"三國演義/第{ch:03d}回"
        f = download(API.format(urllib.parse.quote(title)), rd / f"sanguo_{ch:03d}.json")
        raws.append(f)
        rev = json.loads(f.read_text(encoding="utf-8"))["query"]["pages"][0]["revisions"][0]
        revs[title] = rev["revid"]
        for par in rev["slots"]["main"]["content"].splitlines():
            if par.startswith("{{Novel") or par.startswith("[[") or par.startswith("{{footer"):
                continue
            han = "".join(HAN.findall(par))
            if han:
                lines.append(" ".join(lazy_pinyin(han, style=Style.TONE3, neutral_tone_with_five=True)))
    text = normalise_lines(lines)
    meta = {
        "language": "Mandarin Chinese (early vernacular/classical mix), pinyin with tone digit",
        "title": "Sanguo yanyi (Romance of the Three Kingdoms), chapters 1-6",
        "author": "Luo Guanzhong (attributed), 14th c.; Mao Zonggang recension, 17th c.",
        "date_composed": "14th c. (text as transmitted in the 17th-c. recension)",
        "edition": "Chinese Wikisource, pages 三國演義/第001回..第006回, revisions " + json.dumps(revs, ensure_ascii=False),
        "source_urls": [API.format(urllib.parse.quote(t)) for t in revs],
        "licence": "Text public domain; Wikisource transcription CC BY-SA 4.0",
        "prose_or_verse": "prose (with a few inserted poems)",
        "cleaning_steps": [
            "wikitext via API; header template and link lines dropped",
            "only Han characters kept (punctuation, templates markup, Latin removed)",
            "every character -> pinyin syllable with tone digit (pypinyin lazy_pinyin, TONE3, "
            "neutral tone 5); one syllable = one word; one source paragraph per line",
        ],
        "caveats": [
            "modern Mandarin readings for a 14th/17th-c. text; polyphonic characters resolved by "
            "pypinyin's dictionary, errors possible",
            "mechanism comparison only (monosyllabic language in phonetic script)",
            "prose: no natural line unit, analysed on pseudo-lines only",
        ],
    }
    write_corpus(CODE, text, meta, raws)


if __name__ == "__main__":
    main()
