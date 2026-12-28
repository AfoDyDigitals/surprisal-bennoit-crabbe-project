"""Ex 2(a): full and lossy surprisal of each main verb, and of the word before it.

Run from the repo root: python sc/01_surprisal.py [samples per word, default 20]
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import pandas as pd

from data import load, sentences
from shared.surprisal import S, all_surprisals, reset_rng
from shared.table import word_controls

n_samples = int(sys.argv[1]) if len(sys.argv) > 1 else S
reset_rng()
rows = []
for s in sentences(load()).sort_values("sent").itertuples():
    w, i = s.words, s.verb_i
    row = dict(sent=s.sent, item=s.item, split=s.split, condition=s.condition,
               distance=s.distance, verb=w[i])
    row["freq"], row["length"] = word_controls(w[i])
    row["freq_prev"], row["length_prev"] = word_controls(w[i - 1])
    row.update(all_surprisals(w[:i], w[i], s=n_samples))
    row.update({k + "_prev": v for k, v in all_surprisals(w[:i - 1], w[i - 1], s=n_samples).items()})
    rows.append(row)
out = pd.DataFrame(rows)
out.to_csv("data/sc_surprisal.csv", index=False)
print(f"data/sc_surprisal.csv: {len(out)} sentences (expected 450)")
