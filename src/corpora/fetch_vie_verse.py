"""Vietnamese verse in Latin script (H-180, registered 2cb46f0+): Nguyen Du, Truyen Kieu
(3254 luc-bat verses), Vietnamese Wikisource, revision pinned. One verse per line.
No sections in the source: pages = blocks of 30 lines (data/corpora/vie_verse_pages.tsv).

Run: uv run python -I src/corpora/fetch_vie_verse.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import regex

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import OUT_BASE, download, normalise_lines, raw_dir, write_corpus  # noqa: E402

CODE = "vie_verse"
OLDID = 206607
URL = f"https://vi.wikisource.org/w/index.php?title=Truy%E1%BB%87n_Ki%E1%BB%81u&oldid={OLDID}&action=raw"


def main() -> None:
    rd = raw_dir(CODE)
    src = download(URL, rd / f"Truyen_Kieu.oldid{OLDID}.wikitext")
    wt = src.read_text(encoding="utf-8")
    body = wt[wt.index("<poem>") + 6: wt.rindex("</poem>")]
    lines = []
    for ln in body.splitlines():
        ln = regex.sub(r"\{\{[^{}]*\}\}", "", ln)
        ln = regex.sub(r"<[^>]*>", "", ln).strip()
        if ln:
            assert "{" not in ln and "[" not in ln, ln
            lines.append(ln)
    text = normalise_lines(lines)
    norm = text.splitlines()
    assert 3200 <= len(norm) <= 3300, len(norm)
    rows = [(f"block_{i // 30 + 1:03d}", ln) for i, ln in enumerate(norm)]
    meta = {
        "language": "Vietnamese (quoc ngu Latin script), monosyllabic words with tone marks",
        "title": "Truyen Kieu (Doan truong tan thanh), complete",
        "author": "Nguyen Du (1766-1820)",
        "date_composed": "c. 1805-1820 (original in chu Nom; quoc ngu transcription modern)",
        "edition": f"Vietnamese Wikisource page 'Truyện Kiều', revision {OLDID} (quality 75%)",
        "source_urls": [URL],
        "licence": "Text public domain; Wikisource transcription CC BY-SA 4.0",
        "prose_or_verse": "verse (luc bat: alternating 6- and 8-syllable lines)",
        "line_unit": "one verse per output line",
        "pages_file": f"data/corpora/{CODE}_pages.tsv",
        "page_id_meaning": "no sections in the source: consecutive blocks of 30 verses",
        "page_count": len({p for p, _ in rows}),
        "line_count": len(rows),
        "cleaning_steps": [
            "raw wikitext of a pinned revision; text between <poem> and </poem>",
            "verse-number templates {{số|n}} and any other templates/tags removed",
            "NFC, whitespace collapsed; punctuation kept (dropped by synth.normalise_word)",
        ],
        "caveats": [
            "early 19th-c. text in a modern romanisation; mechanism comparison only "
            "(monosyllabic language in phonetic script), no claim about the origin of MS 408",
            "every written word is one syllable; tone and vowel quality are diacritics "
            "(analysed both precomposed and decomposed)",
            "even metre (6/8 syllables per line)",
        ],
    }
    write_corpus(CODE, text, meta, [src])
    tsv = OUT_BASE / f"{CODE}_pages.tsv"
    tsv.write_text("".join(f"{a}\t{b}\n" for a, b in rows), encoding="utf-8")
    print(len(rows), "lines")


if __name__ == "__main__":
    main()
