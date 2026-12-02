"""Phase 2: build data/tagging/batches.json (jobs for the folio-tagger subagent).

One job per PDF page image that shows at least one ZL page (204 of 209; covers and
flyleaves excluded). Panels are listed in left-to-right order as in folio_map.csv.
The tagger sees only the image and the panel ids — no ZL metadata (section, language,
hand), so that its section judgement can be compared against ZL $I independently.
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BATCH = 10
PILOT = [7, 128, 140, 162, 158]  # herbal, zodiac (Aries), balneo, pharma foldout, rosettes


def main():
    fm = pd.read_csv(ROOT / "data/folio_map.csv").fillna({"zl_pages": ""})
    fm = fm[fm.zl_pages != ""]
    jobs = [dict(pdf_page=int(r.pdf_page), png=str(ROOT / r.png), panels=r.zl_pages.split())
            for r in fm.itertuples()]
    pilot = [j for j in jobs if j["pdf_page"] in PILOT]
    rest = [j for j in jobs if j["pdf_page"] not in PILOT]
    batches = [{"id": "pilot", "jobs": pilot}] + [
        {"id": f"b{k // BATCH + 1:02d}", "jobs": rest[k:k + BATCH]} for k in range(0, len(rest), BATCH)]
    out = ROOT / "data/tagging/batches.json"
    out.write_text(json.dumps({"out_dir": str(ROOT / "data/tagging/raw"), "batches": batches}, indent=1))
    print(f"{len(jobs)} jobs in {len(batches)} batches -> {out}")


if __name__ == "__main__":
    main()
