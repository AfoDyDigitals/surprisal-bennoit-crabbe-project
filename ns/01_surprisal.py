"""Ex 1(b)(c): full and lossy surprisal of every word of Natural Stories. Needs a GPU.

Run from the repo root: python ns/01_surprisal.py
Saves one file per story in data/ns_surprisal/, and skips stories already done,
so if Colab disconnects, just run it again.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import pandas as pd
from tqdm import tqdm

from data import load_rts, stories
from shared.surprisal import all_surprisals, reset_rng

out = pathlib.Path("data/ns_surprisal")
out.mkdir(parents=True, exist_ok=True)
for story, words in stories(load_rts()).items():
    f = out / f"story{story:02d}.csv"
    if f.exists():
        continue
    reset_rng(story)                    # each story reproducible on its own
    rows = []
    for i in tqdm(range(len(words)), desc=f"story {story}"):
        # context restarts at the start of each story; the first word has none
        rows.append(dict(story=story, zone=i + 1, word=words[i],
                         **all_surprisals(words[:i], words[i])))
    pd.DataFrame(rows).to_csv(f, index=False)

d = pd.concat(pd.read_csv(f) for f in sorted(out.glob("story*.csv")))
d.to_csv("data/ns_surprisal.csv", index=False)
print(f"data/ns_surprisal.csv: {len(d)} words (expected 10256)")
