"""Phase 3: text metrics, identical for the Voynich text, natural and synthetic corpora.

A text is a list of lines; a line is a list of words; a word is a tuple of units (the
tokenisation is applied before, see voytok.units / units_for()). Optional per-line
metadata ('page', 'par_start') is used by positional and drift metrics.

Every metric that claims an effect comes with a null model (permutation), returned as
(observed, null mean, null sd, z, p). p-values are one-sided empirical (+1 smoothing).
Entropy values depend on text length: compare texts only at equal length (truncate()).
"""
from __future__ import annotations

import math
import random
import re
from collections import Counter
from dataclasses import dataclass, field

import numpy as np
from rapidfuzz.distance import Levenshtein

SEP = "_"  # word separator symbol in unit streams


@dataclass
class Text:
    name: str
    lines: list[list[tuple[str, ...]]]
    meta: list[dict] = field(default_factory=list)   # per line: page, par_start, ...

    @property
    def words(self):
        return [w for ln in self.lines for w in ln]


def truncate(t: Text, n_words: int) -> Text:
    """First n_words words (whole lines; the last line is cut)."""
    out, meta, k = [], [], 0
    for i, ln in enumerate(t.lines):
        if k >= n_words:
            break
        take = ln[: n_words - k]
        out.append(take)
        meta.append(t.meta[i] if t.meta else {})
        k += len(take)
    return Text(t.name, out, meta)


# ---------------------------------------------------------------- basic / lexical

def _H(counter: Counter) -> float:
    n = sum(counter.values())
    return -sum(c / n * math.log2(c / n) for c in counter.values() if c)


def basic(t: Text) -> dict:
    ws = t.words
    lens = np.array([len(w) for w in ws])
    c = Counter(ws)
    return dict(tokens=len(ws), types=len(c), mean_len=lens.mean(), sd_len=lens.std(),
                skew_len=float(((lens - lens.mean()) ** 3).mean() / lens.std() ** 3),
                len_dist={int(k): v / len(ws) for k, v in sorted(Counter(lens).items())},
                hapax_share_types=sum(1 for v in c.values() if v == 1) / len(c))


def msttr(t: Text, window: int = 1000) -> float:
    """Mean segmental type-token ratio over non-overlapping windows (length-robust TTR)."""
    ws = t.words
    vals = [len(set(ws[i:i + window])) / window for i in range(0, len(ws) - window + 1, window)]
    return float(np.mean(vals)) if vals else float("nan")


def zipf(t: Text, max_rank: int = 1000) -> dict:
    f = np.array(sorted(Counter(t.words).values(), reverse=True), float)[:max_rank]
    r = np.arange(1, len(f) + 1)
    x, y = np.log10(r), np.log10(f)
    slope, icpt = np.polyfit(x, y, 1)
    pred = slope * x + icpt
    r2 = 1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    return dict(zipf_slope=float(slope), zipf_r2=float(r2))


# ---------------------------------------------------------------- entropy

def unit_stream(t: Text, with_sep: bool = True) -> list[str]:
    s = []
    for w in t.words:
        s.extend(w)
        if with_sep:
            s.append(SEP)
    return s


def entropies(t: Text, with_sep: bool = True) -> dict:
    """h0 = log2 |alphabet|, h1 = unigram entropy, h2 = conditional H(X_n | X_n-1),
    plug-in estimates on the unit stream (word separator as a symbol if with_sep)."""
    s = unit_stream(t, with_sep)
    uni = Counter(s)
    bi = Counter(zip(s, s[1:]))
    h1 = _H(uni)
    h2 = _H(bi) - _H(Counter(s[:-1]))
    return dict(h0=math.log2(len(uni)), h1=h1, h2=h2, n_units=len(s), alphabet=len(uni))


def h2_null_shuffled_units(t: Text, rng: random.Random, n: int = 20) -> tuple[float, float]:
    """h2 after shuffling units within each word (keeps unit frequencies and word lengths,
    destroys within-word order). Returns (mean, sd)."""
    vals = []
    for _ in range(n):
        lines = [[tuple(rng.sample(w, len(w))) for w in ln] for ln in t.lines]
        vals.append(entropies(Text("", lines))["h2"])
    return float(np.mean(vals)), float(np.std(vals))


# ---------------------------------------------------------------- positional

def _kl(p: Counter, q: Counter, alpha: float = 0.5) -> float:
    keys = set(p) | set(q)
    np_, nq = sum(p.values()) + alpha * len(keys), sum(q.values()) + alpha * len(keys)
    return sum(((p[k] + alpha) / np_) * math.log2(((p[k] + alpha) / np_) / ((q[k] + alpha) / nq)) for k in keys)


def positional(t: Text, rng: random.Random, n_perm: int = 200) -> dict:
    """Is the first unit of line-initial words / last unit of line-final words distributed
    differently from all words? KL divergence vs. a null in which words are permuted
    within each line (so line position carries no information)."""
    def stats(lines):
        first_li = Counter(ln[0][0] for ln in lines if ln and ln[0])
        last_lf = Counter(ln[-1][-1] for ln in lines if ln and ln[-1])
        first_all = Counter(w[0] for ln in lines for w in ln if w)
        last_all = Counter(w[-1] for ln in lines for w in ln if w)
        len_li = np.mean([len(ln[0]) for ln in lines if ln])
        len_rest = np.mean([len(w) for ln in lines for w in ln[1:]] or [np.nan])
        return _kl(first_li, first_all), _kl(last_lf, last_all), len_li - len_rest
    obs = stats(t.lines)
    nulls = np.array([stats([rng.sample(ln, len(ln)) for ln in t.lines]) for _ in range(n_perm)])
    out = {}
    for i, name in enumerate(["kl_line_initial", "kl_line_final", "len_diff_line_initial"]):
        mu, sd = nulls[:, i].mean(), nulls[:, i].std()
        p = (1 + (np.abs(nulls[:, i] - mu) >= abs(obs[i] - mu)).sum()) / (1 + n_perm)
        out[name] = dict(obs=float(obs[i]), null_mean=float(mu), null_sd=float(sd),
                         z=float((obs[i] - mu) / sd) if sd else float("nan"), p=float(p))
    return out


# ---------------------------------------------------------------- repetition / similarity

def neighbours(t: Text, rng: random.Random, n_perm: int = 200, scope: str = "page") -> dict:
    """Adjacent identical words and normalised edit distance to the previous word, vs. a null
    that permutes words within each page (scope='page') or the whole text."""
    def groups(lines, meta):
        if scope == "page" and meta and "page" in meta[0]:
            g = {}
            for ln, m in zip(lines, meta):
                g.setdefault(m["page"], []).append(ln)
            return list(g.values())
        return [lines]

    def stat(seq):
        rep = sum(a == b for a, b in zip(seq, seq[1:])) / max(len(seq) - 1, 1)
        ed = np.mean([Levenshtein.normalized_distance(a, b) for a, b in zip(seq, seq[1:])])
        return rep, ed

    grp = groups(t.lines, t.meta)
    seqs = [[w for ln in g for w in ln] for g in grp]
    def agg(ss):
        reps, eds, n = 0.0, 0.0, 0
        for s in ss:
            if len(s) < 2:
                continue
            r, e = stat(s)
            reps += r * (len(s) - 1)
            eds += e * (len(s) - 1)
            n += len(s) - 1
        return reps / n, eds / n
    obs = agg(seqs)
    nulls = np.array([agg([rng.sample(s, len(s)) for s in seqs]) for _ in range(n_perm)])
    out = {}
    for i, name in enumerate(["adjacent_repeat_rate", "adjacent_norm_edit_dist"]):
        mu, sd = nulls[:, i].mean(), nulls[:, i].std()
        # one-sided: repeats higher than chance, edit distance lower than chance
        extreme = (nulls[:, i] >= obs[i]) if i == 0 else (nulls[:, i] <= obs[i])
        out[name] = dict(obs=float(obs[i]), null_mean=float(mu), null_sd=float(sd),
                         z=float((obs[i] - mu) / sd) if sd else float("nan"),
                         p=float((1 + extreme.sum()) / (1 + n_perm)))
    return out


# ---------------------------------------------------------------- within-word structure

def position_rigidity(t: Text) -> float:
    """Normalised mutual information between a unit and its position class within the word
    (single / initial / medial / final): I(unit; pos) / H(unit). 0 = position-free,
    1 = every unit occurs in one position class only."""
    pairs = Counter()
    for w in t.words:
        n = len(w)
        for i, u in enumerate(w):
            pos = "S" if n == 1 else ("I" if i == 0 else ("F" if i == n - 1 else "M"))
            pairs[(u, pos)] += 1
    cu, cp = Counter(), Counter()
    for (u, pos), c in pairs.items():
        cu[u] += c
        cp[pos] += c
    hu, hp, hup = _H(cu), _H(cp), _H(pairs)
    return (hu + hp - hup) / hu if hu else float("nan")


ZATTERA = re.compile(r"^[qsd]?[oy]?[lr]?[kptf]?[SC]?[KPTF]?[eEB]?[sd]?[oa]?[iJU]?[dlrmn]?y?$")


def to_slot_alphabet(eva: str) -> str | None:
    """EVA -> Zattera's Slot alphabet (Zattera 2022, CEUR-WS Vol-3313 paper 10; rules
    re-implemented from the published v4j SlotAlphabet.fromEva). None if unreadable."""
    s = eva
    for a, b in [("ckh", "K"), ("cfh", "F"), ("cth", "T"), ("cph", "P"), ("ch", "C"), ("sh", "S"),
                 ("eee", "B"), ("ee", "E"), ("iii", "U"), ("ii", "J")]:
        s = s.replace(a, b)
    if re.search(r"[chgvxujbz?']", s) or re.search(r"[^a-zA-Z]", s):
        return None
    return s


def slot_coverage(words_eva: list[str]) -> dict:
    """Share of readable tokens / types that fit Zattera's 12-slot model (single part)."""
    conv = [to_slot_alphabet(w) for w in words_eva]
    ok = [c for c in conv if c is not None]
    fit = [bool(ZATTERA.match(c)) for c in ok]
    types = {c for c in ok}
    return dict(readable_tokens=len(ok), slot_token_share=float(np.mean(fit)) if ok else float("nan"),
                slot_type_share=float(np.mean([bool(ZATTERA.match(c)) for c in types])) if types else float("nan"))


def neighbours_medial(t: Text, rng: random.Random, n_perm: int = 200, by_length: bool = False) -> dict:
    """R-1: adjacent pairs within a line, both words neither first nor last of the line
    (lines with >= 4 words); null permutes medial words within the page and puts them back
    into the medial slots. Returns obs and null_mean for repeat rate and normalised edit distance."""
    pages = {}
    for ln, m in zip(t.lines, t.meta or [{}] * len(t.lines)):
        if len(ln) >= 4:
            pages.setdefault(m.get("page", "all"), []).append(ln[1:-1])

    def stat(page_lines):
        rep = ed = n = 0
        for mids in page_lines:
            for a, b in zip(mids, mids[1:]):
                rep += a == b
                ed += Levenshtein.normalized_distance(a, b)
                n += 1
        return rep, ed, n
    def agg(pg):
        r = e = n = 0
        for lines in pg.values():
            a, b, c = stat(lines)
            r, e, n = r + a, e + b, n + c
        return r / n, e / n
    obs = agg(pages)
    nulls = []
    for _ in range(n_perm):
        perm = {}
        for p, lines in pages.items():
            if by_length:  # R-2: permute only among words of equal length (keeps each line's length sequence)
                slots = {}
                for li, ln in enumerate(lines):
                    for wi, w in enumerate(ln):
                        slots.setdefault(len(w), []).append((li, wi))
                out = [list(ln) for ln in lines]
                for L, pos in slots.items():
                    ws = [lines[li][wi] for li, wi in pos]
                    rng.shuffle(ws)
                    for (li, wi), w in zip(pos, ws):
                        out[li][wi] = w
            else:
                flat = [w for ln in lines for w in ln]
                rng.shuffle(flat)
                out, k = [], 0
                for ln in lines:
                    out.append(flat[k:k + len(ln)])
                    k += len(ln)
            perm[p] = out
        nulls.append(agg(perm))
    nulls = np.array(nulls)
    return dict(rep_obs=obs[0], rep_null=float(nulls[:, 0].mean()), ed_obs=obs[1], ed_null=float(nulls[:, 1].mean()))
