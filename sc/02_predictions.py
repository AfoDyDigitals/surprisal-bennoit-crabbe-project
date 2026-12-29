"""Ex 2(b)(c): what each predictor predicts, before looking at any reading time.

Usage: python sc/02_predictions.py [surprisal file, default data/sc_surprisal.csv]
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from shared.table import surp_cols

d = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "data/sc_surprisal.csv")
SURPS = surp_cols(d)

pp = d[d.split == "control"].groupby("distance")[SURPS].mean()
print("Ex 2(b): control items, mean surprisal (bits) by distance\n", pp.round(2).to_string(), "\n", sep="")
fig, ax = plt.subplots(figsize=(6, 3.8))
for s in SURPS:
    lab = "full" if s == "surp_full" else "λ = " + s[8:]
    ax.plot(pp.index, pp[s], "o--" if s == "surp_full" else "o-", label=lab)
ax.set(xlabel="subject–verb distance (words)", ylabel="mean surprisal of main verb (bits)",
       xticks=[0, 4, 9])
ax.legend(loc="center left", bbox_to_anchor=(1, 0.5), frameon=False)
fig.tight_layout()
fig.savefig("results/sc_predictions.png", dpi=200)

crit = d[d.split == "critical"]
print("Critical items, mean by condition\n",
      crit.groupby("condition")[SURPS].mean().round(2).to_string(), "\n", sep="")
wide = crit.pivot(index="item", columns="condition", values=SURPS)
print("Ex 2(c): paired difference over item sets; negative = double predicted faster")
for a, b in [("2xSRC", "SRC"), ("2xORC", "ORC")]:
    for s in SURPS:
        x = wide[s][a] - wide[s][b]
        print(f"  {a} - {b}  {s:10s} {x.mean():+.2f}  (SE {x.sem():.2f})")
