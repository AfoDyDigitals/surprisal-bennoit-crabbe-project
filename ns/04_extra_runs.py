"""Ibrar's two checks (PR #2), on the verbs and the word before each (1848 words). GPU.

1. S = 200 memory states instead of 20: does lambda = 8 still win?
   -> data/ns_surprisal_S200.csv
2. Full surprisal limited to the last 20 words, the same window as lossy surprisal:
   is full surprisal better because it sees 200 words?
   -> data/ns_surprisal_full20.csv (surp_full replaced, lossy columns unchanged)

Each piece is saved to data/ns_surprisal/ (on Drive) as it finishes, so a rerun resumes.
Run from the repo root after 01_surprisal.py and 01b_more_lambdas.py.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import pandas as pd
from tqdm import tqdm

from data import aoi, load_rts, stories
from shared.surprisal import D, LAMBDAS, full_surprisal, lossy_surprisal, reset_rng

keep = pathlib.Path("data/ns_surprisal")
words = stories(load_rts())
need = sorted({(r.story, z) for r in aoi().itertuples() for z in (r.zone, r.zone - 1)})
ctx = lambda st, z: (words[st][:z - 1], words[st][z - 1])


def column(name, fn):
    f = keep / f"extra_{name}.csv"
    if not f.exists():
        pd.DataFrame([(st, z, fn(*ctx(st, z))) for st, z in tqdm(need, desc=name)],
                     columns=["story", "zone", name]).to_csv(f, index=False)
    return pd.read_csv(f).set_index(["story", "zone"])[name]


base = pd.read_csv("data/ns_surprisal.csv").set_index(["story", "zone"])
rows = base.index.isin(need)

# 1. S = 200
s200 = base[rows].copy()
for lam in LAMBDAS:
    reset_rng(200 + lam)
    s200[f"surp_lam{lam}"] = column(f"S200_lam{lam}", lambda c, w: lossy_surprisal(c, w, lam, s=200))
s200.reset_index().to_csv("data/ns_surprisal_S200.csv", index=False)

# 2. full surprisal, 20-word window
f20 = base[rows].copy()
f20["surp_full"] = column("full20", lambda c, w: full_surprisal(c, w, w_window=D))
f20.reset_index().to_csv("data/ns_surprisal_full20.csv", index=False)
print("saved data/ns_surprisal_S200.csv and data/ns_surprisal_full20.csv")
