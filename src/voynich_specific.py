"""Phase 3: Voynich-specific baseline checks (exploration set), each with a null model.

1. Label vocabulary vs. running text: share of label tokens whose word form also occurs in
   paragraph text; null = same number of paragraph tokens drawn at random, share occurring in
   the *remaining* paragraph text (1,000 draws).
2. Paragraph-initial gallows: share of paragraph-first words that begin with a gallows
   (k t p f, benched cth ckh cph cfh, also after a q/o/y/s/d prefix is NOT counted) vs.
   other line-initial words; null = permute which lines are paragraph-initial (10,000).
3. Word length of labels vs. paragraph words (Mann-Whitney).
Output: results/voynich_specific.json
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import mannwhitneyu

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
rng = random.Random(20261202)
GALLOWS = ("k", "t", "p", "f", "cth", "ckh", "cph", "cfh")


def main():
    df = corpus.load(include_holdout=False, clean_only=True)
    par = df[df.locus_generic == "paragraph"]
    lab = df[df.locus_generic == "label"]
    pc = Counter(par.word)
    obs = np.mean([pc[w] > 0 for w in lab.word])
    pw = list(par.word)
    null = []
    for _ in range(1000):
        idx = rng.sample(range(len(pw)), len(lab))
        sub = Counter(pw[i] for i in idx)
        rest = pc - sub
        null.append(np.mean([rest[pw[i]] > 0 for i in idx]))
    null = np.array(null)
    res = {"labels_in_text": dict(label_tokens=len(lab), label_types=lab.word.nunique(),
                                  obs_share=float(obs), null_mean=float(null.mean()), null_sd=float(null.std()),
                                  z=float((obs - null.mean()) / null.std()),
                                  p_lower=float((1 + (null <= obs).sum()) / 1001))}
    u = mannwhitneyu(lab.word.str.len(), par.word.str.len())
    res["label_length"] = dict(label_mean=float(lab.word.str.len().mean()), par_mean=float(par.word.str.len().mean()),
                               mw_p=float(u.pvalue))
    first = par[par.word_index == 0].copy()
    first["gal"] = first.word.str.startswith(GALLOWS)
    is_ps = first.par_start_line.values
    g = first.gal.values
    obs_ps, obs_other = g[is_ps].mean(), g[~is_ps].mean()
    diffs = []
    for _ in range(10_000):
        perm = np.array(rng.sample(list(is_ps), len(is_ps)))
        diffs.append(g[perm].mean() - g[~perm].mean())
    diffs = np.array(diffs)
    d_obs = obs_ps - obs_other
    res["paragraph_initial_gallows"] = dict(par_initial_lines=int(is_ps.sum()), other_lines=int((~is_ps).sum()),
                                            share_par_initial=float(obs_ps), share_other_line_initial=float(obs_other),
                                            share_all_words=float(par.word.str.startswith(GALLOWS).mean()),
                                            diff=float(d_obs), null_sd=float(diffs.std()),
                                            p=float((1 + (diffs >= d_obs).sum()) / 10_001))
    (ROOT / "results/voynich_specific.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
