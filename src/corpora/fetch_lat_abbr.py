"""Latin WITH scribal abbreviations: graphematic HTR ground truth from CREMMA Medii Aevi
(HTR-United/CREMMA-Medieval-LAT, CC BY 4.0), MUFI-encoded (chocomufin-normalised ALTO).

Only prose manuscripts of the 12th-15th c. are used; verse (Martial, Priapea, Seneca's
Medea, Prudentius/Tibullus), liturgical (Book of Hours, Psalm) and 16th-c. items are skipped.
Lines are kept in page/reading order, one manuscript line per output line.

Run: uv run python -I src/corpora/fetch_lat_abbr.py
"""

from __future__ import annotations

import json
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import UA, download, normalise_lines, raw_dir, write_corpus  # noqa: E402

CODE = "lat_abbr"
REPO = "HTR-United/CREMMA-Medieval-LAT"
SHA = "292525969ad98380b398e6606a9c2a36d51913ae"   # main, 2024-07-12
RAW = f"https://raw.githubusercontent.com/{REPO}/{SHA}"

# folder -> (shelfmark, century, content); ordered chronologically, medical first per century
FOLDERS = {
    "Egerton821": ("London, BL, Egerton 821", "12", "Sortes sanctorum; charms (medical)"),
    "H318": ("Montpellier, BIU Médecine, H 318", "12-13", "De urinis, recipes, Constantinus, De coitu, Bartholomaeus Salernitanus, Practica"),
    "CLM13027": ("München, BSB, Clm 13027", "13", "Liber minor de coitu; Galen, De crisibus"),
    "Latin16195": ("Paris, BnF, lat. 16195", "13", "Questiones de coitu"),
    "WettF0015": ("Aarau, Kantonsbibliothek, MsWettF 15", "13", "Rothwell, Commentarius in Sententias"),
    "Phi_10a135": ("Philadelphia, College of Physicians, 10a 135", "14", "Tractatus de sterilitate"),
    "Arras-861": ("Arras, Médiathèque, 861", "14", "Seneca, Ad Lucilium 121-122"),
    "BIS-193": ("Paris, BIS, 193", "14", "Adam Wodeham, Ordinatio IV q. 6"),
    "Mazarine915": ("Paris, Mazarine, 915", "14", "Adam Wodeham, Ordinatio"),
    "UBL758": ("Leipzig, UB, Ms 758", "14", "Sermon In annuntiatione Mariae"),
    "PalLat373": ("Vatican, BAV, Pal. lat. 373", "15", "Plaoul, De fide, lectio 1-2"),
    "LaurentianusPluteus53.08": ("Firenze, BML, Plut. 53.08", "15", "Donatus, commentary on Terence's Phormio"),
    "LaurentianusPluteus53.09": ("Firenze, BML, Plut. 53.09", "15", "Donatus, commentary on Terence's Phormio"),
}
KEEP_BLOCKS = {"MainZone"}          # drop MarginTextZone, NumberingZone, RunningTitleZone, ...
SKIP_LINES = {"InterlinearLine", "DropCapitalLine"}


def list_files(folder: str) -> list[str]:
    url = f"https://api.github.com/repos/{REPO}/contents/data/{folder}?ref={SHA}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        items = json.load(r)
    return sorted(x["name"] for x in items if x["name"].endswith(".chocomufin.xml"))


def alto_lines(path: Path) -> list[str]:
    root = ET.parse(path).getroot()
    ns = root.tag.split("}")[0] + "}"
    labels = {t.get("ID"): t.get("LABEL", "") for t in root.iter(ns + "OtherTag")}
    out = []
    for block in root.iter(ns + "TextBlock"):
        btype = labels.get((block.get("TAGREFS") or "").split(" ")[0], "")
        if btype.split("#")[0] not in KEEP_BLOCKS:
            continue
        for line in block.iter(ns + "TextLine"):
            ltype = labels.get((line.get("TAGREFS") or "").split(" ")[0], "DefaultLine")
            if ltype in SKIP_LINES:
                continue
            for s in line.iter(ns + "String"):
                c = s.get("CONTENT", "")
                if c.strip():
                    out.append(c)
    return out


def main() -> None:
    rd = raw_dir(CODE)
    raws = []
    for meta_file in ("README.md", "data-registry.csv", "table.csv", "CITATION.cff"):
        raws.append(download(f"{RAW}/{meta_file}", rd / meta_file))
    lines: list[str] = []
    stats = {}
    for folder in FOLDERS:
        local = sorted(q.name for q in (rd / folder).glob("*.chocomufin.xml"))
        names = local or list_files(folder)   # avoid GitHub API rate limit on re-runs
        n0 = len(lines)
        for name in names:
            p = download(f"{RAW}/data/{folder}/{urllib.parse.quote(name)}", rd / folder / name)
            raws.append(p)
            lines.extend(alto_lines(p))
        stats[folder] = (len(names), len(lines) - n0)
    for k, v in stats.items():
        print(f"{k:28s} pages={v[0]:3d} lines={v[1]}")
    text = normalise_lines(lines)
    meta = {
        "language": "Latin (medieval), graphematic transcription with scribal abbreviations",
        "title": "CREMMA Medii Aevi - prose subset (13 manuscripts)",
        "author": "various (see manuscripts)",
        "date_composed": "manuscripts 12th-15th c.",
        "edition": "T. Clérice, A. Chagué, M. Vlachou-Efstathiou, CREMMA Medii Aevi "
                   "(HTR ground truth), DOI 10.5281/zenodo.7013436; repo "
                   f"{REPO} @ {SHA}; files *.chocomufin.xml (ALTO, MUFI chars, NFD)",
        "source_urls": [f"https://github.com/{REPO}", "https://doi.org/10.5281/zenodo.7013436",
                        "https://hal-enc.archives-ouvertes.fr/hal-03828353"],
        "licence": "CC BY 4.0 (attribution: Clérice, Chagué, Vlachou-Efstathiou, CREMMA Medii Aevi)",
        "prose_or_verse": "prose",
        "manuscripts": {k: {"shelfmark": v[0], "century": v[1], "content": v[2],
                            "pages": stats[k][0], "lines": stats[k][1]} for k, v in FOLDERS.items()},
        "cleaning_steps": [
            "used the chocomufin-normalised ALTO files (project's controlled MUFI character "
            "table; e.g. v->u as in the guidelines)",
            "kept only TextBlocks tagged MainZone; dropped margins, numbering, running titles",
            "dropped InterlinearLine and DropCapitalLine lines",
            "one manuscript line per output line in page/reading order; NFC normalisation "
            "(precomposes e.g. e+combining tilde; superscript-letter combining marks stay)",
            "skipped verse (Martial, Priapea, Seneca Medea, Prudentius/Tibullus), liturgical "
            "(Book of Hours, Psalm 6) and 16th-c. (Abelard) folders",
        ],
        "caveats": [
            "NOT continuous text: 4-15 sample pages per manuscript, 13 manuscripts, mixed genres "
            "(medicine, scholastic theology, letters, sermon, grammar commentary)",
            "words split at manuscript line ends are NOT rejoined (no hyphen in the manuscripts)",
            "first letter of a section is often missing where the initial is a separate "
            "drop-capital line (e.g. 'ncipit')",
            "punctuation as in the manuscripts (punctus '.', ':' etc.), spaces as the transcribers "
            "segmented them",
            "contains a MUFI Private Use Area character: U+F1AC = abbreviation sign semicolon "
            "(-que/-bus), ~1.8k occurrences; fonts without MUFI support show a box",
            "the Tironian et '⁊' (U+204A) is punctuation in Unicode and is not counted as a word "
            "by the shared word counter",
        ],
    }
    write_corpus(CODE, text, meta, raws)


if __name__ == "__main__":
    main()
