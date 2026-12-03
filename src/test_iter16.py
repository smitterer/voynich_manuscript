"""Iteration 16 (registered 39b4ee3): H-210 ordered script, H-211 chain process with line state,
H-212 written tone sandhi. Usage: test_iter16.py h210 | h211 | h212
(h212: uv run --with pypinyin python -I src/test_iter16.py h212)
Output: results/h210.json, h211.json, h212.json
"""
import json
import random
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from rapidfuzz.distance import Levenshtein

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metrics as M  # noqa: E402
import synth  # noqa: E402
import test_linebreak as LB  # noqa: E402
import test_slot_lines as SL  # noqa: E402
import test_sylwords as SW  # noqa: E402
import test_syllabic as TS  # noqa: E402
import voy_text  # noqa: E402
from voytok import units  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ned = Levenshtein.normalized_distance
RULES = ["cv", "rand_cv", "rand_sort"]


def measure_words(ws, name):
    rng = random.Random(1)
    t = synth.reflow(ws, name, rng)
    b, e = M.basic(t), M.entropies(t)
    return dict(words=len(ws), h1=e["h1"], h2=e["h2"], rigidity=M.position_rigidity(t),
                sd_len=float(b["sd_len"]), mean_len=float(b["mean_len"]),
                B_in=LB.b_in(list(t.lines), rng, 100),
                order_gain=M.h2_null_shuffled_units(t, random.Random(1), 5)[0] - e["h2"])


def verdict(m, pts, sig, thr):
    dist = min((m["h2"] - p) / s for p, s in zip(pts, sig))
    m.update(h2_min_sigma_below=float(dist),
             holds=bool(dist <= 3 and m["order_gain"] >= 1.2 and m["B_in"] >= thr))
    return m


def run210(args):
    code, rule, n = args
    ws = synth.ordered_script([list(w) for w in synth.load_words(code)[:n]], rule)
    return code, rule, measure_words(ws, code)


def h210():
    n = len(voy_text.build("eva").words)
    point, sigma = TS.reference()
    thr = point["B_in"] - 3 * sigma["B_in"]
    with ProcessPoolExecutor() as ex:
        res = list(ex.map(run210, [(c, r, n) for c in SW.CODES for r in RULES]))
    refs = {}
    out = dict(instances=[])
    for code, rule, m in res:
        if m["words"] not in refs:
            refs[m["words"]] = SW.voy_ref(False, m["words"])
        out["instances"].append(dict(plaintext=code, rule=rule, **verdict(m, *refs[m["words"]], thr)))
    out["H210_exploration"] = any(x["holds"] for x in out["instances"])
    (ROOT / "results/h210.json").write_text(json.dumps(out, indent=1))
    for x in out["instances"]:
        print(f"{x['plaintext']:12s} {x['rule']:9s} h2={x['h2']:.3f} ({x['h2_min_sigma_below']:+.1f}σ) gain={x['order_gain']:.2f} rig={x['rigidity']:.3f} B={x['B_in']:.3f} holds={x['holds']}")
    print(out["H210_exploration"])


def adjacent_effect(pages, rng, n_perm=30):
    """mean ned of adjacent mid words minus the mean under permutation within (page, length)."""
    def stat(pg):
        return [ned(a, b) for p in pg for ln in p for a, b in zip(ln[1:-1], ln[2:-1])]
    obs = float(np.mean(stat(pages)))
    null = []
    for _ in range(n_perm):
        new = []
        for p in pages:
            slots = defaultdict(list)
            for i, ln in enumerate(p):
                for j in range(1, len(ln) - 1):
                    slots[len(ln[j])].append((i, j))
            q = [list(ln) for ln in p]
            for pos in slots.values():
                vals = [p[i][j] for i, j in pos]
                rng.shuffle(vals)
                for (i, j), v in zip(pos, vals):
                    q[i][j] = v
            new.append(q)
        null.append(np.mean(stat(new)))
    return dict(effect=obs - float(np.mean(null)), z=(obs - float(np.mean(null))) / float(np.std(null)))


def run211(args):
    q, mu, seed, n = args
    rng = random.Random(1000 * seed + int(q * 100) + int(mu * 10))
    pages = synth.chain_lines(n, rng, q=q, mu=mu)
    upages = [[[tuple(units(w, "eva")) for w in ln] for ln in p] for p in pages]
    r = LB.ratio(upages, seed)
    la = SL.line_above(pages[:100], 50, random.Random(131))
    t = M.Text("c", [ln for p in upages for ln in p])
    b = M.basic(t)
    return dict(q=q, mu=mu, seed=seed, B_in=r["B_in"], R=r["R"], above_effect=la["effect"], above_z=la["z"],
                adjacent=adjacent_effect(pages[:100], random.Random(7)),
                h2=M.entropies(t)["h2"], rigidity=M.position_rigidity(t), sd_len=float(b["sd_len"]),
                mean_len=float(b["mean_len"]),
                holds=bool(r["B_in"] >= 0.144 and r["R"] <= 0.30 and la["z"] <= -3))


def h211():
    n = len(voy_text.build("eva").words)
    jobs = [(q, mu, s, n) for q in (0.25, 0.5, 0.75) for mu in (0.5, 1.0) for s in (1, 2, 3)]
    with ProcessPoolExecutor() as ex:
        res = list(ex.map(run211, jobs))
    t = voy_text.build("eva")
    vp = defaultdict(list)
    for ln, m in zip(t.lines, t.meta):
        vp[m["page"]].append(["".join(w) for w in ln])
    out = dict(instances=res, voynich_adjacent=adjacent_effect(list(vp.values()), random.Random(7)))
    grid = defaultdict(list)
    for x in res:
        grid[(x["q"], x["mu"])].append(x["holds"])
    out["grid_holds"] = {f"q={k[0]},mu={k[1]}": all(v) for k, v in grid.items()}
    out["H211_holds"] = any(out["grid_holds"].values())
    (ROOT / "results/h211.json").write_text(json.dumps(out, indent=1))
    for x in res:
        print(f"q={x['q']} mu={x['mu']} s={x['seed']} B={x['B_in']:.3f} R={x['R']:.3f} above={x['above_effect']:.4f} z={x['above_z']:.1f} adj={x['adjacent']['effect']:.4f} z={x['adjacent']['z']:.1f} h2={x['h2']:.2f} rig={x['rigidity']:.3f} holds={x['holds']}")
    print("voynich adjacent", out["voynich_adjacent"], out["grid_holds"], out["H211_holds"])


def h212():
    import regex
    from pypinyin import Style, lazy_pinyin
    han = regex.compile(r"\p{Han}+")
    syl = []
    for ch in range(1, 7):
        f = ROOT / f"data/raw/corpora/cmn_pinyin/raw/sanguo_{ch:03d}.json"
        rev = json.loads(f.read_text(encoding="utf-8"))["query"]["pages"][0]["revisions"][0]
        for par in rev["slots"]["main"]["content"].splitlines():
            if par.startswith("{{Novel") or par.startswith("[[") or par.startswith("{{footer"):
                continue
            for run in han.findall(par):                     # sandhi within punctuation-free runs
                syl.extend(lazy_pinyin(run, style=Style.TONE3, neutral_tone_with_five=True, tone_sandhi=True))
    point, sigma = TS.reference()
    thr = point["B_in"] - 3 * sigma["B_in"]
    pts, sig = SW.voy_ref(False, len(syl))
    out = {}
    for name, ws in (("tone_final", [list(s) for s in syl]),
                     ("tone_initial", [[s[-1]] + list(s[:-1]) for s in syl])):
        out[name] = verdict(measure_words(ws, name), pts, sig, thr)
        print(name, {k: round(v, 3) if isinstance(v, float) else v for k, v in out[name].items()})
    out["H212_holds"] = any(v["holds"] for v in out.values())
    (ROOT / "results/h212.json").write_text(json.dumps(out, indent=1))
    print(out["H212_holds"])


if __name__ == "__main__":
    {"h210": h210, "h211": h211, "h212": h212}[sys.argv[1]]()
