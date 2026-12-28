"""Ex 1(e): ns_verbs.csv, one row per participant x verb (areas of interest only).

item = the verb token (s<story>_z<zone>): each verb is read by many participants, like an
item set in StructuralCost. Using the story (10 levels) would be far too coarse.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import pandas as pd

from data import aoi, load_rts
from shared.table import finalize, surp_cols, word_controls

s = pd.read_csv("data/ns_surprisal.csv")
SURPS = surp_cols(s)
prev = s[["story", "zone", "word"] + SURPS].copy()
prev["zone"] += 1                                  # the word before zone z is zone z - 1
prev = prev.rename(columns={"word": "word_prev", **{c: c + "_prev" for c in SURPS}})

v = aoi()[["story", "zone", "distance"]]
v = v.merge(s, on=["story", "zone"], validate="1:1").merge(prev, on=["story", "zone"], validate="1:1")
v["freq"], v["length"] = zip(*v.word.map(word_controls))
v["freq_prev"], v["length_prev"] = zip(*v.word_prev.map(word_controls))
v["item"] = "s" + v.story.astype(str) + "_z" + v.zone.astype(str)   # text, not "1.10" (read back as 1.1)

t = load_rts().merge(v.drop(columns="word"), on=["story", "zone"], validate="m:1")
finalize(t, "data/ns_verbs.csv", extra=["story", "zone"])
