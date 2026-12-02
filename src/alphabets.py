"""Convert transliteration alphabets to basic EVA, using R. Zandbergen's bitrans tables
(data/raw/bitrans/*.bit, from https://www.voynich.nu/software/bitrans/).

- Curr -> Eva : Curr-Eva_def.bit
- FSG- -> Eva : FSG-Eva_def.bit (two-letter pedestal codes DZ FZ HZ PZ before single letters)
- v101 -> Eva : no direct table is published. Composed by joining STA-v101_def.bit and
                STA-Eva_Bint.bit (STA1 -> basic Eva) on the STA1 code. Where one v101
                character corresponds to several EVA strings, we take the value of the STA
                code listed first and report the ambiguity (see ambiguity_report()).
- EvaT / Eva- : identity (ligature braces removed); extended-Eva high-ascii characters
                (glyph variants such as @221; = a variant of 'a') are reduced to basic Eva by
                joining STA-Eva_def.bit with STA-Eva_Bint.bit on the STA1 code (basic()).

Input text is the parser's primary reading: high-ascii codes are already chr(NNN).
Unmappable characters become '?' and are counted.
"""
from __future__ import annotations

import re
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BIT = ROOT / "data/raw/bitrans"
HIGH_RE = re.compile(r"@(\d{3});")


def load_bit(name: str) -> list[tuple[str, str]]:
    pairs = []
    for line in (BIT / name).read_text(encoding="latin-1").splitlines():
        if not line.strip() or line.startswith(("#", "<")):
            continue
        k, v = line.split()[:2]
        k = HIGH_RE.sub(lambda m: chr(int(m.group(1))), k)
        v = HIGH_RE.sub(lambda m: chr(int(m.group(1))), v)
        pairs.append((k, v.replace("{", "").replace("}", "")))
    return pairs


@lru_cache(None)
def table(alphabet: str) -> dict[str, str]:
    if alphabet == "Curr":
        return dict(load_bit("Curr-Eva_def.bit"))
    if alphabet == "FSG-":
        return {k: v for k, v in load_bit("FSG-Eva_def.bit") if v != "?"}
    if alphabet == "v101":
        sta_eva = dict(load_bit("STA-Eva_Bint.bit"))
        out = {}
        for sta, v101 in load_bit("STA-v101_def.bit"):
            if sta in sta_eva and v101 not in out:
                out[v101] = sta_eva[sta]
        return out
    raise ValueError(alphabet)


def ambiguity_report() -> dict[str, dict[str, list[str]]]:
    """v101 characters that map to more than one EVA string via STA."""
    sta_eva = dict(load_bit("STA-Eva_Bint.bit"))
    multi = defaultdict(set)
    for sta, v101 in load_bit("STA-v101_def.bit"):
        if sta in sta_eva:
            multi[v101].add(sta_eva[sta])
    ext = defaultdict(set)
    for sta, e in load_bit("STA-Eva_def.bit"):
        if sta in sta_eva and len(e) == 1 and ord(e) > 127:
            ext[e].add(sta_eva[sta])
    return {"v101": {k: sorted(v) for k, v in multi.items() if len(v) > 1},
            "ext_eva": {k: sorted(v) for k, v in ext.items() if len(v) > 1}}


@lru_cache(None)
def ext_to_basic() -> dict[str, str]:
    """Extended-Eva high-ascii character -> basic Eva string."""
    bint = dict(load_bit("STA-Eva_Bint.bit"))
    out = {}
    for sta, e in load_bit("STA-Eva_def.bit"):
        if sta in bint and len(e) == 1 and ord(e) > 127 and e not in out:
            out[e] = bint[sta]
    return out


def basic(word: str) -> tuple[str, int]:
    """Reduce extended-Eva characters to basic Eva. Returns (word, unmapped count)."""
    m = ext_to_basic()
    out, bad = [], 0
    for c in word:
        if ord(c) > 127:
            if c in m:
                out.append(m[c])
            else:
                out.append("?")
                bad += 1
        else:
            out.append(c)
    return "".join(out), bad


def to_eva(word: str, alphabet: str) -> tuple[str, int]:
    """Return (EVA string, number of unmappable characters)."""
    if alphabet in ("Eva-", "EvaT"):
        return basic(word.replace("{", "").replace("}", ""))
    t = table(alphabet)
    keys = sorted(t, key=len, reverse=True)
    maxlen = len(keys[0])
    out, bad, i = [], 0, 0
    while i < len(word):
        if word[i] == "?":
            out.append("?")
            i += 1
            continue
        for n in range(min(maxlen, len(word) - i), 0, -1):
            if word[i:i + n] in t:
                out.append(t[word[i:i + n]])
                i += n
                break
        else:
            out.append("?")
            bad += 1
            i += 1
    return "".join(out), bad
