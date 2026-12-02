"""Iteration 9 (registered bcbdd38): slot syllabary (H-120) on verse texts with their real lines.
H-130: line-break ratio R = B_lb / B_in (T1 + 20 T2 tables); plaintext in letters for reference.
H-131: similarity to the line above (metric of H-064, D = 1, chapter = paragraph, 50 permutations).
Output: results/h130.json
"""
import json
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from rapidfuzz.distance import Levenshtein

sys.path.insert(0, str(Path(__file__).resolve().parent))
import synth  # noqa: E402
import test_linebreak as LB  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ned = Levenshtein.normalized_distance
CODES = ["lat_verse", "san_verse"]
H131_LINES = {"lat_verse": None, "san_verse": 3000}


def encode(code, mode, seed):
    """pages -> lines -> cipher words (unit tuples), one cipher word per plaintext syllable."""
    pages = LB.load_paged(code)
    flat = [list(w) for p in pages for ln in p for w in ln]
    it = iter(synth.slot_syllabary(flat, mode=mode, seed=seed))
    return [[[tuple(next(it)) for w in ln for _ in synth._syllable_parts(w)] for ln in p] for p in pages]


def run_r(args):
    code, mode, seed = args
    if mode == "plain":
        pages = [[[tuple(w) for w in ln] for ln in p] for p in LB.load_paged(code)]
    else:
        pages = encode(code, mode, seed)
    return dict(plaintext=code, table=mode, seed=seed, **LB.ratio(pages, 1))


def line_above(pages, n_perm, rng):
    pars = [p[1:] for p in pages if len(p) - 1 >= 5]

    def score(pl):
        vals = []
        for i in range(1, len(pl)):
            src, tgt = pl[i][1:-1], pl[i - 1]
            if len(src) >= 2 and len(tgt) >= 4:
                vals.append(np.mean([min(ned(w, t) for t in tgt[1:-1]) for w in src]))
        return vals
    obs = float(np.mean([v for pl in pars for v in score(pl)]))
    null = []
    for _ in range(n_perm):
        vs = []
        for pl in pars:
            pl2 = pl[:]
            rng.shuffle(pl2)
            vs.extend(score(pl2))
        null.append(np.mean(vs))
    return dict(obs=obs, null=float(np.mean(null)), effect=obs - float(np.mean(null)),
                z=(obs - float(np.mean(null))) / float(np.std(null)), chapters=len(pars))


def run_131(args):
    code, kind = args
    if kind == "plain":
        pages = [[["".join(w) for w in ln] for ln in p] for p in LB.load_paged(code)]
    else:
        pages = [[["".join(w) for w in ln] for ln in p] for p in encode(code, "rank", 0)]
    cap = H131_LINES[code]
    if cap:
        out, n = [], 0
        for p in pages:
            if n >= cap:
                break
            out.append(p[:cap - n])
            n += len(out[-1])
        pages = out
    return dict(plaintext=code, kind=kind, lines=sum(len(p) for p in pages),
                **line_above(pages, 50, random.Random(131)))


def main():
    jobs = ([(c, "plain", 0) for c in CODES] + [(c, "rank", 0) for c in CODES]
            + [(c, "random", s) for c in CODES for s in range(1, 21)])
    with ProcessPoolExecutor() as ex:
        r = list(ex.map(run_r, jobs))
        s = list(ex.map(run_131, [(c, k) for c in CODES for k in ("plain", "cipher")]))
    out = dict(h130={}, h131=s)
    for c in CODES:
        t1 = next(x for x in r if x["plaintext"] == c and x["table"] == "rank")
        pl = next(x for x in r if x["plaintext"] == c and x["table"] == "plain")
        t2 = [x for x in r if x["plaintext"] == c and x["table"] == "random"]
        ok = lambda x: x["B_in"] >= 0.02 and x["R"] <= 0.30  # noqa: E731
        out["h130"][c] = dict(plain=pl, T1=t1, T1_P1=bool(ok(t1)), T1_P2=bool(ok(t1) and t1["B_in"] >= 0.144),
                              T2_P1_share=float(np.mean([ok(x) for x in t2])),
                              T2_R=[min(x["R"] for x in t2), float(np.median([x["R"] for x in t2])), max(x["R"] for x in t2)],
                              T2_B_in=[min(x["B_in"] for x in t2), float(np.median([x["B_in"] for x in t2])), max(x["B_in"] for x in t2)])
    out["H130_P1"] = all(v["T1_P1"] for v in out["h130"].values())
    out["H130_P2"] = out["H130_P1"] and any(v["T1_P2"] for v in out["h130"].values())
    out["H131_holds"] = any(x["z"] <= -3 for x in s if x["kind"] == "cipher")
    (ROOT / "results/h130.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
