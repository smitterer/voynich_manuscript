"""Phase 0: map PDF pages -> Beinecke IIIF canvas labels -> ZL page IDs.

Evidence chain:
1. data/raw/iiif/manifest_2002046.json (Beinecke, 213 canvases, official labels).
   PDF p1..p208 == canvas 1..208, PDF p209 == canvas 213 (back cover); canvases
   209-212 (head/tail/fore-edge/spine) are not in the PDF. Verified below by the
   correlation of page aspect ratios.
2. Canvas label -> ZL page IDs (from the ZL header lines). Where a canvas shows
   only part of a foldout side ("70v (part)"), the panel was assigned by visual
   inspection (contact sheets) and the confidence is lowered accordingly.
Output: data/folio_map.csv
"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pymupdf

ROOT = Path(__file__).resolve().parents[1]

# Panel-level assignments for partial canvases: (pdf_page) -> (zl_pages, confidence, note)
MANUAL = {
    127: (["f70v2"], "high", "Pisces centre (two fish)"),
    128: (["f70v1"], "high", "Aries centre (ram, dark)"),
    131: (["f72v3", "f72v2"], "medium", "two panels: Leo, Virgo (blue robe)"),
    132: (["f72v1"], "medium", "single panel, Libra"),
    155: (["f85r1"], "high", "folio number 85, text only"),
    156: (["f85r2", "f86v4", "f86v6"], "medium", "three panels: circle w/ 4 figures, ring, text"),
    157: (["f86v5", "f86v3"], "medium", "text panel + corner-figure panel"),
    163: (["f89v2"], "medium", "label '89v (part)'"),
    164: (["f89v1", "f90r1", "f90r2"], "medium", "label '89v (part) and 90r'"),
    165: (["f90r1", "f90r2"], "low", "label '90r': single page (folio no. 90) whose plant matches neither "
          "panel of p164; panel unresolved, tagger output not merged"),
    166: (["f90v2"], "medium", "label '90v (part)': single page; fern-like leaves (tagger, blind) match the "
          "ZL comment on f90v2 'Leaves of Osmunda regalis'; f90v1 has no separate image"),
    171: (["f95v2"], "medium", "label '95v (part)'"),
    172: (["f95v1"], "medium", "label '95v'"),
    179: (["f101v"], "medium", "label '101v (part)'"),
    180: (["f101v", "f102r1", "f102r2"], "medium", "label '101v (part) and 102r'"),
    181: (["f102v2"], "medium", "label '102v (part)'"),
    182: (["f102v1"], "medium", "label '102v (part)'"),
}


def label(c):
    lab = c.get("label")
    return list(lab.values())[0][0] if isinstance(lab, dict) else lab


def zl_pages():
    ids = []
    for line in (ROOT / "data/raw/translit/ZL3b-n.txt").read_text(encoding="latin-1").splitlines():
        m = re.match(r"^<(f[^.>]+)>", line)
        if m:
            ids.append(m.group(1))
    return ids


def main():
    man = json.loads((ROOT / "data/raw/iiif/manifest_2002046.json").read_text())
    canv = man["items"]
    doc = pymupdf.open(ROOT / "data/raw/Voynich_Manuscript.pdf")
    pdf_ar = np.array([p.rect.width / p.rect.height for p in doc])
    idx = list(range(208)) + [212]
    iiif_ar = np.array([canv[i]["width"] / canv[i]["height"] for i in idx])
    r = np.corrcoef(pdf_ar, iiif_ar)[0, 1]
    shifted = np.corrcoef(pdf_ar[1:], iiif_ar[:-1])[0, 1]
    print(f"aspect-ratio correlation PDF vs IIIF: r={r:.4f} (shifted by 1: r={shifted:.4f})")
    assert r > 0.95, "PDF and IIIF sequences do not line up"

    zl = zl_pages()
    zl_set = set(zl)
    rows, used = [], set()
    for pdf_page, ci in enumerate(idx, start=1):
        lab = label(canv[ci])
        canvas_id = canv[ci]["id"]
        if pdf_page in MANUAL:
            pages, conf, note = MANUAL[pdf_page]
        elif lab.startswith("["):
            pages, conf, note = [], "high", "binding / non-text"
        elif lab == "85v and 86r (foldout)":
            pages, conf, note = ["fRos"], "high", "Rosettes foldout"
        else:
            leaves = re.findall(r"(\d+)([rv])", lab)
            pages = [p for n, s in leaves for p in zl if re.fullmatch(fr"f{n}{s}\d*", p)]
            conf, note = "high", ""
        for p in pages:
            assert p in zl_set, (pdf_page, lab, p)
        used.update(pages)
        rows.append(dict(pdf_page=pdf_page, png=f"data/pages/pdf{pdf_page:03d}.png", iiif_canvas=ci + 1,
                         iiif_label=lab, iiif_canvas_id=canvas_id, zl_pages=" ".join(pages),
                         confidence=conf, note=note, aspect=round(pdf_ar[pdf_page - 1], 3)))
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "data/folio_map.csv", index=False)
    missing = [p for p in zl if p not in used]
    print(f"{len(df)} PDF pages mapped; ZL pages: {len(zl)}, covered: {len(used)}, uncovered: {missing}")
    print(df.confidence.value_counts().to_dict())


if __name__ == "__main__":
    main()
