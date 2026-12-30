#!/usr/bin/env bash
# Reproduce every table and figure in the report.
#
#   bash run_all.sh                 reuse the GPT-2 surprisal in cache/ (CPU, about 10 min)
#   bash run_all.sh --from-scratch  recompute the surprisal too (needs a GPU, about 2 hours)
#
# Needs Python 3, R and git. StructuralCost is not on GitHub: put StructuralCost_critical.csv
# and StructuralCost_control.csv (https://nakala.fr/10.34847/nkl.7c467lyv) in data/ first.
# Everything printed is also saved to results/run_all.log.

set -euo pipefail
cd "$(dirname "$0")"
mkdir -p data results
exec > >(tee results/run_all.log) 2>&1
step() { printf '\n==== %s\n' "$*"; }

step "Setup"
for f in StructuralCost_critical.csv StructuralCost_control.csv; do
  [ -f "data/$f" ] || { echo "Missing data/$f: see data/README.md"; exit 1; }
done
[ -d data/naturalstories ] || git clone -q --depth 1 https://github.com/languageMIT/naturalstories data/naturalstories
# Missing Python packages go into .venv: many systems refuse a system-wide pip install.
need="pandas, numpy, matplotlib, wordfreq, tqdm"
pkgs="-r requirements.txt"
if [ "${1:-}" = "--from-scratch" ]; then need="$need, torch, transformers"; pkgs="$pkgs torch transformers"; fi
if ! python3 -c "import $need" 2>/dev/null; then
  [ -d .venv ] || python3 -m venv .venv
  if [ -f .venv/bin/activate ]; then . .venv/bin/activate; else . .venv/Scripts/activate; fi
  python3 -m pip install -q $pkgs
fi
# lme4 goes into the user's own R library, which needs no administrator rights.
Rscript -e 'if (!requireNamespace("lme4", quietly = TRUE)) {
  lib <- Sys.getenv("R_LIBS_USER"); dir.create(lib, recursive = TRUE, showWarnings = FALSE)
  install.packages("lme4", lib = lib, repos = "https://cloud.r-project.org") }'

if [ "${1:-}" = "--from-scratch" ]; then
  step "GPT-2 surprisal (Ex 1(b)(c), 2(a))"
  python3 ns/01_surprisal.py
  python3 ns/01b_more_lambdas.py
  python3 ns/04_extra_runs.py
  python3 sc/01_surprisal.py 200 && mv data/sc_surprisal.csv data/sc_surprisal_S200.csv
  python3 sc/01_surprisal.py
else
  step "Using the cached GPT-2 surprisal in cache/"
  cp cache/*.csv data/
fi

step "Natural Stories: Ex 1(a)(c)(d)"
python3 ns/02_checks.py
for v in "" _S200 _full20; do
  step "Natural Stories: table and models (Ex 1(e), 3) ${v:-S = 20}"
  python3 ns/03_table.py "data/ns_surprisal$v.csv" "data/ns_verbs$v.csv"
  Rscript shared/regress.R "data/ns_verbs$v.csv" "results/ns${v}_loglik.csv"
  python3 shared/plot_loglik.py "results/ns${v}_loglik.png" "results/ns${v}_loglik.csv"
done

step "StructuralCost: predictions before reading times (Ex 2(b)(c), Figure 1)"
python3 sc/02_predictions.py data/sc_surprisal_S200.csv
for v in "" _S200; do
  step "StructuralCost: table and models (Ex 2(d), 4(a)-(d)) ${v:-S = 20}"
  python3 sc/03_table.py "data/sc_surprisal$v.csv" "data/sc_verbs$v.csv"
  Rscript shared/regress.R "data/sc_verbs$v.csv" "results/sc${v}_loglik.csv"
  python3 shared/plot_loglik.py "results/sc${v}_loglik.png" "results/sc${v}_loglik.csv"
  Rscript sc/04_extra.R "data/sc_verbs$v.csv" 8
done

step "StructuralCost: how firm is lambda (100 resamples of the item sets)"
Rscript sc/05_robustness.R data/sc_verbs_S200.csv 100

step "Both datasets: Figure 2 (Ex 4(e))"
python3 sc/06_compare.py
step "Done. Figures and tables are in results/, this log in results/run_all.log"
