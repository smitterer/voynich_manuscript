"""Phase 2: validate tagger output (data/tagging/raw/p###.json) against the schema and the
job list, then merge valid results into data/folio_meta/<folio>.json (one file per folio
panel; folios photographed twice keep one observation per image).
usage: validate_tagging.py [batch_id ...]   (default: all batches)

Single deterministic repair (raw files stay untouched, repairs are logged in the output):
plant colour values outside the enum (e.g. 'beige', 'tan') -> 'other'. Any other schema
violation makes the job invalid.
"""
import json
import sys
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]


def main():
    schema = json.loads((ROOT / "data/folio_meta.schema.json").read_text())
    validator = jsonschema.Draft202012Validator(schema)
    spec = json.loads((ROOT / "data/tagging/batches.json").read_text())
    want = set(sys.argv[1:])
    jobs = [j for b in spec["batches"] if not want or b["id"] in want for j in b["jobs"]]
    ok, problems, per_folio = 0, [], {}
    for job in jobs:
        f = ROOT / f"data/tagging/raw/p{job['pdf_page']:03d}.json"
        if not f.exists():
            problems.append(f"p{job['pdf_page']:03d}: missing")
            continue
        try:
            d = json.loads(f.read_text())
        except json.JSONDecodeError as e:
            problems.append(f"p{job['pdf_page']:03d}: invalid JSON ({e})")
            continue
        repairs = []
        for pi, p in enumerate(d.get("panels", [])):
            plant = (p.get("illustration") or {}).get("plant")
            if isinstance(plant, dict) and isinstance(plant.get("colours"), list):
                allowed = schema["properties"]["panels"]["items"]["properties"]["illustration"][
                    "properties"]["plant"]["properties"]["colours"]["items"]["enum"]
                fixed = []
                for c in plant["colours"]:
                    if c not in allowed:
                        repairs.append(f"panel {pi}: colour {c!r} -> 'other'")
                        c = "other"
                    if c not in fixed:
                        fixed.append(c)
                plant["colours"] = fixed
        errs = sorted(validator.iter_errors(d), key=lambda e: list(e.path))
        if errs:
            problems.append(f"p{job['pdf_page']:03d}: schema: " + "; ".join(
                f"{'/'.join(map(str, e.path))}: {e.message[:120]}" for e in errs[:4]))
            continue
        got = [p["folio"] for p in d["panels"]]
        if d["pdf_page"] != job["pdf_page"] or got != job["panels"]:
            problems.append(f"p{job['pdf_page']:03d}: panels {got} != expected {job['panels']}")
            continue
        ok += 1
        for p in d["panels"]:
            per_folio.setdefault(p["folio"], []).append({"pdf_page": d["pdf_page"], **p,
                                                          "repairs": repairs})
        if repairs:
            print(f"  repaired p{job['pdf_page']:03d}: {'; '.join(repairs)}")
    out = ROOT / "data/folio_meta"
    out.mkdir(exist_ok=True)
    for folio, obs in per_folio.items():
        (out / f"{folio}.json").write_text(json.dumps({"folio": folio, "observations": obs}, indent=1))
    print(f"{ok}/{len(jobs)} valid; {len(per_folio)} folio files written")
    for p in problems:
        print("  PROBLEM", p)


if __name__ == "__main__":
    main()
