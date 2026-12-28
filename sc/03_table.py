"""Ex 2(d): sc_verbs.csv, one row per participant x main verb."""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import pandas as pd

from data import load
from shared.table import finalize

d = load()
verbs = d.loc[d["wordID"] == d["root_i"], ["participantID", "sent", "reactionTime", "accuracy"]]
verbs = verbs.rename(columns={"participantID": "subject", "reactionTime": "RT"})
if verbs.duplicated(["subject", "sent"]).any():
    raise ValueError("a participant has two rows for the same verb")
verbs = verbs.dropna(subset=["RT"])
t = verbs.merge(pd.read_csv("data/sc_surprisal.csv"), on="sent", how="left", validate="m:1")
finalize(t, "data/sc_verbs.csv", extra=["condition", "split", "accuracy"])
