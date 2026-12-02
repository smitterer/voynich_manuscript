"""Build metrics.Text objects from the Voynich corpus (exploration set unless asked).

Options:
- scheme: 'eva' or 'glyph' (src/voytok.py)
- comma_is_space: treat uncertain spaces (',') as word breaks (default, as transliterated)
  or merge the two parts (sensitivity check, see Phase 1 concordance)
- locus: 'paragraph' (default; running text only), 'label', 'all'
- subset: dict of column filters, e.g. {'currier': 'A'}, {'section': 'Herbal'}, {'hand': '1'}
- clean_only: drop words with unreadable or rare (high-ascii) characters
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpus  # noqa: E402
from metrics import Text  # noqa: E402
from voytok import units  # noqa: E402


def build(scheme="eva", comma_is_space=True, locus="paragraph", subset=None,
          clean_only=True, include_holdout=False, name=None, only_holdout=False) -> Text:
    df = corpus.load(include_holdout=include_holdout, only_holdout=only_holdout)
    if locus != "all":
        df = df[df.locus_generic == locus]
    for k, v in (subset or {}).items():
        df = df[df[k].isin(v if isinstance(v, (list, tuple, set)) else [v])]
    lines, meta = [], []
    for (page, locid), g in df.groupby(["page", "locus"], sort=False):
        ws, bad = [], False
        for w, sep, ok in zip(g.word, g.sep_before, g.clean):
            if not comma_is_space and sep == "," and ws:
                ws[-1] = ws[-1] + w
            else:
                ws.append(w)
        if clean_only:
            ws = [w for w in ws if "?" not in w and all(ord(c) < 128 for c in w)]
        ws = [tuple(units(w, scheme)) for w in ws if w]
        if ws:
            lines.append(ws)
            meta.append(dict(page=page, locus=locid, par_start=bool(g.par_start_line.iloc[0]),
                             section=g.section.iloc[0], currier=g.currier.iloc[0], hand=g.hand.iloc[0]))
    return Text(name or f"Voynich[{scheme}]", lines, meta)
