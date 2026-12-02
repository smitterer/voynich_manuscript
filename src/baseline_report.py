"""Phase 3: baseline statistics for the Voynich text (exploration set) and comparison texts.

Usage: uv run python -I src/baseline_report.py [--quick]
Writes results/baseline_metrics.csv, results/baseline_subsets.csv, results/baseline_report.md
(text sections are filled in by hand after reading the numbers) and figures/*.png.

Comparability rules:
- all comparison texts are truncated to the same number of words as the Voynich text
  (N_VOY); texts shorter than that are flagged (entropy and TTR depend on length);
- Voynich subsets are compared at a common subset size N_SUB (first N_SUB words), and the
  full text is additionally cut into N_SUB-word chunks to give the spread expected from
  size alone;
- every effect claimed for the Voynich text has a permutation null (metrics.py).
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metrics as M  # noqa: E402
import synth  # noqa: E402
import voy_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261202
N_SUB = 2500
NATURAL = sorted(f.stem for f in (ROOT / "data/corpora").glob("*.txt"))  # codes as delivered
PLAINTEXT_FOR_CIPHERS = [c for c in ("lat", "la", "ita", "it") if (ROOT / f"data/corpora/{c}.txt").exists()]


def row(t: M.Text, rng: random.Random, kind: str, eva_words=None, n_perm=200) -> dict:
    b = M.basic(t)
    e = M.entropies(t)
    e_in = M.entropies(t, with_sep=False)
    h2n, _ = M.h2_null_shuffled_units(t, rng, 5)
    pos = M.positional(t, rng, n_perm)
    nb = M.neighbours(t, rng, n_perm)
    r = dict(text=t.name, kind=kind, tokens=b["tokens"], types=b["types"], msttr=M.msttr(t),
             hapax_types=b["hapax_share_types"], mean_len=b["mean_len"], sd_len=b["sd_len"],
             skew_len=b["skew_len"], **M.zipf(t), h0=e["h0"], h1=e["h1"], h2=e["h2"],
             h2_inword=e_in["h2"], h2_shuffled=h2n, h2_ratio=e["h2"] / h2n, alphabet=e["alphabet"],
             rigidity=M.position_rigidity(t))
    for k, v in {**pos, **nb}.items():
        r[k] = v["obs"]
        r[k + "_z"] = v["z"]
        r[k + "_p"] = v["p"]
    if eva_words is not None:
        r.update(M.slot_coverage(eva_words))
    return r


def comparison_texts(rng, n_words):
    out = []
    srcs = json.loads((ROOT / "data/corpora/SOURCES.json").read_text()) if (ROOT / "data/corpora/SOURCES.json").exists() else []
    for lang in NATURAL:
        f = ROOT / f"data/corpora/{lang}.txt"
        if not f.exists():
            continue
        ws = synth.load_words(lang)
        short = len(ws) < n_words
        t = synth.reflow([list(w) for w in ws[:n_words]], f"nat:{lang}", rng)
        out.append((t, "natural" + (" (short)" if short else ""), None))
    # lat_abbr keeps its real manuscript lines: the only fair reference for line-position effects
    if (ROOT / "data/corpora/lat_abbr.txt").exists():
        mlines = []
        for i, line in enumerate((ROOT / "data/corpora/lat_abbr.txt").read_text(encoding="utf-8").splitlines()):
            ws = [tuple(x) for x in (synth.normalise_word(w) for w in line.split()) if x]
            if ws:
                mlines.append(ws)
        t = M.truncate(M.Text("nat:lat_abbr[ms-lines]", mlines,
                              [dict(page=f"p{i // 30}") for i in range(len(mlines))]), n_words)
        out.append((t, "natural", None))
    for lang in PLAINTEXT_FOR_CIPHERS:
        ws = [list(w) for w in synth.load_words(lang)]
        gens = {
            "substitution": synth.substitution(ws, rng),
            "homophonic": synth.homophonic(ws, rng),
            "verbose": synth.verbose(ws, rng),
            "naibbe": synth.naibbe(ws, rng),
            "abjad": synth.abjad(ws),
            "syllables": synth.syllables(ws, n_words, rng),
        }
        if lang in ("la", "lat"):
            gens["abbreviated"] = synth.abbreviated(ws)
        for g, wl in gens.items():
            t = synth.reflow(wl[:n_words], f"syn:{g}({lang})", rng)
            evaw = ["".join(w) for w in wl[:n_words]] if g in ("verbose", "naibbe") else None
            out.append((t, "synthetic", evaw))
    vt = voy_text.build("eva")
    seed = [["".join(w) for w in ln] for ln in vt.lines[:20]]
    tl = synth.timm_like(seed, n_words, rng)
    out.append((M.Text("syn:timm_like", [[tuple(w) for w in ln] for ln in tl],
                       [dict(page=f"p{i // 30}") for i in range(len(tl))]), "synthetic",
                [w for ln in tl for w in ln]))
    rg = synth.rugg_grille(n_words, rng, synth.voynich_affixes())
    out.append((synth.reflow([list(w) for w in rg], "syn:rugg_grille", rng), "synthetic", rg))
    return out


def main():
    quick = "--quick" in sys.argv
    rng = random.Random(SEED)
    n_perm = 50 if quick else 200
    rows = []
    for scheme in ["eva", "glyph"]:
        for comma in [True, False]:
            t = voy_text.build(scheme, comma_is_space=comma,
                               name=f"Voynich[{scheme}{'' if comma else ',merged'}]")
            evaw = ["".join(w) for w in t.words] if scheme == "eva" else None
            rows.append(row(t, rng, "voynich", evaw, n_perm))
    n_voy = rows[0]["tokens"]
    for t, kind, evaw in comparison_texts(rng, n_voy):
        rows.append(row(t, rng, kind, evaw, n_perm))
        print("done", t.name, flush=True)
    df = pd.DataFrame(rows)
    (ROOT / "results").mkdir(exist_ok=True)
    df.to_csv(ROOT / "results/baseline_metrics.csv", index=False)

    # subsets of the Voynich text at common size, plus size-only spread from chunks
    subsets = {"Currier A": {"currier": "A"}, "Currier B": {"currier": "B"},
               "Herbal": {"section": "Herbal"}, "Balneo": {"section": "Balneo"},
               "Rezepte": {"section": "Rezepte"}, "Pharma": {"section": "Pharma"},
               "Hand 1": {"hand": "1"}, "Hand 2": {"hand": "2"}, "Hand 3": {"hand": "3"}, "Hand 4": {"hand": "4"}}
    srows = []
    for scheme in ["eva", "glyph"]:
        for name, flt in subsets.items():
            t = voy_text.build(scheme, subset=flt, name=f"{name}[{scheme}]")
            if len(t.words) < N_SUB:
                print("skip (too small)", name, len(t.words))
                continue
            # random whole lines (seeded) up to N_SUB words: first-N truncation made overlapping
            # subsets (Currier A / Herbal / Hand 1 all start on f1r) identical — fixed 2026-12-02
            idx = list(range(len(t.lines)))
            rng.shuffle(idx)
            keep, k = [], 0
            for i in idx:
                if k >= N_SUB:
                    break
                keep.append(i)
                k += len(t.lines[i])
            keep.sort()
            ts = M.Text(t.name, [t.lines[i] for i in keep], [t.meta[i] for i in keep])
            r = row(M.truncate(ts, N_SUB), rng, "subset", None, n_perm)
            r.update(subset=name, scheme=scheme, full_tokens=len(t.words))
            srows.append(r)
        # locus types (labels are few: full size, flagged)
        for loc in ["label", "circular"]:
            t = voy_text.build(scheme, locus=loc, name=f"{loc}[{scheme}]")
            r = row(t, rng, "locus", None, n_perm)
            r.update(subset=loc, scheme=scheme, full_tokens=len(t.words))
            srows.append(r)
        full = voy_text.build(scheme)
        ws = full.words
        for k in range(0, len(ws) - N_SUB + 1, N_SUB):
            chunk = M.truncate(M.Text("", [[w] for w in ws[k:k + N_SUB]]), N_SUB)
            e = M.entropies(chunk)
            srows.append(dict(text=f"chunk{k // N_SUB}[{scheme}]", kind="chunk", subset="size-null",
                              scheme=scheme, h1=e["h1"], h2=e["h2"], msttr=M.msttr(chunk),
                              mean_len=M.basic(chunk)["mean_len"]))
    pd.DataFrame(srows).to_csv(ROOT / "results/baseline_subsets.csv", index=False)
    print(df[["text", "kind", "tokens", "msttr", "zipf_slope", "mean_len", "h1", "h2", "h2_ratio",
              "rigidity"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
