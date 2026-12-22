"""Ex 1(a), 1(c), 1(d): forgetting curve, lossy vs. full surprisal, distance distribution.

Run after 01_surprisal.py. 1(b)'s token check: python ns/02_checks.py tokens
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from data import aoi

LAMS = [1, 2, 4, 8]

if sys.argv[1:] == ["tokens"]:          # Ex 1(b): imports GPT-2, so only on request
    from shared.surprisal import word_tokens
    for w in ["England", "England,", "boar's", "boar", "Bradford"]:
        print(f"{w!r:12} -> {word_tokens(w)}")
    sys.exit()

# Ex 1(a): rho(d) = exp(-d/lambda); kept with prob 1/2 at d = lambda * ln 2
d = np.arange(1, 21)
fig, ax = plt.subplots(figsize=(5, 3.5))
for lam in LAMS:
    ax.plot(d, np.exp(-d / lam), "o-", ms=3, label=f"λ = {lam}")
    print(f"λ = {lam}: half-life d = {lam * np.log(2):.2f} words; "
          f"previous word (d=1) kept with p = {np.exp(-1 / lam):.2f}")
ax.axhline(0.5, ls=":", c="gray")
ax.set(xlabel="distance to target d (words)", ylabel="ρ(d), probability kept", xticks=[1, 5, 10, 15, 20])
ax.legend()
fig.tight_layout()
fig.savefig("results/ns_rho.png", dpi=200)

# Ex 1(c): lossy vs. full, word by word and on average
s = pd.read_csv("data/ns_surprisal.csv")
print("\nEx 1(c): mean surprisal (bits)\n", s[["surp_full"] + [f"surp_lam{l}" for l in LAMS]].mean().round(2), sep="")
for l in LAMS:
    print(f"λ = {l}: lossy > full on {100 * (s[f'surp_lam{l}'] > s.surp_full).mean():.1f}% of words, "
          f"mean gap {(s[f'surp_lam{l}'] - s.surp_full).mean():+.2f} bits")
print("\nA few words (lossy should approach full as λ grows):")
print(s.sample(8, random_state=0)[["word", "surp_full"] + [f"surp_lam{l}" for l in LAMS]].round(2).to_string(index=False))

# Ex 1(d): distance distribution of the areas of interest
a = aoi()
print(f"\nEx 1(d): {len(a)} verbs with a left subject; "
      f"{(a.distance >= 4).sum()} at distance >= 4 "
      f"(StructuralCost: 5 of the 6 critical conditions are at 4 or 9)")
fig, ax = plt.subplots(figsize=(5, 3.5))
c = a.distance.value_counts().sort_index()
ax.bar(c.index, c.values)
ax.set(xlabel="subject–verb distance (words)", ylabel="number of verbs", yscale="log")
fig.tight_layout()
fig.savefig("results/ns_distances.png", dpi=200)
