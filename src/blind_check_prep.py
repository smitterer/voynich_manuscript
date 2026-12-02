"""Blind image check of transliteration lines (Opus), the protocol adopted after Phase 2b.

The model sees the image tiles and, for orientation, the neighbouring lines — never the
reading of the target line. If a neighbour is itself a target line, its context is withheld.
Targets: the 3 genuine lines per page from data/tagging/translit_key.json (exploration
folios only, chosen in translit_check_prep.py). Decoys are not used here: the blind reading
is compared afterwards with ZL and the other transliterations (eval_blind_check.py).
Output: data/tagging/blind_jobs.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def main():
    key = json.loads((ROOT / "data/tagging/translit_key.json").read_text())
    tiles = {j["page"]: j["tiles"] for j in json.loads((ROOT / "data/tagging/translit_jobs.json").read_text())}
    df = corpus.load(include_holdout=False)
    par = df[df.locus_generic == "paragraph"]
    lines = par.groupby(["page", "line_num"], sort=False).agg(text=("word", ".".join), n=("word", "size"))
    jobs = []
    for pg, items in key.items():
        targets = [it for it in items if not it["decoy"]]
        tset = {it["line"] for it in targets}
        L = lines.loc[pg]
        nums = list(L.index)
        out = []
        for k, it in enumerate(sorted(targets, key=lambda x: x["line"])):
            i = nums.index(it["line"])

            def ctx(j):
                if 0 <= j < len(nums) and nums[j] not in tset:
                    return L.text.iloc[j]
                return None
            out.append(dict(id=f"{pg}-B{k + 1}", line_number=it["line"], n_words_zl=int(L.n.loc[it["line"]]),
                            line_before=ctx(i - 1), line_after=ctx(i + 1)))
        jobs.append(dict(page=pg, tiles=tiles[pg], targets=out))
    (ROOT / "data/tagging/blind_jobs.json").write_text(json.dumps(jobs, indent=1))
    print(f"{len(jobs)} pages, {sum(len(j['targets']) for j in jobs)} target lines")


if __name__ == "__main__":
    main()
