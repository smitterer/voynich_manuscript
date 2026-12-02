"""IVTFF 2.0 parser (spec: data/raw/IVTFF_format.pdf, R. Zandbergen, issue 2.0.2).

Produces one record per locus (line/label) and one per word. Implements:
- page headers with page variables ($Q $P $F $B $I $L $H $C $X), text tags <@X=y>
- locus ids <page.num,Lxx> and <page.num,Lxx;T>, continuation lines ('/')
- paragraph marks <%> <$>, drawing breaks <-> <~>, free comments <!...>
- word separators '.' (certain) and ',' (uncertain); <-> / <~> imply a space
- uncertain readings [a:b(:c)] -> primary = first option, alt = second option
- ligatures {..} -> characters kept, braces dropped, flagged
- high-ascii @NNN; -> chr(NNN), flagged
- '?' unreadable character, kept and flagged
- "'" (extended-Eva plume mark on a glyph) dropped, flagged
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

PAGE_RE = re.compile(r"^<(f[0-9A-Za-z]+)>\s*(.*)$")
LOCUS_RE = re.compile(r"^<(f[0-9A-Za-z]+)\.(\d+),([@+*=&~/!])([A-Z][a-z0-9])(?:;([A-Za-z]))?>\s*(.*)$")
VAR_RE = re.compile(r"\$([A-Z])=(\S)")
TAG_RE = re.compile(r"<@([A-Z])=(\S)>")
HIGH_RE = re.compile(r"@(\d{3});")


@dataclass
class Word:
    text: str          # primary reading, markup removed
    alt: str           # reading using the 2nd option of every [..] (== text if none)
    raw: str           # as in the file
    sep_before: str    # 'start', '.', ',', '-' (drawing break)
    has_alt: bool = False
    has_lig: bool = False
    has_high: bool = False
    has_unreadable: bool = False
    has_diacritic: bool = False


@dataclass
class Locus:
    page: str
    num: int
    locator: str
    ltype: str
    transcriber: str | None
    raw: str
    vars: dict
    par_start: bool = False
    par_end: bool = False
    words: list[Word] = field(default_factory=list)


def read_header(path: Path) -> dict:
    first = path.read_text(encoding="latin-1").splitlines()[0]
    parts = first.split()
    return {"magic": parts[0], "alphabet": parts[1], "version": parts[2], "origin": parts[3] if len(parts) > 3 else None}


def _logical_lines(path: Path):
    """Yield logical lines (continuations joined), skipping comment lines."""
    buf = None
    for line in path.read_text(encoding="latin-1").splitlines():
        line = line.rstrip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("/"):
            assert buf is not None, "continuation without predecessor"
            buf = buf[:-1] + line[1:] if buf.endswith("/") else buf + line[1:]
            continue
        if buf is not None:
            yield buf
        buf = line
    if buf is not None:
        yield buf


def _resolve(raw: str, which: int) -> tuple[str, dict]:
    """Remove markup from a raw word. which=0 primary, 1 second option."""
    flags = {"has_alt": False, "has_lig": False, "has_high": False, "has_unreadable": False,
             "has_diacritic": False}

    def alt(m):
        flags["has_alt"] = True
        opts = m.group(1).split(":")
        return opts[min(which, len(opts) - 1)]

    s = re.sub(r"\[([^\]]*)\]", alt, raw)
    if "{" in s:
        flags["has_lig"] = True
        s = s.replace("{", "").replace("}", "")
    if "'" in s:  # extended-Eva plume/apostrophe mark on a glyph: dropped, flagged
        flags["has_diacritic"] = True
        s = s.replace("'", "")
    if HIGH_RE.search(s):
        flags["has_high"] = True
        s = HIGH_RE.sub(lambda m: chr(int(m.group(1))), s)
    if "?" in s:
        flags["has_unreadable"] = True
    return s, flags


def split_words(text: str) -> tuple[list[Word], bool, bool, list[tuple[str, str]]]:
    """Split the transliterated text of one locus into words.
    Returns words, par_start, par_end, tags[(var, value)]."""
    tags = TAG_RE.findall(text)
    text = TAG_RE.sub("", text)
    par_start = "<%>" in text
    par_end = "<$>" in text
    text = text.replace("<%>", "").replace("<$>", "")
    text = re.sub(r"<![^>]*>", "", text)         # free comments
    text = text.replace("<->", "\x01").replace("<~>", "\x01")
    assert "<" not in text and ">" not in text, f"unparsed markup: {text!r}"

    words, cur, sep, depth = [], [], "start", 0
    seps = {".": ".", ",": ",", "\x01": "-"}

    def flush(next_sep):
        nonlocal cur, sep
        raw = "".join(cur)
        if raw:
            prim, f = _resolve(raw, 0)
            alt, _ = _resolve(raw, 1)
            words.append(Word(prim, alt, raw, sep, **f))
            sep = next_sep
        elif words:  # two separators in a row (allowed in pre-2.0 files): keep the stronger
            sep = next_sep if next_sep == "." else sep
        cur = []

    for ch in text:
        if ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
        if depth == 0 and ch in seps:
            flush(seps[ch])
        else:
            cur.append(ch)
    flush("end")
    return words, par_start, par_end, tags


def parse(path: str | Path) -> tuple[dict, list[dict], list[Locus]]:
    """Return (file header, pages[{page, vars}], loci)."""
    path = Path(path)
    header = read_header(path)
    pages, loci = [], []
    page, page_vars, tags = None, {}, {}
    for line in _logical_lines(path):
        m = LOCUS_RE.match(line)
        if m:
            pg, num, loc, ltype, tid, text = m.groups()
            assert pg == page, f"locus {pg} outside its page header {page}"
            words, ps, pe, new_tags = split_words(text)
            for k, v in new_tags:  # a tag applies from the line on which it is set
                tags[k] = v
            eff = {**page_vars, **{k: v for k, v in tags.items() if v != "@"}}
            loci.append(Locus(pg, int(num), loc, ltype, tid, text, eff, ps, pe, words))
            continue
        m = PAGE_RE.match(line)
        if m:
            page = m.group(1)
            page_vars = dict(VAR_RE.findall(m.group(2)))
            tags = {}
            pages.append({"page": page, "vars": page_vars})
            continue
        raise ValueError(f"{path.name}: unparseable line: {line[:80]!r}")
    return header, pages, loci
