"""Page mapping for lat_abbr (needed for H-073): re-reads the local raw ALTO files in the same
order and with the same normalisation as fetch_lat_abbr.py and writes
data/corpora/lat_abbr_pages.tsv (page_id <TAB> line). Verifies that the concatenated lines are
identical to data/corpora/lat_abbr.txt.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import normalise_lines, raw_dir  # noqa: E402
from fetch_lat_abbr import CODE, FOLDERS, alto_lines  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def main():
    rd = raw_dir(CODE)
    rows = []
    for folder in FOLDERS:
        for p in sorted((rd / folder).glob("*.chocomufin.xml")):
            for ln in [x for x in normalise_lines(alto_lines(p)).splitlines() if x]:
                rows.append((f"{folder}/{p.stem}", ln))
    ref = (ROOT / "data/corpora/lat_abbr.txt").read_text(encoding="utf-8").splitlines()
    assert [r[1] for r in rows] == ref, "line sequence differs from lat_abbr.txt"
    (ROOT / "data/corpora/lat_abbr_pages.tsv").write_text(
        "".join(f"{a}\t{b}\n" for a, b in rows), encoding="utf-8")
    print(len(rows), "lines,", len({a for a, _ in rows}), "pages; identical to lat_abbr.txt")


if __name__ == "__main__":
    main()
