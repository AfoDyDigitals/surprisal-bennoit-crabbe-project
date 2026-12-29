"""Ex 4(e): gain over the baseline against lambda, Natural Stories and StructuralCost side by side."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PANELS = [("Natural Stories (verbs)", [("results/ns_loglik.csv", "S = 20", "#c0504d"),
                                      ("results/ns_S200_loglik.csv", "S = 200", "#1f6f8b")]),
          ("StructuralCost (main verbs)", [("results/sc_loglik.csv", "S = 20", "#c0504d"),
                                           ("results/sc_S200_loglik.csv", "S = 200", "#1f6f8b")])]
fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
for ax, (title, files) in zip(axes, PANELS):
    for f, lab, col in files:
        d = pd.read_csv(f).set_index("model")
        g = 1000 * (d.loglik - d.loglik["base"]) / d.n
        lam = sorted(int(m[3:]) for m in g.index if m.startswith("lam"))
        y = [g[f"lam{l}"] for l in lam]
        ax.plot(lam, y, "o-", c=col, label=f"lossy, {lab}")
        b = y.index(max(y))
        ax.plot(lam[b], y[b], "o", ms=11, mfc="none", mec=col)
    ax.axhline(g["full"], ls="--", c="gray",
               label="full surprisal (200 words)" if title.startswith("Natural") else "full surprisal (whole sentence)")
    if title.startswith("Natural"):           # same 20-word window as lossy surprisal
        d20 = pd.read_csv("results/ns_full20_loglik.csv").set_index("model")
        ax.axhline(1000 * (d20.loglik["full"] - d20.loglik["base"]) / d20.n.iloc[0], ls=":", c="gray",
                   label="full surprisal (20 words)")
    ax.set(xscale="log", xticks=lam, xticklabels=lam, xlabel="λ (small = forgets fast)", title=title)
    ax.set_ylim(0)
    ax.minorticks_off()
    ax.legend(frameon=False, loc="lower right")
axes[0].set_ylabel("ΔlogLik per observation (× 1000)")
fig.tight_layout()
fig.savefig("results/both_loglik.png", dpi=200)
