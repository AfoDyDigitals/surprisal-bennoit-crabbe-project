"""Ex 2(b)(c): what each predictor predicts, before looking at any reading time."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

SURPS = ["surp_full", "surp_lam8", "surp_lam4", "surp_lam2", "surp_lam1"]
d = pd.read_csv("data/sc_surprisal.csv")

pp = d[d.split == "control"].groupby("distance")[SURPS].mean()
print("Ex 2(b): control items, mean surprisal (bits) by distance\n", pp.round(2), "\n", sep="")
fig, ax = plt.subplots(figsize=(5, 3.8))
for s in SURPS:
    lab = "full" if s == "surp_full" else "λ = " + s[8:]
    ax.plot(pp.index, pp[s], "o--" if s == "surp_full" else "o-", label=lab)
ax.set(xlabel="subject–verb distance (words)", ylabel="mean surprisal of main verb (bits)",
       xticks=[0, 4, 9])
ax.legend()
fig.tight_layout()
fig.savefig("results/sc_predictions.png", dpi=200)

crit = d[d.split == "critical"]
print("Critical items, mean by condition\n",
      crit.groupby("condition")[SURPS].mean().round(2), "\n", sep="")
wide = crit.pivot(index="item", columns="condition", values=SURPS)
print("Ex 2(c): paired difference over item sets; negative = double predicted faster")
for a, b in [("2xSRC", "SRC"), ("2xORC", "ORC")]:
    for s in SURPS:
        x = wide[s][a] - wide[s][b]
        print(f"  {a} - {b}  {s:10s} {x.mean():+.2f}  (SE {x.sem():.2f})")
