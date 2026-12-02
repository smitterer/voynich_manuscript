"""Render a labelled contact sheet of selected PDF pages (for mapping checks).
usage: contact_sheet.py OUT.png COLS THUMB_W PAGE [PAGE ...]"""
import sys
from pathlib import Path
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
out, cols, tw, pages = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), [int(p) for p in sys.argv[4:]]
th = int(tw * 0.8)
rows = -(-len(pages) // cols)
doc = pymupdf.open()
sp = doc.new_page(width=cols * tw, height=rows * (th + 24))
for k, p in enumerate(pages):
    r, c = divmod(k, cols)
    rect = pymupdf.Rect(c * tw, r * (th + 24) + 24, (c + 1) * tw - 6, (r + 1) * (th + 24))
    sp.insert_image(rect, filename=str(ROOT / f"data/pages/pdf{p:03d}.png"), keep_proportion=True)
    sp.insert_text((c * tw + 4, r * (th + 24) + 18), f"p{p}", fontsize=18, color=(1, 0, 0))
sp.get_pixmap(dpi=72).save(out)
