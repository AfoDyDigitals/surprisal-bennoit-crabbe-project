"""Gain in log-likelihood per observation against lambda (Ex 3(b), 4(b), 4(e)).

python shared/plot_loglik.py results/fig.png results/sc_loglik.csv [results/ns_loglik.csv]
"""

import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

out, files = sys.argv[1], sys.argv[2:]
fig, axes = plt.subplots(1, len(files), figsize=(4.5 * len(files), 3.5), squeeze=False)
for ax, f in zip(axes[0], files):
    d = pd.read_csv(f).set_index("model")
    gain = (d.loglik - d.loglik["base"]) / d.n
    LAMS = sorted(int(m[3:]) for m in d.index if m.startswith("lam"))
    lam = [gain[f"lam{l}"] for l in LAMS]
    best = LAMS[lam.index(max(lam))]
    ax.plot(LAMS, lam, "o-", label="lossy surprisal")
    ax.axhline(gain["full"], ls="--", c="gray", label="full surprisal")
    ax.set(xscale="log", xticks=LAMS, xticklabels=LAMS, xlabel="λ",
           ylabel="ΔlogLik per observation", title=f.split("/")[-1].split("_")[0].upper())
    ax.minorticks_off()
    ax.legend()
    print(f, "\n", gain.to_string(), f"\nbest lambda = {best}", sep="")
    if best in (LAMS[0], LAMS[-1]):
        print("NOTE: best lambda is at the edge of the grid; the true optimum may lie outside.")
fig.tight_layout()
fig.savefig(out, dpi=200)
