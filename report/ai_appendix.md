# Use of AI (2 pages maximum) — running log

| Date | Who | Tool | Used for | How we checked it |
|---|---|---|---|---|
| 2026-12-22 | Ibrar | Claude | `shared/table.py`, `shared/plot_loglik.py`, missing-value check in `regress.R`, all of `sc/` | Claude ran it on the 450 sentences with simulated reading times and a dummy model. TODO, by us: `sc/check_reference.py`; read the code; check main verbs by hand on a few sentences per condition |
| 2026-12-22 | Ibrar | Claude | Check of `shared/surprisal.py` | Compared with the authors' published GPT-2 small values on 60 sentences: r = 0.998 on the 720 words that are not sentence-final, exact match once the space after the word is counted |
| 2026-12-28 | Ibrar | Claude | Cleaning rule in `sc/data.py` | The files contained RTs from 1 ms to 17 min. Dropping trials with any RT outside 100-3000 ms gives exactly the paper's 27,103 and 13,663 trials and its six condition means |
| 2026-12-28 | Ibrar | Claude | Exercises 2 and 4 (surprisals run on Colab), `sc/05_robustness.R`, `sc/06_compare.py` | Verbs, distances and conditions checked against the dataset for all 450 sentences; λ_sc rechecked with S = 200 and by resampling item sets. TODO, by us: read the code, rerun the R scripts ourselves |
