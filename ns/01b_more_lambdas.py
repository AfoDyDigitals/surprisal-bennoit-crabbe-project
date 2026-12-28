"""Add lambda = 16 and 32 to data/ns_surprisal.csv (best lambda was 8, the edge of the grid).

Only the words the table needs: the verbs and the word before each. About 5 min on a GPU.
Run from the repo root after 01_surprisal.py: python ns/01b_more_lambdas.py
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import pandas as pd
from tqdm import tqdm

from data import aoi, load_rts, stories
from shared.surprisal import lossy_surprisal, reset_rng

NEW = [16, 32]
extra = pathlib.Path("data/ns_surprisal/extra_lambdas.csv")   # kept on Drive, like the stories

if not extra.exists():
    words = stories(load_rts())
    need = sorted({(r.story, z) for r in aoi().itertuples() for z in (r.zone, r.zone - 1)})
    reset_rng(100)
    rows = pd.DataFrame(need, columns=["story", "zone"])
    for lam in NEW:
        rows[f"surp_lam{lam}"] = [lossy_surprisal(words[st][:z - 1], words[st][z - 1], lam)
                                  for st, z in tqdm(need, desc=f"λ = {lam}")]
    rows.to_csv(extra, index=False)

f = "data/ns_surprisal.csv"
s = pd.read_csv(f).drop(columns=[f"surp_lam{l}" for l in NEW], errors="ignore")
e = pd.read_csv(extra)
s = s.merge(e, on=["story", "zone"], how="left", validate="1:1")
s.to_csv(f, index=False)
need = e
print(f"{f}: added {', '.join(f'surp_lam{l}' for l in NEW)} for {len(need)} words")
