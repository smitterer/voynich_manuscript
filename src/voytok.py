"""Tokenisations of a Voynich word (EVA string).

Two schemes, and every statistic is computed for both because the choice moves
entropy and frequency figures substantially:

- "eva":   one unit per EVA character (as transliterated).
- "glyph": GLYPH_V1 — multi-character EVA sequences that are widely read as a single
           glyph are merged into one unit:
             benched gallows   cth ckh cph cfh
             benches           ch sh
             i-clusters        a?i{1,3}[nrlm]   (in iin iiin ir iir il im ain aiin air ...)
           Matching is greedy, left to right, longest alternative first.

GLYPH_V1 is one defensible choice, not the truth: alternatives (e.g. 'ee' as a unit,
'qo' as a unit, i-clusters without the 'a') are a sensitivity check for later phases.
"""
from __future__ import annotations

import re

SCHEMES = ("eva", "glyph", "glyph2")

GLYPH_V1 = re.compile(r"c[tkpf]h|[cs]h|a?i{1,3}[nrlm]|.", re.S)
# GLYPH_V2 (registered for Phase 4): V1 plus 'eee', 'ee' and 'qo' as single units
GLYPH_V2 = re.compile(r"c[tkpf]h|[cs]h|a?i{1,3}[nrlm]|eee|ee|qo|.", re.S)


def units(word: str, scheme: str) -> list[str]:
    if scheme == "eva":
        return list(word)
    if scheme == "glyph":
        return GLYPH_V1.findall(word)
    if scheme == "glyph2":
        return GLYPH_V2.findall(word)
    raise ValueError(scheme)


def join(us: list[str]) -> str:
    """Serialise units unambiguously (units never contain a space)."""
    return " ".join(us)
