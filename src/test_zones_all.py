"""H-161 (registered 2cb46f0): all 55 three-way splits of the 12 Zattera slots, profile of H-160
against the language envelope (from results/h160.json) under all 6 assignments.
Holdout only for combinations compatible on the exploration part.
Output: results/h161.json
"""
import itertools
import json
import random
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_zones as TZ  # noqa: E402
import voy_text  # noqa: E402
from metrics import to_slot_alphabet  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SLOTS = re.compile(r"^([qsd]?)([oy]?)([lr]?)([kptf]?)([SC]?)([KPTF]?)([eEB]?)([sd]?)([oa]?)([iJU]?)([dlrmn]?)(y?)$")
CUTS = [(a, b) for a in range(1, 12) for b in range(a + 1, 12)]
ASSIGN = ["".join("OKC"[i] for i in p) for p in itertools.permutations(range(3))]


def slot_pages(only_holdout=False):
    t = voy_text.build("eva", comma_is_space=True, only_holdout=only_holdout)
    pages = {}
    for ln, m in zip(t.lines, t.meta):
        run = []
        for w in ln:
            s = to_slot_alphabet("".join(w))
            mm = SLOTS.match(s) if s else None
            if mm:
                run.append(mm.groups())
            else:
                if run:
                    pages.setdefault(m["page"], []).append(run)
                run = []
        if run:
            pages.setdefault(m["page"], []).append(run)
    return pages


def zoned(lines, cut):
    a, b = cut
    return [[("".join(g[:a]), "".join(g[a:b]), "".join(g[b:])) for g in ln] for ln in lines]


def run(args):
    cut, b, only_holdout = args
    pages = slot_pages(only_holdout)
    if b < 0:
        lines = [ln for p in pages.values() for ln in p]
    else:
        rng = random.Random(10_000 + b)
        keys = sorted(pages)
        lines = [ln for k in rng.choices(keys, k=len(keys)) for ln in pages[k]]
    return cut, b, TZ.profile(zoned(lines, cut), max(b, 0))


def evaluate(cuts, langs, only_holdout=False):
    jobs = [(c, b, only_holdout) for c in cuts for b in range(-1, 30)]
    with ProcessPoolExecutor() as ex:
        res = list(ex.map(run, jobs, chunksize=8))
    out = {}
    for cut in cuts:
        vp = next(p for c, b, p in res if c == cut and b < 0)
        sig = {k: float(np.std([p[k] for c, b, p in res if c == cut and b >= 0])) for k in TZ.KEYS}
        best = None
        for a in ASSIGN:
            ds = {}
            for k in TZ.KEYS:
                vals = [langs[c][a][k] for c in langs]
                lo, hi = min(vals), max(vals)
                d = 0.0 if lo <= vp[k] <= hi else (vp[k] - hi if vp[k] > hi else vp[k] - lo)
                ds[k] = d / sig[k]
            worst = max(ds, key=lambda k: abs(ds[k]))
            r = dict(assignment=a, worst=worst, worst_sigma=ds[worst], compatible=bool(abs(ds[worst]) <= 3))
            if best is None or abs(r["worst_sigma"]) < abs(best["worst_sigma"]):
                best = r
        out[f"{cut[0]}|{cut[1]}"] = dict(profile={k: vp[k] for k in TZ.KEYS}, best=best,
                                         compatible=[a for a in ASSIGN if False] or best["compatible"])
    return out


if __name__ == "__main__":
    langs = json.loads((ROOT / "results/h160.json").read_text())["exploration"]["languages"]
    ex = evaluate(CUTS, langs)
    out = dict(exploration=ex, any_compatible=any(v["best"]["compatible"] for v in ex.values()))
    ok = [tuple(int(x) for x in k.split("|")) for k, v in ex.items() if v["best"]["compatible"]]
    if ok:                                               # registered validation step
        n_h = TZ.profile([ln for p in TZ.voy_lines(True).values() for ln in p])["n"]
        with ProcessPoolExecutor() as pool:
            langs_h = dict(pool.map(TZ.lang_profiles, [(c, n_h) for c in TZ.CODES]))
        out["holdout"] = evaluate(ok, langs_h, True)
    (ROOT / "results/h161.json").write_text(json.dumps(out, indent=1))
    for k, v in sorted(ex.items(), key=lambda kv: abs(kv[1]["best"]["worst_sigma"]))[:12]:
        print(k, v["best"], {a: round(b, 2) for a, b in v["profile"].items()})
    print("any", out["any_compatible"])
    for k, v in out.get("holdout", {}).items():
        print("HO", k, v["best"])
