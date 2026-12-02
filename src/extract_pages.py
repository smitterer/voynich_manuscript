"""Phase 0: extract the native page images from the Beinecke PDF as PNG.

The PDF embeds one JPEG per page (max edge 1536 px). Rendering at a nominal
300 dpi would interpolate, so we export native pixels losslessly instead.
Also writes contact sheets (figures/contact/) for the folio mapping check.
"""
import sys
from pathlib import Path
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "data/raw/Voynich_Manuscript.pdf"
OUT = ROOT / "data/pages"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(PDF)
    for i, page in enumerate(doc):
        xref = page.get_images(full=True)[0][0]
        pix = pymupdf.Pixmap(doc, xref)
        if pix.n - pix.alpha >= 4:  # CMYK -> RGB
            pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
        pix.save(OUT / f"pdf{i+1:03d}.png")
    print(f"{doc.page_count} pages -> {OUT}")

    # contact sheets: 24 thumbs per sheet, labelled with PDF page number
    sheet_dir = ROOT / "figures/contact"
    sheet_dir.mkdir(parents=True, exist_ok=True)
    per, cols, tw, th = 24, 8, 220, 300
    for s in range(0, doc.page_count, per):
        rows = -(-min(per, doc.page_count - s) // cols)
        sheet = pymupdf.open()
        sp = sheet.new_page(width=cols * tw, height=rows * (th + 20))
        for k, i in enumerate(range(s, min(s + per, doc.page_count))):
            r, c = divmod(k, cols)
            rect = pymupdf.Rect(c * tw, r * (th + 20) + 20, (c + 1) * tw - 4, (r + 1) * (th + 20))
            sp.insert_image(rect, filename=str(OUT / f"pdf{i+1:03d}.png"), keep_proportion=True)
            sp.insert_text((c * tw + 4, r * (th + 20) + 14), f"p{i+1}", fontsize=14, color=(1, 0, 0))
        sp.get_pixmap(dpi=72).save(sheet_dir / f"sheet_{s+1:03d}-{min(s+per, doc.page_count):03d}.png")


if __name__ == "__main__":
    sys.exit(main())
