# Lossy-Context Surprisal — LING-218 project

Does a single forgetting rate λ fit best on both naturalistic and controlled reading data?

## Layout

```
shared/                   # both halves use these; change only by reviewed PR
  surprisal.py            # full + lossy surprisal, GPT-2 small
  table.py                # freq, length, z-scoring, checks
  regress.R               # the lme4 models
  plot_loglik.py          # ΔlogLik against λ, one or two datasets
ns/                       # Natural Stories — Exercises 1 and 3 (Dayo)
sc/                       # StructuralCost — Exercises 2 and 4 (Ibrar)
data/                     # not in git, see data/README.md
results/                  # *_loglik.csv and figures
report/                   # main text, AI appendix
```

## Who does what

| | Dayo | Ibrar |
|---|---|---|
| Dataset | Natural Stories | StructuralCost |
| Exercises | 1, 3 | 2, 4(a)–(d) |
| Outputs | `ns_verbs.csv`, `ns_loglik.csv`, λ_nat | `sc_verbs.csv`, `sc_loglik.csv`, λ_sc |

Together: `shared/`, Exercise 4(e), the report, the AI appendix.
Ibrar needs λ_nat from Dayo for 4(c) and 4(d).

## Setup

```bash
pip install torch transformers pandas numpy matplotlib wordfreq
R -e 'install.packages("lme4")'
```

## Run StructuralCost (from the repo root)

```bash
python sc/check_reference.py       # our full surprisal against the authors' values
python sc/01_surprisal.py          # Ex 2(a); no GPU needed
python sc/02_predictions.py        # Ex 2(b)(c)
python sc/03_table.py              # Ex 2(d) -> data/sc_verbs.csv
Rscript shared/regress.R data/sc_verbs.csv results/sc_loglik.csv     # Ex 4(a)
python shared/plot_loglik.py results/sc_loglik.png results/sc_loglik.csv   # Ex 4(b)
Rscript sc/04_extra.R data/sc_verbs.csv 8                          # Ex 4(c)(d), 8 = λ_nat
```

Robustness of λ_sc: `Rscript sc/05_robustness.R data/sc_verbs.csv 100`.
200 samples per word: `python sc/01_surprisal.py 200`, then the same steps, saving `results/sc_S200_loglik.csv`.
Both datasets, Ex 4(e): `python sc/06_compare.py`

## Table columns

`subject, item, logRT, freq, length, freq_prev, length_prev, distance,
surp_full, surp_lam1, surp_lam2, surp_lam4, surp_lam8`, each surprisal also with `_prev`.
`distance_raw` is the unscaled distance. `sc_verbs.csv` adds `condition` and `split`.

Get `freq` and `length` from `word_controls` and save with `finalize` (both in
`shared/table.py`). `finalize` z-scores the predictors and refuses missing values.

## Git

- Work on `ns/<thing>` or `sc/<thing>` branches; everything lands in `main` by pull request.
- `shared/` changes need the other person's review.
- Clear notebook outputs before committing: `jupyter nbconvert --clear-output --inplace`.
