"""Shared table code: frequency, length, z-scoring and the final checks.

Both halves use this, for the same reason they share surprisal.py: if freq, length or
the scaling differ between datasets, the two baselines differ and so do the gains over them.
"""

import re

import numpy as np
from wordfreq import zipf_frequency

CONTROLS = ["freq", "length", "freq_prev", "length_prev"]


def surp_cols(df):
    """The surprisal columns present: surp_full, then surp_lam<k> by increasing k."""
    lams = sorted((c for c in df.columns if re.fullmatch(r"surp_lam\d+", c)), key=lambda c: int(c[8:]))
    return (["surp_full"] if "surp_full" in df.columns else []) + lams


def predictors(df):
    s = surp_cols(df)
    return CONTROLS + ["distance"] + s + [c + "_prev" for c in s]


def word_controls(word):
    """(freq, length): Zipf (log10) frequency, and length without edge punctuation."""
    core = re.sub(r"^\W+|\W+$", "", word)
    return zipf_frequency(core, "en"), len(core)


def finalize(df, path, extra=()):
    """Check, z-score the predictors over the rows of the table, and save.

    df needs subject, item, RT (ms), the controls, distance, and each surprisal with _prev.
    The unscaled distance is kept as distance_raw.
    """
    df = df.copy()
    df["logRT"] = np.log(df["RT"])
    df["distance_raw"] = df["distance"]
    pred = predictors(df)
    cols = ["subject", "item", "logRT"] + pred
    missing = df[cols].isna().sum()
    if missing.any():
        raise ValueError(f"missing values:\n{missing[missing > 0]}")
    if not np.isfinite(df[["logRT"] + pred].to_numpy(float)).all():
        raise ValueError("infinite values (RT of 0?)")
    for c in pred:
        df[c] = (df[c] - df[c].mean()) / df[c].std()
    df[cols + ["distance_raw", *extra]].to_csv(path, index=False)
    print(f"{path}: {len(df)} rows, {df.subject.nunique()} subjects, {df.item.nunique()} items")
