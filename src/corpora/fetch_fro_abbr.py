"""Old French WITH scribal abbreviations: graphematic HTR ground truth from CREMMA Medieval
(HTR-United/cremma-medieval, CC BY 4.0), MUFI-encoded (chocomufin-normalised ALTO).

Only ONE manuscript is used: Paris, BnF, fr. 412 (13th c.), Wauchier de Denain,
"Li Seint Confessor" (prose hagiography), 66 consecutive page images transcribed by
A. Pinche. The other CREMMA folders are verse (Otinel, Image du monde, bestiary, Manuscrit
du Roi), small samples, or not continuous.

Lines are kept in page/reading order, one manuscript line per output line, main text zone
only. Zone/line filtering uses the same constants as lat_abbr (KEEP_BLOCKS, SKIP_LINES in
fetch_lat_abbr.py), but the MainZone blocks (= the two columns) are ordered left to right by
HPOS: in 17 of the 66 ALTO files column b precedes column a in document order. Lines within
a block are already in top-to-bottom order. Also writes data/corpora/fro_abbr_pages.tsv (page_id <TAB> line) and
verifies that its line sequence equals data/corpora/fro_abbr.txt.

Run: uv run python -I src/corpora/fetch_fro_abbr.py
"""

from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import OUT_BASE, download, normalise_lines, raw_dir, write_corpus  # noqa: E402
from fetch_lat_abbr import KEEP_BLOCKS, SKIP_LINES  # noqa: E402

CODE = "fro_abbr"
REPO = "HTR-United/cremma-medieval"
SHA = "bc4a105f6e8316a9b30d9ce5d98dda2ba947d7d4"   # main, 2025-01-17
RAW = f"https://raw.githubusercontent.com/{REPO}/{SHA}"
FOLDER = "bnf_fr_412-wauchier"
# 66 consecutive page images 214..279 (file names from the git tree at SHA)
PAGES = """214_b088d 215_3240a 216_39267 217_d9c7f 218_5b342 219_89a85 220_a11c1 221_f13f7
222_cb21c 223_b3a92 224_1c856 225_10f6f 226_49d96 227_1b4b4 228_b2292 229_4a3d3 230_63ffa
231_e1f4f 232_7941d 233_0a17b 234_16ca8 235_4ecdf 236_451bf 237_93426 238_1bbb6 239_7e1cb
240_4e1a0 241_1207d 242_a91bd 243_d5817 244_da2d8 245_26b27 246_89b79 247_8a40e 248_efe59
249_8d1dd 250_05298 251_234a0 252_e1615 253_c4eb2 254_206ab 255_eb70f 256_e5529 257_d5347
258_8e63d 259_19ee1 260_7aedd 261_c2a87 262_9c016 263_fd271 264_967c1 265_4101c 266_0147b
267_4c184 268_47bae 269_f4b56 270_59622 271_1d15c 272_5529c 273_7bbf3 274_c2a92 275_373da
276_73700 277_c7087 278_dbe12 279_15d2d""".split()


def alto_lines_ordered(path: Path) -> list[str]:
    """Like fetch_lat_abbr.alto_lines, but main-zone blocks sorted left to right (columns)."""
    root = ET.parse(path).getroot()
    ns = root.tag.split("}")[0] + "}"
    labels = {t.get("ID"): t.get("LABEL", "") for t in root.iter(ns + "OtherTag")}
    blocks = [b for b in root.iter(ns + "TextBlock")
              if labels.get((b.get("TAGREFS") or "").split(" ")[0], "").split("#")[0]
              in KEEP_BLOCKS]
    blocks.sort(key=lambda b: float(b.get("HPOS", "0")))
    out = []
    for block in blocks:
        for line in block.iter(ns + "TextLine"):
            ltype = labels.get((line.get("TAGREFS") or "").split(" ")[0], "DefaultLine")
            if ltype in SKIP_LINES:
                continue
            for s in line.iter(ns + "String"):
                c = s.get("CONTENT", "")
                if c.strip():
                    out.append(c)
    return out


def folio_number(path: Path) -> str:
    """Content of the NumberingZone (modern foliation written on the page), if any."""
    root = ET.parse(path).getroot()
    ns = root.tag.split("}")[0] + "}"
    labels = {t.get("ID"): t.get("LABEL", "") for t in root.iter(ns + "OtherTag")}
    for block in root.iter(ns + "TextBlock"):
        if labels.get((block.get("TAGREFS") or "").split(" ")[0], "") == "NumberingZone":
            return " ".join(s.get("CONTENT", "") for s in block.iter(ns + "String")).strip()
    return ""


def main() -> None:
    rd = raw_dir(CODE)
    raws = []
    for meta_file in ("README.md", "htr-united.yml", "table.csv", "citation.CFF"):
        raws.append(download(f"{RAW}/{meta_file}", rd / meta_file))
    rows: list[tuple[str, str]] = []
    folios = {}
    for stem in PAGES:
        name = f"{stem}_default.chocomufin.xml"
        p = download(f"{RAW}/data/{FOLDER}/{name}", rd / FOLDER / name)
        raws.append(p)
        pid = f"{FOLDER}/{p.stem}"
        folios[pid] = folio_number(p)
        for ln in normalise_lines(alto_lines_ordered(p)).splitlines():
            if ln:
                rows.append((pid, ln))
    text = normalise_lines(r[1] for r in rows)
    assert text.splitlines() == [r[1] for r in rows]
    meta = {
        "language": "Old French (13th c., Picard-tinged scripta), graphematic transcription "
                    "with scribal abbreviations",
        "title": "Li Seint Confessor (prose saints' lives) - CREMMA Medieval, BnF fr. 412",
        "author": "Wauchier de Denain",
        "date_composed": "c. 1212-1220 (text); manuscript BnF fr. 412: 13th c. (CREMMA table), dated 1285 per Pinche 2021",
        "edition": "A. Pinche (transcriber), CREMMA Medieval HTR ground truth "
                   "(Pinche et al., DIM MAP / CREMMA project); repo "
                   f"{REPO} @ {SHA}; folder data/{FOLDER}, files *.chocomufin.xml "
                   "(ALTO v4, SegmOnto zones, MUFI chars)",
        "source_urls": [f"https://github.com/{REPO}",
                        f"https://github.com/{REPO}/tree/{SHA}/data/{FOLDER}"],
        "licence": "CC BY 4.0 (README: 'Models and data are under a Creative Commons Licence "
                   "CC-BY 4.0'; attribution: A. Pinche et al., CREMMA Medieval)",
        "prose_or_verse": "prose",
        "line_unit": "one manuscript line per output line (real line breaks)",
        "pages_file": f"data/corpora/{CODE}_pages.tsv",
        "page_count": len(PAGES),
        "line_count": len(rows),
        "folio_numbers": folios,
        "page_id_format": "<folder>/<image stem>.chocomufin (as lat_abbr); recto images carry "
                          "the folio number in folio_numbers, versos are empty",
        "cleaning_steps": [
            "used the chocomufin-normalised ALTO files (project's controlled MUFI character "
            "table, see raw/table.csv)",
            "single manuscript BnF fr. 412, 66 consecutive page images (214-279 = ff. 103r-135v "
            "per the NumberingZone foliation), in file order",
            "the two MainZone blocks (columns a/b) of each page ordered left to right by HPOS "
            "(17 of 66 files list column b first); lines within a column kept in file order "
            "(checked: top to bottom)",
            "kept only TextBlocks tagged MainZone; dropped NumberingZone (foliation), margins, "
            "running titles, drop-capital zones (same zone/line filter as lat_abbr)",
            "dropped InterlinearLine and DropCapitalLine lines; HeadingLine (rubrics) kept as "
            "in lat_abbr",
            "one manuscript line per output line in page/reading order; NFC; whitespace "
            "collapsed; abbreviations kept as transcribed",
            f"page mapping written to data/corpora/{CODE}_pages.tsv and verified to have the "
            f"same line sequence as data/corpora/{CODE}.txt",
        ],
        "caveats": [
            "Old French, not Latin: a different language from lat_abbr, but the same "
            "graphematic transcription conventions (CREMMA guidelines, chocomufin table)",
            "spaces: README states spacing is not homogeneous across CREMMA (manuscript vs "
            "lexical spacing); for fr. 412 it is the transcriber's segmentation",
            "words split at line ends are NOT rejoined",
            "first letter of a section may be missing where the initial is a separate "
            "drop-capital line",
            "rubrics (HeadingLine) inside the main zone are kept",
            "may contain MUFI Private Use Area characters (see raw/table.csv)",
            "the Tironian et '⁊' (U+204A) is punctuation in Unicode and is not counted as a "
            "word by the shared word counter",
        ],
    }
    write_corpus(CODE, text, meta, raws)
    tsv = OUT_BASE / f"{CODE}_pages.tsv"
    tsv.write_text("".join(f"{a}\t{b}\n" for a, b in rows), encoding="utf-8")
    ref = (OUT_BASE / f"{CODE}.txt").read_text(encoding="utf-8").splitlines()
    back = [ln.split("\t", 1)[1] for ln in tsv.read_text(encoding="utf-8").splitlines()]
    assert back == ref, f"line sequence differs from {CODE}.txt"
    print(len(rows), "lines,", len({a for a, _ in rows}), f"pages; identical to {CODE}.txt")


if __name__ == "__main__":
    main()
