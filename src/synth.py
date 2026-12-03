"""Phase 3: synthetic comparison texts. All generators are seeded and return metrics.Text.

Plaintext-based (input: words of a natural corpus, letters only):
- substitution   one-to-one letter permutation (control: changes nothing statistical)
- homophonic     each letter -> one of k homophones, k proportional to letter frequency
- verbose        each letter -> fixed EVA cluster (1-3 glyphs), clusters ranked by Voynich
                 frequency matched to letter frequency rank; word spaces kept
- naibbe         Greshko 2025 (Cryptologia), re-implemented from the formulas and lookup
                 tables of his supplementary workbook (Zenodo 17219445, CC-BY 4.0)
- abjad          vowels removed
- abbreviated    rule-based Latin scribal abbreviations (subset of common sigla)
Plaintext-free:
- timm_like      simplified self-citation generator in the spirit of Timm & Schinner 2020
                 (copy a word from earlier lines of the page, apply 0-3 similar-glyph
                 substitutions, sometimes add/drop a prefix). NOT a port of their app.
- rugg_grille    Cardan-grille table generator in the spirit of Rugg 2004: a table of
                 prefix/mid/suffix cells, a 3-hole grille slid over it.
- syllables      random words from a syllable inventory (CV/CVC syllables of a corpus).
Degrees of freedom of every generator are listed in GENERATOR_DOF (used in Phase 4).
"""
from __future__ import annotations

import math
import random
import re
import unicodedata
from collections import Counter
from functools import lru_cache
from pathlib import Path

import numpy as np

from metrics import Text

ROOT = Path(__file__).resolve().parents[1]

GENERATOR_DOF = {
    "substitution": "alphabet permutation (no free statistical parameters)",
    "homophonic": "number of homophones per letter (rule: proportional to frequency, total 2x alphabet)",
    "verbose": "cluster inventory (top-26 Voynich EVA clusters) and frequency-rank matching",
    "naibbe": "Greshko's published tables; deck size 78, spacing 'Standard' (47.2/52.8/0)",
    "abjad": "vowel set aeiouy",
    "abbreviated": "list of ~15 abbreviation rules (see ABBREV_RULES)",
    "timm_like": "substitution table (SIMILAR), copy window, mutation counts, prefix rates; seed lines",
    "rugg_grille": "table size, cell inventories (from Voynich affix statistics), grille offsets",
    "syllables": "syllable inventory and word-length distribution taken from the source corpus",
}

VOWELS = set("aeiouyàèéìòùáíóúâêîôûäëïöü")


# ---------------------------------------------------------------- natural corpora

KEEP_SYMBOLS = {"⁊"}  # Tironian et (category Po) is a word/sign in abbreviated Latin


def normalise_word(w: str) -> str:
    """Lower-case, NFC; keep letters (L*), combining marks (M*: abbreviation macrons/tildes in
    diplomatic transcriptions; Hebrew/Arabic corpora are already stripped of vowel marks),
    private-use MUFI characters (Co) and the Tironian et. Drops punctuation and digits."""
    w = unicodedata.normalize("NFC", w.lower())
    return "".join(ch for ch in w if unicodedata.category(ch)[0] in "LM"
                   or unicodedata.category(ch) == "Co" or ch in KEEP_SYMBOLS)


def load_words(lang: str) -> list[str]:
    txt = (ROOT / f"data/corpora/{lang}.txt").read_text(encoding="utf-8")
    return [x for x in (normalise_word(w) for w in txt.split()) if x]


def reflow(words: list[list[str] | tuple], name: str, rng: random.Random, line_lengths=None,
           lines_per_page: int = 30) -> Text:
    """Cut a word stream into pseudo-lines with Voynich-like line lengths and pages."""
    if line_lengths is None:
        line_lengths = voynich_line_lengths()
    lines, meta, i, ln_no = [], [], 0, 0
    while i < len(words):
        n = rng.choice(line_lengths)
        lines.append([tuple(w) for w in words[i:i + n]])
        meta.append(dict(page=f"p{ln_no // lines_per_page}", par_start=(ln_no % 10 == 0)))
        i += n
        ln_no += 1
    return Text(name, lines, meta)


@lru_cache(None)
def _vll():
    import voy_text
    t = voy_text.build("eva")
    return tuple(len(ln) for ln in t.lines if len(ln) >= 3)


def voynich_line_lengths():
    return list(_vll())


def natural(lang: str, rng: random.Random, n_words: int | None = None) -> Text:
    ws = load_words(lang)[:n_words] if n_words else load_words(lang)
    return reflow([list(w) for w in ws], f"nat:{lang}", rng)


# ---------------------------------------------------------------- plaintext ciphers

def substitution(words, rng):
    alpha = sorted({c for w in words for c in w})
    perm = alpha[:]
    rng.shuffle(perm)
    m = dict(zip(alpha, perm))
    return [[m[c] for c in w] for w in words]


def homophonic(words, rng, factor: float = 2.0):
    freq = Counter(c for w in words for c in w)
    total = sum(freq.values())
    n_sym = int(round(factor * len(freq)))
    k = {c: max(1, int(round(n_sym * f / total))) for c, f in freq.items()}
    homs = {c: [f"{c}{i}" for i in range(k[c])] for c in freq}
    return [[rng.choice(homs[c]) for c in w] for w in words]


@lru_cache(None)
def _voynich_clusters():
    import voy_text
    from voytok import units
    t = voy_text.build("glyph")
    c = Counter(u for w in t.words for u in w)
    return [u for u, _ in c.most_common(26)]


def verbose(words, rng):
    freq = [c for c, _ in Counter(c for w in words for c in w).most_common()]
    cl = _voynich_clusters()
    m = {c: cl[i % len(cl)] for i, c in enumerate(freq)}
    return [list("".join(m[c] for c in w)) for w in words]


@lru_cache(None)
def _naibbe_tables():
    import openpyxl
    wb = openpyxl.load_workbook(ROOT / "data/raw/naibbe/Naibbe_Cipher.xlsx", read_only=True, data_only=True)
    uni = {}
    for row in wb["unigram_lookup"].iter_rows(min_row=2, values_only=True):
        if row[4] and row[10]:
            uni[str(row[4])] = str(row[10])          # E: code, K: 'manual' word type
    ps = {}
    for row in wb["presuf_lookup"].iter_rows(min_row=2, values_only=True):
        if row[4] and row[5]:
            ps[str(row[4])] = str(row[5])            # E: key, F: glyph string
    deck = {}
    for row in wb["deck and spacing"].iter_rows(min_row=2, max_row=3, values_only=True):
        deck[int(row[0])] = [float(x) for x in row[1:7]]   # cumulative alpha..gamma2
    spacing = {}
    for row in wb["deck and spacing"].iter_rows(min_row=2, max_row=4, values_only=True):
        if row[9]:
            spacing[str(row[9]).split(" ")[0]] = (float(row[10]), float(row[11]))
    return uni, ps, deck, spacing


NAIBBE_ALPHABETS = ["alpha", "beta1", "beta2", "beta3", "gamma1", "gamma2"]


def naibbe(words, rng, deck_size: int = 78, spacing: str = "Standard", tables=None):
    """Words are joined (the cipher ignores plaintext word spaces), chunked into 1-2 letter
    n-grams, and each n-gram becomes one ciphertext word, as in Greshko's workbook."""
    uni, ps, deck, sp = _naibbe_tables()
    if tables is not None:  # H-072: replace Greshko's lookup tables by random ones of the same shape
        uni, ps = tables
    cdf = deck[deck_size]
    p1, p2 = sp[spacing]
    # Greshko's tables cover 23 letters: strip accents, j->i, k->c, w->v (documented choice)
    def norm(c):
        c = unicodedata.normalize("NFD", c)[0]
        return {"j": "i", "k": "c", "w": "v"}.get(c, c)
    letters = [norm(c) for w in words for c in w]
    valid = {k.split("_")[2] for k in uni}
    letters = [c for c in letters if c in valid]

    def alph():
        r = rng.random()
        return next((a for a, t in zip(NAIBBE_ALPHABETS, cdf) if r < t), NAIBBE_ALPHABETS[-1])
    out, i, failed = [], 0, 0
    while i < len(letters):
        r = rng.random()
        n = 1 if r < p1 else (2 if r < p1 + p2 else 3)
        chunk = letters[i:i + n]
        i += n
        if len(chunk) == 1:
            w = uni.get(f"unigram_{alph()}_{chunk[0]}")
        else:
            w = ps.get(f"{alph()}_{chunk[0]}_prefix")
            for c in chunk[1:]:
                s = ps.get(f"{alph()}_{c}_suffix")
                w = None if (w is None or s is None) else w + s
        if w is None:
            failed += 1
            continue
        out.append(list(w))
    naibbe.last_failed = failed
    return [w for w in out if w]


def abjad(words, rng=None):
    out = [[c for c in w if c not in VOWELS] for w in words]
    return [w for w in out if w]


ABBREV_RULES = [  # (regex on whole word or ending, replacement) — common Latin sigla
    (r"^et$", "⁊"), (r"^est$", "ē"), (r"^que$", "q;"), (r"que$", "q;"),
    (r"^per", "ꝑ"), (r"^pro", "ꝓ"), (r"^prae", "p̄"), (r"^con", "ꝯ"), (r"^com", "ꝯ"),
    (r"orum$", "oꝝ"), (r"arum$", "aꝝ"), (r"us$", "ꝰ"), (r"um$", "ū"),
    (r"([aeiou])[mn](?=[bcdfgpqstv])", r"\1̄"), (r"^quod$", "ꝗ"), (r"^enim$", "ēi"),
]


def abbreviated(words, rng=None):
    out = []
    for w in words:
        s = "".join(w)
        for pat, rep in ABBREV_RULES:
            s = re.sub(pat, rep, s)
        out.append(list(unicodedata.normalize("NFC", s)))
    return out


# ---------------------------------------------------------------- plaintext-free generators

SIMILAR = {  # glyph substitution classes for the simplified self-citation generator
    "o": ["a", "y"], "a": ["o"], "y": ["o", "a"], "k": ["t", "p", "f"], "t": ["k", "p", "f"],
    "p": ["k", "t", "f"], "f": ["k", "t", "p"], "ch": ["sh", "ee"], "sh": ["ch"], "ee": ["ch", "e"],
    "e": ["ee"], "d": ["l", "r", "s"], "l": ["d", "r"], "r": ["l", "s"], "s": ["r", "d"],
    "in": ["iin", "ir"], "iin": ["in", "iiin", "ir"], "ir": ["in"], "n": ["r", "l"], "m": ["n", "l"],
}
PREFIXES = ["qo", "o", "y", "ch", "sh", "d", "l"]


def timm_like(seed_lines: list[list[str]], n_words: int, rng: random.Random, page_lines: int = 30):
    """Each new word: copy a word from up to the previous 10 lines of the same page (or the
    seed for the first line), then 0-3 substitutions of similar glyph units, then with
    p=0.15 add a prefix, with p=0.10 drop the first unit."""
    from voytok import units
    out_lines, page, total = [], [], 0
    line_len = voynich_line_lengths()
    while total < n_words:
        if len(page) >= page_lines:
            page = []
        src_lines = page[-10:] if page else seed_lines
        pool = [w for ln in src_lines for w in ln]
        ln = []
        for _ in range(rng.choice(line_len)):
            w = units(rng.choice(pool), "glyph")
            for _ in range(rng.choice([0, 1, 1, 2, 3])):
                idx = [i for i, u in enumerate(w) if u in SIMILAR]
                if idx:
                    i = rng.choice(idx)
                    w[i] = rng.choice(SIMILAR[w[i]])
            if rng.random() < 0.15:
                w = [rng.choice(PREFIXES)] + w
            elif rng.random() < 0.10 and len(w) > 2:
                w = w[1:]
            ln.append("".join(w))
        page.append(ln)
        out_lines.append(ln)
        total += len(ln)
    return out_lines


def rugg_grille(n_words: int, rng: random.Random, affixes: dict, rows: int = 40, cols: int = 36):
    """Table with columns cycling prefix|mid|suffix cells filled from the affix inventories;
    a grille with 3 holes (one per part) at fixed offsets is placed at random positions; each
    placement yields one word = prefix+mid+suffix (empty cells allowed)."""
    table = [[None] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            part = ("pre", "mid", "suf")[c % 3]
            table[r][c] = rng.choices(affixes[part][0], weights=affixes[part][1])[0]
    out = []
    for _ in range(n_words):
        r = rng.randrange(rows)
        c = 3 * rng.randrange(cols // 3)
        out.append(table[r][c] + table[r][c + 1] + table[r][c + 2])
    return [w for w in out if w]


def voynich_affixes():
    """Prefix/mid/suffix inventories from Voynich words split at the first gallows/bench and
    the last o/a/y/i-cluster boundary (a crude 3-part segmentation; documented DOF)."""
    import voy_text
    t = voy_text.build("glyph")
    pre, mid, suf = Counter(), Counter(), Counter()
    for w in t.words:
        n = len(w)
        a, b = (n // 3, 2 * n // 3) if n >= 3 else (0, n)
        pre["".join(w[:a])] += 1
        mid["".join(w[a:b])] += 1
        suf["".join(w[b:])] += 1
    def top(c, k=60):
        items = c.most_common(k)
        return [x for x, _ in items], [v for _, v in items]
    return {"pre": top(pre), "mid": top(mid), "suf": top(suf)}


def syllables(words, n_words: int, rng: random.Random):
    """Random words from the CV(C) syllable inventory of a corpus, word length (in
    syllables) drawn from the corpus distribution."""
    syl_re = re.compile(r"[^aeiouy]*[aeiouy]+(?:[^aeiouy](?![aeiouy]))?")
    inv, lens = Counter(), []
    for w in words:
        s = syl_re.findall("".join(w))
        if s:
            inv.update(s)
            lens.append(len(s))
    items, weights = list(inv), list(inv.values())
    return [list("".join(rng.choices(items, weights=weights, k=rng.choice(lens)))) for _ in range(n_words)]


# ---------------------------------------------------------------- Phase 4 additions

def anagram_random(words, rng):
    """Letters of every token permuted at random (independently per token)."""
    return [rng.sample(list(w), len(w)) for w in words]


def anagram_sorted(words, rng=None):
    """Letters of every word in fixed (Unicode) sorted order."""
    return [sorted(w) for w in words]


def verbose_random(words, rng):
    """Verbose cipher with a random (not frequency-coupled) letter -> cluster assignment."""
    alpha = sorted({c for w in words for c in w})
    cl = _voynich_clusters()
    m = {c: cl[rng.randrange(len(cl))] for c in alpha}
    return [list("".join(m[c] for c in w)) for w in words]


@lru_cache(None)
def _voynich_types_by_freq():
    import voy_text
    t = voy_text.build("eva")
    return tuple("".join(w) for w, _ in Counter(t.words).most_common())


def codebook(words, rng, shuffle_block: int = 0):
    """Nomenclator: plaintext word types mapped to Voynich word forms by frequency rank
    (most frequent -> most frequent). shuffle_block > 0 shuffles within rank blocks.
    Plaintext types beyond the Voynich vocabulary get Voynich forms re-used cyclically."""
    vt = list(_voynich_types_by_freq())
    pt = [w for w, _ in Counter("".join(x) for x in words).most_common()]
    target = vt[:]
    if shuffle_block:
        for i in range(0, len(target), shuffle_block):
            blk = target[i:i + shuffle_block]
            rng.shuffle(blk)
            target[i:i + shuffle_block] = blk
    m = {w: target[i % len(target)] for i, w in enumerate(pt)}
    return [list(m["".join(x)]) for x in words]


def _poisson(rng, lam):
    k, p, L = 0, 1.0, math.exp(-lam)
    while True:
        p *= rng.random()
        if p <= L:
            return k
        k += 1


def mutate(units_list, rng, mu):
    w = list(units_list)
    for _ in range(_poisson(rng, mu)):
        idx = [i for i, u in enumerate(w) if u in SIMILAR]
        if idx:
            i = rng.choice(idx)
            w[i] = rng.choice(SIMILAR[w[i]])
    return w


def self_citation(seed_lines, n_words, rng, window=3, mu=1.0, add_prefix=0.1, drop=0.1, page_lines=30):
    """H-050: parametrised copy-and-mutate generator (own simplified version)."""
    from voytok import units
    line_len = voynich_line_lengths()
    out_lines, page, total = [], [], 0
    while total < n_words:
        if len(page) >= page_lines:
            page = []
        src = page[-window:] if page else seed_lines
        pool = [w for ln in src for w in ln]
        ln = []
        for _ in range(rng.choice(line_len)):
            w = mutate(units(rng.choice(pool), "glyph"), rng, mu)
            if rng.random() < add_prefix:
                w = [rng.choice(PREFIXES)] + w
            elif rng.random() < drop and len(w) > 2:
                w = w[1:]
            ln.append("".join(w))
        page.append(ln)
        out_lines.append(ln)
        total += len(ln)
    return out_lines


def copy_postprocess(words, rng, c=0.2, k=3, mu=0.5):
    """H-051: with prob. c replace a ciphertext word by a mutated copy of one of the last k words."""
    from voytok import units
    out = []
    for w in words:
        if out and rng.random() < c:
            src = rng.choice(out[-k:])
            out.append(list("".join(mutate(units("".join(src), "glyph"), rng, mu))))
        else:
            out.append(list(w))
    return out


def anagram_edges(words, rng):
    """H-083: first and last letter fixed, interior letters permuted at random (per token)."""
    out = []
    for w in words:
        w = list(w)
        if len(w) > 3:
            mid = w[1:-1]
            rng.shuffle(mid)
            w = [w[0]] + mid + [w[-1]]
        out.append(w)
    return out


# ---------------------------------------------------------------- Iteration 5: syllabic notation (H-091)

SYL_VOWELS = set("aeiouyàáâäãåæèéêëìíîïòóôöõøùúûüůýěœ")


def syllabify(word: str) -> list[str]:
    """Orthographic syllables: nucleus = maximal vowel run; between two nuclei the last consonant
    goes to the onset of the next syllable, the others to the coda; final consonants to the last
    syllable; words without a vowel are one syllable."""
    w = word
    nuclei, i = [], 0
    while i < len(w):
        if w[i] in SYL_VOWELS:
            j = i
            while j < len(w) and w[j] in SYL_VOWELS:
                j += 1
            nuclei.append((i, j))
            i = j
        else:
            i += 1
    if len(nuclei) <= 1:
        return [w]
    cuts = []
    for (a1, b1), (a2, b2) in zip(nuclei, nuclei[1:]):
        cons = a2 - b1
        cuts.append(b1 + max(cons - 1, 0))
    out, start = [], 0
    for c in cuts:
        out.append(w[start:c])
        start = c
    out.append(w[start:])
    return [s for s in out if s]


@lru_cache(None)
def _voynich_chunks():
    """1-3 GLYPH_V1-unit sequences inside Voynich exploration words, by frequency."""
    import voy_text
    t = voy_text.build("glyph")
    c = Counter()
    for w in t.words:
        for n in (1, 2, 3):
            for i in range(len(w) - n + 1):
                c["".join(w[i:i + n])] += 1
    items = c.most_common()
    return tuple(x for x, _ in items), tuple(v for _, v in items)


def syllabic(words, rng=None, mode="rank", seed=0):
    """H-091: syllable type -> fixed Voynich glyph group. mode='rank' (T1) or 'random' (T2)."""
    sylls = [syllabify("".join(w)) for w in words]
    types = [s for s, _ in Counter(x for ws in sylls for x in ws).most_common()]
    chunks, freqs = _voynich_chunks()
    if mode == "rank":
        code = {s: chunks[i % len(chunks)] for i, s in enumerate(types)}
    else:
        r = np.random.default_rng(seed)
        p = np.array(freqs, float) / sum(freqs)
        k = min(len(types), len(chunks))
        pick = r.choice(len(chunks), size=k, replace=False, p=p)
        code = {s: chunks[pick[i % k]] for i, s in enumerate(types)}
    return [list("".join(code[s] for s in ws)) for ws in sylls]


def syllable_words(words, mode="rank", seed=0, n_out=None):
    """H-092: every plaintext syllable becomes one ciphertext word (Voynich word forms)."""
    sylls = [s for w in words for s in syllabify("".join(w))]
    types = [s for s, _ in Counter(sylls).most_common()]
    vt = list(_voynich_types_by_freq())
    if mode == "rank":
        code = {s: vt[i % len(vt)] for i, s in enumerate(types)}
    else:
        import voy_text
        c = Counter("".join(w) for w in voy_text.build("eva").words)
        p = np.array([c[w] for w in vt], float)
        p /= p.sum()
        r = np.random.default_rng(seed)
        k = min(len(types), len(vt))
        pick = r.choice(len(vt), size=k, replace=False, p=p)
        code = {s: vt[pick[i % k]] for i, s in enumerate(types)}
    out = [list(code[s]) for s in sylls]
    return out[:n_out] if n_out else out


# ---------------------------------------------------------------- Iteration 6 (H-100, 0d6b36e)

@lru_cache(None)
def _voynich_edges():
    """Initial unit, interior (unit tuple, may be empty) and final unit of Voynich exploration
    words with >= 2 units (EVA, ',' as word break), each ordered by frequency."""
    import voy_text
    t = voy_text.build("eva", comma_is_space=True)
    a, i, e = Counter(), Counter(), Counter()
    for w in t.words:
        if len(w) < 2:
            continue
        a[w[0]] += 1
        i[tuple(w[1:-1])] += 1
        e[w[-1]] += 1

    def inv(c):
        items = c.most_common()
        return tuple(x for x, _ in items), np.array([v for _, v in items], float)
    return inv(a), inv(i), inv(e)


def _table(keys, inv, freqs, how, r):
    if how == "rank":
        return {k: inv[j % len(inv)] for j, k in enumerate(keys)}
    if how == "perm":                       # same rank positions, randomly permuted
        pos = [j % len(inv) for j in range(len(keys))]
        r.shuffle(pos)
        return {k: inv[p] for k, p in zip(keys, pos)}
    if how == "weighted":                   # injective draw weighted by inventory frequency
        k = min(len(keys), len(inv))
        pick = r.choice(len(inv), size=k, replace=False, p=freqs / freqs.sum())
        return {key: inv[pick[j % k]] for j, key in enumerate(keys)}
    raise ValueError(how)


def edge_faithful(words, mode="rank", seed=0):
    """H-100: word -> A(first letter) + I(interior type) + E(last letter); one-letter word x ->
    A(x) + E(x). mode 'rank' (T1), 'random' (T2: A/E permuted ranks, I weighted draw) or
    'control' (K: A/E fixed per plaintext word TYPE, weighted draw; I as T1)."""
    (A, fa), (I, fi), (E, fe) = _voynich_edges()
    r = np.random.default_rng(seed)
    ranked = lambda c: [x for x, _ in c.most_common()]  # noqa: E731
    inner = _table(ranked(Counter(tuple(w[1:-1]) for w in words if len(w) >= 2)), I, fi,
                   "weighted" if mode == "random" else "rank", r)
    if mode == "control":
        types = ranked(Counter(tuple(w) for w in words))
        pa, pe = fa / fa.sum(), fe / fe.sum()
        ea = {t: A[j] for t, j in zip(types, r.choice(len(A), size=len(types), p=pa))}
        ee = {t: E[j] for t, j in zip(types, r.choice(len(E), size=len(types), p=pe))}
        first = lambda w: ea[tuple(w)]  # noqa: E731
        last = lambda w: ee[tuple(w)]   # noqa: E731
    else:
        how = "perm" if mode == "random" else "rank"
        ta = _table(ranked(Counter(w[0] for w in words)), A, fa, how, r)
        te = _table(ranked(Counter(w[-1] for w in words)), E, fe, how, r)
        first = lambda w: ta[w[0]]   # noqa: E731
        last = lambda w: te[w[-1]]   # noqa: E731
    out = []
    for w in words:
        mid = list(inner[tuple(w[1:-1])]) if len(w) >= 2 else []
        out.append([first(w)] + mid + [last(w)])
    return out


# ---------------------------------------------------------------- Iteration 7 (H-110, 8d0c237)

@lru_cache(None)
def _voynich_positional():
    """Voynich EVA units (exploration, ',' as break) by frequency at initial / medial / final
    position: A and E from words with >= 2 units, M from interior positions of words >= 3."""
    import voy_text
    t = voy_text.build("eva", comma_is_space=True)
    a, m, e = Counter(), Counter(), Counter()
    for w in t.words:
        if len(w) >= 2:
            a[w[0]] += 1
            e[w[-1]] += 1
        for u in w[1:-1]:
            m[u] += 1
    return tuple(tuple(x for x, _ in c.most_common()) for c in (a, m, e))


def reduced_positional(words, k=None, mode="rank", seed=0):
    """H-110: letter -> class (rank mod k for T1; random surjective partition into k classes for
    T2; k=None = no merging), class c written as A[c] / M[c] / E[c] by position (one-letter
    word -> E[c]); cyclic if c exceeds an inventory."""
    A, Mi, E = _voynich_positional()
    letters = [x for x, _ in Counter(ch for w in words for ch in w).most_common()]
    kk = len(letters) if k is None else min(k, len(letters))
    if mode == "rank":
        cls = {ch: j % kk for j, ch in enumerate(letters)}
    else:
        r = random.Random(seed)
        lab = list(range(kk)) + [r.randrange(kk) for _ in range(len(letters) - kk)]
        r.shuffle(lab)
        cls = dict(zip(letters, lab))
    out = []
    for w in words:
        n = len(w)
        if n == 1:
            out.append([E[cls[w[0]] % len(E)]])
            continue
        out.append([A[cls[w[0]] % len(A)]] + [Mi[cls[ch] % len(Mi)] for ch in w[1:-1]]
                   + [E[cls[w[-1]] % len(E)]])
    return out


# ---------------------------------------------------------------- Iteration 8 (H-120, f85a957)

SLOT_ZONES = re.compile(r"^([qsd]?[oy]?[lr]?[kptf]?[SC]?)([KPTF]?[eEB]?[sd]?[oa]?)([iJU]?[dlrmn]?y?)$")
SLOT_TO_EVA = {"K": "ckh", "F": "cfh", "T": "cth", "P": "cph", "C": "ch", "S": "sh",
               "B": "eee", "E": "ee", "U": "iii", "J": "ii"}
SYL_VOWELS_EXT = SYL_VOWELS | set("āīūṛṝḷēō")


@lru_cache(None)
def _voynich_zones():
    """Zone strings (slot alphabet -> EVA) of Voynich exploration words that fit Zattera's
    slot model, by frequency; the empty string is removed from zone K."""
    import voy_text
    from metrics import to_slot_alphabet
    t = voy_text.build("eva", comma_is_space=True)
    cs = [Counter(), Counter(), Counter()]
    for w in t.words:
        s = to_slot_alphabet("".join(w))
        m = SLOT_ZONES.match(s) if s else None
        if not m:
            continue
        for c, g in zip(cs, m.groups()):
            c["".join(SLOT_TO_EVA.get(ch, ch) for ch in g)] += 1
    del cs[1][""]
    out = []
    for c in cs:
        items = c.most_common()
        out.append((tuple(x for x, _ in items), np.array([v for _, v in items], float)))
    return tuple(out)


def _syllable_parts(word: str):
    """(onset, nucleus, coda) of every orthographic syllable (rule of syllabify, extended vowels)."""
    w, nuclei, i = word, [], 0
    while i < len(w):
        if w[i] in SYL_VOWELS_EXT:
            j = i
            while j < len(w) and w[j] in SYL_VOWELS_EXT:
                j += 1
            nuclei.append((i, j))
            i = j
        else:
            i += 1
    if not nuclei:
        return [(w, "", "")]
    cuts = [0] + [b1 + max(a2 - b1 - 1, 0) for (_, b1), (a2, _) in zip(nuclei, nuclei[1:])] + [len(w)]
    return [(w[s:a], w[a:b], w[b:e]) for (a, b), s, e in zip(nuclei, cuts, cuts[1:])]


SLOTS12 = re.compile(r"^([qsd]?)([oy]?)([lr]?)([kptf]?)([SC]?)([KPTF]?)([eEB]?)([sd]?)([oa]?)([iJU]?)([dlrmn]?)(y?)$")


@lru_cache(None)
def _voynich_zones_cut(cut):
    """As _voynich_zones, but zones = slots [1..a], [a+1..b], [b+1..12] for cut = (a, b) (H-162)."""
    import voy_text
    from metrics import to_slot_alphabet
    a, b = cut
    t = voy_text.build("eva", comma_is_space=True)
    cs = [Counter(), Counter(), Counter()]
    for w in t.words:
        s = to_slot_alphabet("".join(w))
        m = SLOTS12.match(s) if s else None
        if not m:
            continue
        g = m.groups()
        for c, z in zip(cs, (g[:a], g[a:b], g[b:])):
            c["".join(SLOT_TO_EVA.get(ch, ch) for ch in "".join(z))] += 1
    del cs[1][""]
    out = []
    for c in cs:
        items = c.most_common()
        out.append((tuple(x for x, _ in items), np.array([v for _, v in items], float)))
    return tuple(out)


def slot_syllabary(words, mode="rank", seed=0, n_out=None, cut=None):
    """H-120: every plaintext syllable -> one word P(onset) + K(nucleus) + S(coda).
    cut=(a, b) uses the zone split of H-162 instead of the H-120 zones."""
    from voytok import units
    parts = [p for w in words for p in _syllable_parts("".join(w))]
    r = np.random.default_rng(seed)
    tabs = []
    for z, (inv, fr) in enumerate(_voynich_zones_cut(cut) if cut else _voynich_zones()):
        keys = [x for x, _ in Counter(p[z] for p in parts).most_common()]
        tabs.append(_table(keys, inv, fr, "rank" if mode == "rank" else "weighted", r))
    if n_out:
        parts = parts[:n_out]
    return [list(units(tabs[0][o] + tabs[1][n] + tabs[2][c], "eva")) for o, n, c in parts]


# ---------------------------------------------------------------- Iteration 16 (H-210, H-211; 39b4ee3)

def ordered_script(words, rule):
    """H-210: letters of each word rearranged by a fixed rule (no table)."""
    V = SYL_VOWELS_EXT
    rank = {ch: i for i, (ch, _) in enumerate(Counter(c for w in words for c in w).most_common())}

    def cv(seq):
        return [c for c in seq if c not in V] + [c for c in seq if c in V]
    out = []
    for w in words:
        w = list(w)
        if rule == "cv":
            out.append(cv(w))
        elif len(w) <= 3:
            out.append(w)
        elif rule == "rand_cv":
            out.append([w[0]] + cv(w[1:-1]) + [w[-1]])
        elif rule == "rand_sort":
            out.append([w[0]] + sorted(w[1:-1], key=rank.get) + [w[-1]])
        else:
            raise ValueError(rule)
    return out


def chain_lines(n_words, rng, q=0.5, mu=1.0, page_lines=30):
    """H-211: meaningless chain process with line state. Returns list of pages (lists of lines of
    EVA strings)."""
    from voytok import units
    import voy_text
    c = Counter("".join(w) for w in voy_text.build("eva").words)
    types, wts = list(c), list(c.values())
    line_len = voynich_line_lengths()

    def mut(w):
        return "".join(mutate(units(w, "glyph"), rng, mu))
    pages, page, total = [], [], 0
    while total < n_words:
        if len(page) >= page_lines:
            pages.append(page)
            page = []
        above = page[-1] if page else None
        n = rng.choice(line_len)
        ln = [mut(above[0]) if above else rng.choices(types, wts)[0]]
        for _ in range(n - 1):
            if rng.random() < q:
                ln.append(mut(ln[-1]))
            else:
                ln.append(mut(rng.choice(above)) if above else rng.choices(types, wts)[0])
        page.append(ln)
        total += n
    pages.append(page)
    return pages
