"""Iteration 10, H-140 (registered eb0a239): European formulaic texts (lat_form, ger_form) in the
slot syllabary: R <= 0.30 (B_in >= 0.02) AND line-above effect z <= -3, both on the T1 cipher text.
Reported: plaintext values, B_in vs. 0.144, five metrics on pseudo-lines, share of words that
recur identically in the line above (texts and Voynich exploration part).
Output: results/h140.json
"""
import json
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import synth  # noqa: E402
import test_edges as TE  # noqa: E402
import test_linebreak as LB  # noqa: E402
import test_slot_lines as SL  # noqa: E402
import test_syllabic as TS  # noqa: E402
import voy_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
STEM = "h150" if ARGS else "h140"
CODES = [c for c in (ARGS or ("lat_form", "ger_form")) if (ROOT / f"data/corpora/{c}_pages.tsv").exists()]
for c in CODES:
    SL.H131_LINES[c] = 3000


def identical_above(pages):
    hits = n = 0
    for p in pages:
        for a, b in zip(p, p[1:]):
            prev = set(a)
            hits += sum(w in prev for w in b)
            n += len(b)
    return hits / n if n else float("nan")


def five(code):
    ws = [list(w) for w in synth.load_words(code)]
    out = synth.slot_syllabary(ws, mode="rank", n_out=TE.n_voy())
    v = TE.five(out, code, 0)
    point, sigma = TS.reference()
    return dict(plaintext=code, words=len(out), **v, z={k: (v[k] - point[k]) / sigma[k] for k in TS.KEYS})


def main():
    with ProcessPoolExecutor() as ex:
        r = list(ex.map(SL.run_r, [(c, m, 0) for c in CODES for m in ("plain", "rank")]))
        s = list(ex.map(SL.run_131, [(c, k) for c in CODES for k in ("plain", "cipher")]))
        f = list(ex.map(five, CODES))
    out = dict(texts={})
    for c in CODES:
        rr = {x["table"]: x for x in r if x["plaintext"] == c}
        ss = {x["kind"]: x for x in s if x["plaintext"] == c}
        pages_plain = [[tuple(ln) for ln in p] for p in LB.load_paged(c)]
        pages_ciph = [[tuple("".join(w) for w in ln) for ln in p] for p in SL.encode(c, "rank", 0)]
        ok = (rr["rank"]["B_in"] >= 0.02 and rr["rank"]["R"] <= 0.30 and ss["cipher"]["z"] <= -3)
        out["texts"][c] = dict(R=rr, line_above=ss, five=next(x for x in f if x["plaintext"] == c),
                               identical_above=dict(plain=identical_above(pages_plain),
                                                    cipher=identical_above(pages_ciph)),
                               holds=bool(ok))
    t = voy_text.build("eva")
    vp = {}
    for ln, m in zip(t.lines, t.meta):
        vp.setdefault(m["page"], []).append(tuple("".join(w) for w in ln))
    out["voynich_identical_above"] = identical_above(list(vp.values()))
    out["H140_holds"] = any(v["holds"] for v in out["texts"].values())
    (ROOT / f"results/{STEM}.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
