"""Single entry point for analysis code to read the corpus.

The holdout (data/holdout.json) is excluded unless include_holdout=True is passed
explicitly. Validation code must say so in its own docstring.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def load(include_holdout: bool = False, clean_only: bool = False, only_holdout: bool = False) -> pd.DataFrame:
    """only_holdout=True is for the validation step only (registered rules in hypotheses.md)."""
    df = pd.read_parquet(ROOT / "data/corpus.parquet")
    if df["holdout"].isna().any():
        raise RuntimeError("holdout not defined: run src/make_holdout.py, then src/build_corpus.py")
    if only_holdout:
        df = df[df["holdout"].astype(bool)]
    elif not include_holdout:
        df = df[~df["holdout"].astype(bool)]
    if clean_only:
        df = df[df["clean"]]
    return df.reset_index(drop=True)
