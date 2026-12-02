"""Phase 2b: prepare the transliteration spot check (image vs. ZL), with a positive control.

Selection: every 10th text page (manuscript order) among exploration pages (holdout leaves
excluded) whose PDF image shows a single panel with high mapping confidence and that has
>= 6 paragraph lines. Per page: 3 random genuine paragraph lines + 1 decoy line (another
genuine line with one word replaced by a random word of similar length from elsewhere in
the corpus). Lines are shown in shuffled order; the tagger does not know which is the decoy.
Sensitivity = decoys flagged; false-alarm rate = genuine lines flagged.

Images: full-resolution crops from the Beinecke IIIF image service, 2 columns x 4 rows with
10 % overlap, so glyphs are near native size after the API's downscaling.
v1 (runs Haiku/Sonnet/Opus of 2026-12-02) leaked the decoy's original line through the
context fields on 6 of 15 pages; kept as data/tagging/translit_jobs_v1_leaky.json.
Outputs: data/tagging/translit_jobs.json (for the tagger), data/tagging/translit_key.json
(answer key; not given to the tagger), data/iiif_crops/<page>/*.jpg (not in git).
"""
import json
import random
import sys
import time
import urllib.request
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261202
ROWS, COLS, OVL = 4, 2, 0.10


def service_ids():
    m = json.loads((ROOT / "data/raw/iiif/manifest_2002046.json").read_text())
    return {c["id"]: c["items"][0]["items"][0]["body"]["service"][0]["@id"] for c in m["items"]}


def fetch(url, dest):
    if dest.exists():
        return
    req = urllib.request.Request(url, headers={"User-Agent": "research-script/1.0"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                dest.write_bytes(r.read())
            time.sleep(0.5)
            return
        except Exception as e:  # transient 5xx seen on the Yale IIIF server
            if attempt == 3:
                raise RuntimeError(f"{url}: {e}") from e
            time.sleep(3 * (attempt + 1))


def main():
    rng = random.Random(SEED)
    df = corpus.load(include_holdout=False)          # exploration only
    fm = pd.read_csv(ROOT / "data/folio_map.csv").fillna({"zl_pages": ""})
    single = fm[(fm.confidence == "high") & (fm.zl_pages.str.split().str.len() == 1)]
    page2canvas = dict(zip(single.zl_pages, single.iiif_canvas_id))
    par = df[df.locus_generic == "paragraph"]
    lines = (par.groupby(["page", "line_num"], sort=False)
                .agg(text=("word", ".".join), clean=("clean", "all")).reset_index())
    order = list(dict.fromkeys(df.page))
    cand = [p for p in order if p in page2canvas and (lines.page == p).sum() >= 6]
    pages = cand[::10]
    vocab = df[df.clean].word.tolist()
    svc = service_ids()
    jobs, key = [], {}
    for pg in pages:
        L = lines[(lines.page == pg) & lines.clean].reset_index(drop=True)
        pick = rng.sample(range(len(L)), 4)
        items = []
        for k, idx in enumerate(pick):
            ln, text = int(L.line_num[idx]), L.text[idx]
            if k == 3:  # decoy
                ws = text.split(".")
                j = rng.randrange(len(ws))
                repl = rng.choice([w for w in vocab if abs(len(w) - len(ws[j])) <= 1 and w != ws[j]])
                orig, ws[j] = ws[j], repl
                items.append(dict(line=ln, text=".".join(ws), decoy=True, replaced=orig, by=repl, pos=j))
            else:
                items.append(dict(line=ln, text=text, decoy=False))
        rng.shuffle(items)
        for n, it in enumerate(items):
            it["id"] = f"{pg}-L{n + 1}"
        key[pg] = items
        outdir = ROOT / f"data/iiif_crops/{pg}"
        outdir.mkdir(parents=True, exist_ok=True)
        base = svc[page2canvas[pg]]
        tiles = []
        for r in range(ROWS):
            for c in range(COLS):
                x = max(0.0, c / COLS - OVL / 2) * 100
                y = max(0.0, r / ROWS - OVL / 2) * 100
                # the Yale server returns HTTP 500 when a pct region reaches exactly 100 %
                w = min(99.9 - x, (1 / COLS + OVL) * 100)
                h = min(99.9 - y, (1 / ROWS + OVL) * 100)
                dest = outdir / f"r{r + 1}c{c + 1}.jpg"
                fetch(f"{base}/pct:{x:.2f},{y:.2f},{w:.2f},{h:.2f}/full/0/default.jpg", dest)
                tiles.append(str(dest))
        allp = lines[lines.page == pg].set_index("line_num").text.copy()
        # v2 fix: the neighbour-context of another target line must show the decoy version,
        # not the original — in v1 the original leaked via line_before/line_after (6 of 15 pages)
        for it in items:
            if it["decoy"]:
                allp.loc[it["line"]] = it["text"]
        nums = list(allp.index)

        def ctx(n, d):
            i = nums.index(n) + d
            return allp.iloc[i] if 0 <= i < len(nums) else None
        jobs.append(dict(page=pg, tiles=tiles,
                         lines=[dict(id=it["id"], line_number=it["line"], eva=it["text"],
                                     line_before=ctx(it["line"], -1), line_after=ctx(it["line"], +1))
                                for it in items]))
    (ROOT / "data/tagging/translit_jobs.json").write_text(json.dumps(jobs, indent=1))
    (ROOT / "data/tagging/translit_key.json").write_text(json.dumps(key, indent=1))
    print(f"{len(pages)} pages: {' '.join(pages)}")


if __name__ == "__main__":
    main()
