Natural Stories (Exercises 1 and 3). Easiest: open `ns/run_colab.ipynb` in Colab with a GPU.

```bash
git clone https://github.com/languageMIT/naturalstories data/naturalstories
python ns/01_surprisal.py   # Ex 1(b)(c), GPU; resumable, one file per story
python ns/02_checks.py      # Ex 1(a)(c)(d);  "python ns/02_checks.py tokens" for 1(b)
python ns/03_table.py       # Ex 1(e) -> data/ns_verbs.csv
Rscript shared/regress.R data/ns_verbs.csv results/ns_loglik.csv          # Ex 3(a)
python shared/plot_loglik.py results/ns_loglik.png results/ns_loglik.csv  # Ex 3(b)
```

Choices made here (say them in the report):
- Distance counts reading words (zones) between subject and verb. No zone is punctuation alone.
- `item` = the verb token (`s<story>_z<zone>`), not the story.
- One verb whose subject sits in the same word (*it's*) is dropped: 927 verbs, 104 at distance >= 4.
- `freq` and `length` come from `shared/table.py`, the same as StructuralCost.
