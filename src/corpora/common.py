"""Shared helpers for the comparison-corpus fetchers (src/corpora/fetch_<lang>.py).

Conventions
-----------
- Raw downloads:   data/raw/corpora/<code>/raw/<file>   (unchanged bytes, never executed)
- Cleaned text:    data/corpora/<code>.txt             (UTF-8, NFC, one paragraph/verse per line)
- Per-corpus meta: data/raw/corpora/<code>/meta.json    (merged into data/corpora/SOURCES.json
                                                         by src/corpora/build_sources.py)
- Word count:      whitespace tokens that contain at least one letter (\\p{L}).

Run fetchers with:  uv run python -I src/corpora/fetch_<code>.py
(-I means the script directory is not on sys.path, so fetchers add it themselves.)
"""

from __future__ import annotations

import hashlib
import json
import time
import unicodedata
import urllib.request
from pathlib import Path

import regex

ROOT = Path(__file__).resolve().parents[2]
RAW_BASE = ROOT / "data" / "raw" / "corpora"
OUT_BASE = ROOT / "data" / "corpora"
RETRIEVED = "2026-12-02"
UA = "corpus-fetch/0.1 (research; python-urllib)"

_WORD = regex.compile(r"\p{L}")


def raw_dir(code: str) -> Path:
    d = RAW_BASE / code / "raw"
    d.mkdir(parents=True, exist_ok=True)
    return d


def download(url: str, dest: Path, *, force: bool = False, pause: float = 0.5,
             headers: dict | None = None) -> Path:
    """Download url to dest unless it already exists (raw files are kept unchanged)."""
    if dest.exists() and dest.stat().st_size > 0 and not force:
        return dest
    h = {"User-Agent": UA}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            break
        except Exception:  # noqa: BLE001
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    time.sleep(pause)
    return dest


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def word_count(text: str) -> int:
    return sum(1 for t in text.split() if _WORD.search(t))


def normalise_lines(lines) -> str:
    """NFC, collapse internal whitespace, drop empty lines."""
    out = []
    for ln in lines:
        ln = unicodedata.normalize("NFC", ln)
        ln = regex.sub(r"[ \t    ]+", " ", ln).strip()
        if ln:
            out.append(ln)
    return "\n".join(out) + "\n"


def write_corpus(code: str, text: str, meta: dict, raw_files: list[Path]) -> dict:
    """Write data/corpora/<code>.txt and data/raw/corpora/<code>/meta.json.

    meta must contain: language, title, author, date_composed, edition, source_urls,
    licence, prose_or_verse, cleaning_steps (list), caveats (list).
    sha256 of raw files, word count and retrieval date are filled in here.
    """
    OUT_BASE.mkdir(parents=True, exist_ok=True)
    out = OUT_BASE / f"{code}.txt"
    out.write_text(text, encoding="utf-8")
    m = dict(meta)
    m["code"] = code
    m["file"] = f"data/corpora/{code}.txt"
    m["retrieved"] = RETRIEVED
    m["raw_files"] = {str(p.relative_to(ROOT)): sha256(p) for p in sorted(raw_files)}
    m["clean_sha256"] = sha256(out)
    m["word_count"] = word_count(text)
    m["char_count"] = len(text)
    mp = RAW_BASE / code / "meta.json"
    mp.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{code}: {m['word_count']} words -> {out}")
    print(text[:200])
    return m
