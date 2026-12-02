"""Iteration 2: confirmatory HOLDOUT tests of H-061..H-067 (= Fable proposals F-02, F-03, F-04,
F-07, F-08, F-09, F-10), registered in hypotheses.md (commit 49ee47e). Definitions follow
results/fable_proposals/hypotheses_proposed.md. 1,000 permutations; Holm over the 7 hypotheses
(each hypothesis' decisive p = the p-value its falsification hinges on; see code).
Output: results/fable_holdout.json
"""
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from rapidfuzz.distance import Levenshtein
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
NP = 1000
rng = random.Random(20261203)
ned = Levenshtein.normalized_distance


def mi(pairs):
    n = len(pairs)
    cxy, cx, cy = Counter(pairs), Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    return sum(c / n * math.log2((c / n) / ((cx[x] / n) * (cy[y] / n))) for (x, y), c in cxy.items())


def zp(obs, null, lower=False):
    null = np.array(null)
    z = (obs - null.mean()) / null.std() if null.std() else float("nan")
    p = (1 + ((null <= obs) if lower else (null >= obs)).sum()) / (1 + len(null))
    return float(z), float(p), float(null.mean())


def load():
    df = corpus.load(only_holdout=True, clean_only=True)
    df = df[df.locus_generic == "paragraph"]
    lines = []
    for (page, ln), g in df.groupby(["page", "line_num"], sort=False):
        g = g.sort_values("word_index")
        lines.append(dict(page=page, line=ln, par=int(g.par_index.iloc[0]), lip=int(g.line_in_par.iloc[0]),
                          currier=g.currier.iloc[0], hand=g.hand.iloc[0],
                          eva=list(g.word), gl=[s.split() for s in g.glyph]))
    return lines


def perm_page_len(lines):
    """N-page×len: mid words permuted within (page, glyph length); returns new mid-word lists."""
    slots = defaultdict(list)
    for i, L in enumerate(lines):
        for j in range(1, len(L["eva"]) - 1):
            slots[(L["page"], len(L["gl"][j]))].append((i, j))
    mids = [[(L["eva"][j], L["gl"][j]) for j in range(1, len(L["eva"]) - 1)] for L in lines]
    for pos in slots.values():
        vals = [(lines[i]["eva"][j], lines[i]["gl"][j]) for i, j in pos]
        rng.shuffle(vals)
        for (i, j), v in zip(pos, vals):
            mids[i][j - 1] = v
    return mids


def h061(lines):
    out = {}
    for lang in ["A", "B"]:
        L = [x for x in lines if x["currier"] == lang and len(x["eva"]) >= 4]
        mids = [[(x["eva"][j], x["gl"][j]) for j in range(1, len(x["eva"]) - 1)] for x in L]
        def stat(ms, k):
            d, sf, n, m = 0.0, 0, 0, 0
            for ws in ms:
                for a, b in zip(ws, ws[k:]):
                    d += ned(a[0], b[0])
                    n += 1
                    if a[0] != b[0]:
                        sf += a[1][0] == b[1][0]
                        m += 1
            return d / n, sf / max(m, 1)
        obs = {k: stat(mids, k) for k in (1, 2)}
        nulls = {1: [], 2: []}
        for _ in range(NP):
            pm = perm_page_len(L)
            for k in (1, 2):
                nulls[k].append(stat(pm, k))
        res = {}
        for k in (1, 2):
            nd = np.array(nulls[k])
            res[f"lag{k}"] = dict(ned_obs=obs[k][0], ned_null=float(nd[:, 0].mean()),
                                  ned_z=float((obs[k][0] - nd[:, 0].mean()) / nd[:, 0].std()),
                                  ned_p=float((1 + (nd[:, 0] <= obs[k][0]).sum()) / (1 + NP)),
                                  samefirst_obs=obs[k][1], samefirst_null=float(nd[:, 1].mean()))
        res["delta_lag2_minus_lag1"] = (res["lag2"]["ned_obs"] - res["lag2"]["ned_null"]) - (res["lag1"]["ned_obs"] - res["lag1"]["ned_null"])
        res["n_lines"] = len(L)
        out[lang] = res
    falsified = any(out[l]["delta_lag2_minus_lag1"] >= 0 or abs(out[l]["lag2"]["ned_z"]) < 3 for l in out)
    decisive_p = max(out[l]["lag2"]["ned_p"] for l in out)
    return dict(per_language=out, falsified=falsified, decisive_p=decisive_p)


def h062(lines):
    L = [x for x in lines if len(x["gl"]) >= 4]
    seqs = [[g for g in x["gl"][1:-1]] for x in L]
    def pairs(ss):
        return [(a[-1], b[0]) for s in ss for a, b in zip(s, s[1:])]
    obs = mi(pairs(seqs))
    null = []
    for _ in range(NP):
        ps = []
        for s in seqs:
            firsts = [w[0] for w in s[1:]]
            rng.shuffle(firsts)
            ps.extend((a[-1], f) for a, f in zip(s, firsts))
        null.append(mi(ps))
    z, p, nm = zp(obs, null)
    by_hand = {}
    for h in sorted({x["hand"] for x in L}):
        ss = [s for s, x in zip(seqs, L) if x["hand"] == h]
        if len(pairs(ss)) >= 500:
            by_hand[h] = dict(pairs=len(pairs(ss)), mi=mi(pairs(ss)))
    return dict(n_pairs=len(pairs(seqs)), mi_obs=obs, mi_null=nm, excess=obs - nm, z=z, p=p, by_hand=by_hand,
                falsified=(obs - nm) < 0.05, decisive_p=p)


def h063(lines):
    by_key = {(x["page"], x["line"]): x for x in lines}
    trans = []
    for x in lines:
        nxt = by_key.get((x["page"], x["line"] + 1))
        if nxt and nxt["par"] == x["par"] and len(x["gl"]) >= 2 and len(nxt["gl"]) >= 2:
            trans.append((x["page"], x["gl"][-1][-1], nxt["gl"][0][0]))
    obs = mi([(a, b) for _, a, b in trans])
    byp = defaultdict(list)
    for i, (p, _, _) in enumerate(trans):
        byp[p].append(i)
    null = []
    for _ in range(NP):
        firsts = [b for _, _, b in trans]
        for idx in byp.values():
            vals = [firsts[i] for i in idx]
            rng.shuffle(vals)
            for i, v in zip(idx, vals):
                firsts[i] = v
        null.append(mi([(a, f) for (_, a, _), f in zip(trans, firsts)]))
    z, p, nm = zp(obs, null)
    excess = obs - nm
    return dict(n_transitions=len(trans), mi_obs=obs, mi_null=nm, excess=excess, z=z, p=p,
                falsified=bool(excess >= 0.05 and z >= 3), decisive_p=p)


def h064(lines):
    pars = defaultdict(list)
    for x in lines:
        pars[(x["page"], x["par"])].append(x)
    pars = {k: sorted(v, key=lambda r: r["line"]) for k, v in pars.items()}
    pars = {k: v[1:] for k, v in pars.items() if len(v) - 1 >= 5}  # lines 2..n, >= 5 such lines

    def score(plines, D):
        vals = []
        for i in range(D, len(plines)):
            src = plines[i]["eva"][1:-1]
            tgt = plines[i - D]["eva"]
            if len(src) >= 2 and len(tgt) >= 4:
                vals.append(np.mean([min(ned(w, t) for t in tgt[1:-1] or tgt) for w in src]))
        return vals
    res = {}
    for D in (1, 4):
        obs = np.mean([v for pl in pars.values() for v in score(pl, D)])
        null = []
        for _ in range(NP):
            vs = []
            for pl in pars.values():
                pl2 = pl[:]
                rng.shuffle(pl2)
                vs.extend(score(pl2, D))
            null.append(np.mean(vs))
        z, p, nm = zp(obs, null, lower=True)
        res[f"D{D}"] = dict(obs=float(obs), null=nm, effect=float(obs - nm), z=z, p=p)
    falsified = abs(res["D1"]["z"]) < 3 or res["D4"]["effect"] <= res["D1"]["effect"]
    return dict(paragraphs=len(pars), **res, falsified=bool(falsified), decisive_p=res["D1"]["p"])


def h065(lines):
    L = [x for x in lines if len(x["gl"]) >= 8]
    def items(ls, shuffle=False):
        out = []
        for x in ls:
            mids = x["gl"][1:-1]
            if shuffle:
                mids = rng.sample(mids, len(mids))
            n = len(mids)
            for i, w in enumerate(mids):
                out.append((min(2, 3 * i // n), w[0]))
        return out
    it = items(L)
    obs = mi(it)
    null = [mi(items(L, True)) for _ in range(NP)]
    z, p, nm = zp(obs, null)
    sh = [np.mean([f == "sh" for t, f in it if t == k]) for k in (0, 2)]
    d = [np.mean([f == "d" for t, f in it if t == k]) for k in (0, 2)]
    ratio = sh[0] / sh[1] if sh[1] else float("inf")
    return dict(lines=len(L), mi_obs=obs, mi_null=nm, excess=obs - nm, z=z, p=p, sh_left=sh[0], sh_right=sh[1],
                sh_ratio=ratio, d_left=d[0], d_right=d[1],
                falsified=bool((obs - nm) < 0.003 or ratio < 1.2), decisive_p=p)


def h066(lines):
    pars = defaultdict(list)
    for x in lines:
        pars[(x["page"], x["par"])].append(x)
    pars = {k: sorted(v, key=lambda r: r["line"]) for k, v in pars.items() if len(v) >= 3}
    has_pf = lambda w: ("p" in w) or ("f" in w)  # noqa: E731  (covers cph/cfh)
    has_kt = lambda w: ("k" in w) or ("t" in w)  # noqa: E731  (covers ckh/cth)

    def diff(fn, labels_by_par):
        first, mid = [], []
        for k, pl in pars.items():
            for x, lab in zip(pl, labels_by_par[k]):
                ws = x["eva"][1:]
                if not ws:
                    continue
                v = np.mean([fn(w) for w in ws])
                if lab == "first":
                    first.append(v)
                elif lab == "mid":
                    mid.append(v)
        return np.mean(first) - np.mean(mid)
    labels = {k: ["first"] + ["mid"] * (len(pl) - 2) + ["last"] for k, pl in pars.items()}
    out = {}
    for name, fn, lower in [("a_pf", has_pf, False), ("b_kt", has_kt, True)]:
        obs = diff(fn, labels)
        null = [diff(fn, {k: rng.sample(v, len(v)) for k, v in labels.items()}) for _ in range(NP)]
        z, p, nm = zp(obs, null, lower=lower)
        out[name] = dict(diff=float(obs), null=nm, z=z, p=p)
    later = {w for pl in pars.values() for x in pl[1:] for w in x["eva"]}
    toks = [w for pl in pars.values() for w in pl[0]["eva"][1:] if w.count("p") == 1 and "f" not in w]
    def att(rep):
        return float(np.mean([w.replace("p", rep) in later for w in toks])) if toks else float("nan")
    c = {"p->k": att("k"), "p->t": att("t"), "p->d": att("d"), "p->l": att("l"), "p->ch": att("ch"), "delete p": att("")}
    best_ctrl = max(c["p->d"], c["p->l"], c["p->ch"], c["delete p"])
    out["c_attestation"] = dict(n_tokens=len(toks), **c, best_control=best_ctrl)
    ok_a = out["a_pf"]["diff"] >= 0.10
    ok_b = out["b_kt"]["diff"] <= -0.04
    ok_c = c["p->k"] >= best_ctrl + 0.10 and c["p->t"] >= best_ctrl + 0.10
    out.update(paragraphs=len(pars), part_a_ok=bool(ok_a), part_b_ok=bool(ok_b), part_c_ok=bool(ok_c),
               falsified=not (ok_a and ok_b and ok_c), decisive_p=max(out["a_pf"]["p"], out["b_kt"]["p"]))
    return out


def h067(lines):
    res, met = {}, 0
    for lang in ["A", "B"]:
        pages = defaultdict(list)
        for x in lines:
            if x["currier"] == lang and x["lip"] != 1 and len(x["gl"]) >= 3:
                mids = list(zip(x["eva"][1:-1], x["gl"][1:-1]))
                pages[x["page"]].append((x["line"], mids))
        pages = {p: sorted(v) for p, v in pages.items() if len(v) >= 8}
        feats = {"len": lambda m: np.mean([len(g) for _, g in m]),
                 "q": lambda m: np.mean([e.startswith("q") for e, _ in m]),
                 "edy": lambda m: np.mean([e.endswith("edy") for e, _ in m])}
        for fname, fn in feats.items():
            if lang == "A" and fname == "edy":
                continue
            def meancorr(order_fn):
                cs = []
                for v in pages.values():
                    vals = [fn(m) for _, m in v]
                    ranks = order_fn(list(range(len(v))))
                    if np.std(vals) > 0:
                        cs.append(spearmanr(ranks, vals).correlation)
                return float(np.mean(cs)) if cs else float("nan")
            obs = meancorr(lambda r: r)
            null = [meancorr(lambda r: rng.sample(r, len(r))) for _ in range(NP)]
            z, p, nm = zp(obs, null, lower=True)
            thr = -0.08 if fname == "edy" else -0.06
            ok = obs <= thr and z <= -2.5
            met += ok
            res[f"{fname}_{lang}"] = dict(pages=len(pages), corr=obs, null=nm, z=z, p=p, meets=bool(ok))
    enough = all(v["pages"] >= 10 for v in res.values())
    return dict(**res, conditions_met=met, meaningful=enough,
                falsified=(met < 4) if enough else None,
                decisive_p=min(v["p"] for v in res.values()))


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for k, i in enumerate(order):
        run = max(run, min(1.0, ps[i] * (len(ps) - k)))
        adj[i] = run
    return adj


def main():
    lines = load()
    out = {}
    for name, fn in [("H-061", h061), ("H-062", h062), ("H-063", h063), ("H-064", h064),
                     ("H-065", h065), ("H-066", h066), ("H-067", h067)]:
        out[name] = fn(lines)
        print(name, "falsified:", out[name]["falsified"], flush=True)
    keys = list(out)
    for k, a in zip(keys, holm([out[k]["decisive_p"] for k in keys])):
        out[k]["decisive_p_holm"] = a
    (ROOT / "results/fable_holdout.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
