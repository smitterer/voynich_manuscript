"""Merge data/raw/corpora/*/meta.json into data/corpora/SOURCES.json.

Re-verifies sha256 of raw files and recounts words of the cleaned text.
Run: uv run python -I src/corpora/build_sources.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import OUT_BASE, RAW_BASE, ROOT, sha256, word_count  # noqa: E402


def main() -> None:
    entries = []
    for mp in sorted(RAW_BASE.glob("*/meta.json")):
        m = json.loads(mp.read_text(encoding="utf-8"))
        for rel, digest in m["raw_files"].items():
            actual = sha256(ROOT / rel)
            if actual != digest:
                raise SystemExit(f"sha256 mismatch: {rel}")
        txt = (ROOT / m["file"]).read_text(encoding="utf-8")
        wc = word_count(txt)
        if wc != m["word_count"]:
            raise SystemExit(f"word count mismatch for {m['code']}: {wc} vs {m['word_count']}")
        entries.append(m)
    out = {
        "description": "Natural-language comparison corpora for the Voynich baseline statistics "
                       "(Phase 3). Word count = whitespace tokens containing at least one letter.",
        "corpora": entries,
    }
    (OUT_BASE / "SOURCES.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n",
                                           encoding="utf-8")
    for m in entries:
        print(f"{m['code']:10s} {m['word_count']:>8d}  {m['title']}")


if __name__ == "__main__":
    main()
