Put the corpora here (not committed).

- StructuralCost (needed by `run_all.sh`): `StructuralCost_critical.csv` and `StructuralCost_control.csv`
  from https://nakala.fr/10.34847/nkl.7c467lyv (CC BY-NC 4.0)
- Natural Stories: `git clone https://github.com/languageMIT/naturalstories data/naturalstories`

StructuralCost is NOT cleaned, despite its README: `sc/data.py` drops every trial with an RT
outside 100-3000 ms, which reproduces the paper's trial counts and condition means.
