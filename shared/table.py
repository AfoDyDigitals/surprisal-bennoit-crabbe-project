"""Shared table code: frequency, length, z-scoring and the final checks.

Both halves use this, for the same reason they share surprisal.py: if freq, length or
the scaling differ between datasets, the two baselines differ and so do the gains over them.
"""

import re

import numpy as np
from wordfreq import zipf_frequency

SURPS = ["surp_full", "surp_lam1", "surp_lam2", "surp_lam4", "surp_lam8"]
CONTROLS = ["freq", "length", "freq_prev", "length_prev"]
PREDICTORS = CONTROLS + ["distance"] + SURPS + [s + "_prev" for s in SURPS]


def word_controls(word):
    """(freq, length): Zipf (log10) frequency, and length without edge punctuation."""
    core = re.sub(r"^\W+|\W+$", "", word)
    return zipf_frequency(core, "en"), len(core)


def finalize(df, path, extra=()):
    """Check, z-score the predictors over the rows of the table, and save.

    df needs subject, item, RT (ms) and every column in PREDICTORS.
    The unscaled distance is kept as distance_raw.
    """
    df = df.copy()
    df["logRT"] = np.log(df["RT"])
    df["distance_raw"] = df["distance"]
    cols = ["subject", "item", "logRT"] + PREDICTORS
    missing = df[cols].isna().sum()
    if missing.any():
        raise ValueError(f"missing values:\n{missing[missing > 0]}")
    if not np.isfinite(df[["logRT"] + PREDICTORS].to_numpy(float)).all():
        raise ValueError("infinite values (RT of 0?)")
    for c in PREDICTORS:
        df[c] = (df[c] - df[c].mean()) / df[c].std()
    df[cols + ["distance_raw", *extra]].to_csv(path, index=False)
    print(f"{path}: {len(df)} rows, {df.subject.nunique()} subjects, {df.item.nunique()} items")
