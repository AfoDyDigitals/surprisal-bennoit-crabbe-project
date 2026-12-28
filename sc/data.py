"""Load StructuralCost and rebuild its 450 sentences."""

import pandas as pd

FILES = {"critical": "data/StructuralCost_critical.csv",
         "control": "data/StructuralCost_control.csv"}

# Labels used in the authors' files -> labels in the handout.
# "control" is the PP condition of the CRITICAL items, not the control items.
CONDITIONS = {"baseline-1": "Baseline", "baseline-2": "Baseline",
              "control": "PP", "pp-short": "PP", "pp-long": "PP9",
              "standard-subject": "SRC", "standard-object": "ORC",
              "nested-subject": "2xSRC", "nested-object": "2xORC"}


def load():
    """All rows, with split, item, sent and condition added.

    The CSVs are NOT cleaned, although their README says so (they hold RTs from 1 ms to
    17 min). As in the paper, a trial (one sentence read by one participant) is dropped
    if any of its RTs is outside 100-3000 ms. This gives exactly the published counts
    (27,103 critical and 13,663 control trials) and verb means by condition.
    """
    parts = []
    for split, path in FILES.items():
        d = pd.read_csv(path)
        d["split"] = split
        # set and sentence numbers may restart in each file, so prefix them
        d["item"] = split + "_" + d["setID"].astype(str)
        d["sent"] = split + "_" + d["sentID_in_dataset"].astype(str)
        ok = d["reactionTime"].between(100, 3000)
        d = d[ok.groupby([d["participantID"], d["sent"]]).transform("all")]
        parts.append(d)
    d = pd.concat(parts, ignore_index=True)
    unknown = set(d["sentence_structure"]) - set(CONDITIONS)
    if unknown:
        raise ValueError(f"unknown condition labels: {unknown}")
    d["condition"] = d["sentence_structure"].map(CONDITIONS)
    return d


def sentences(d):
    """One row per sentence: words, main-verb position, distance, condition, item, split.

    Words are pooled over participants, because rows with an excluded reading time
    may be absent and one participant's rows can then miss words.
    """
    out = []
    for sent, g in d.groupby("sent"):
        w = g.drop_duplicates(["wordID", "word"]).sort_values("wordID")
        if list(w["wordID"]) != list(range(len(w))):
            raise ValueError(f"{sent}: words missing or inconsistent")
        words = w["word"].astype(str).tolist()
        r = g.iloc[0]
        v, s = int(r["root_i"]), int(r["nsubj_i"])
        # root is a lemma (leave), the word is inflected (leaves, carries)
        if words[v].lower()[:2] != str(r["root"]).lower()[:2]:
            raise ValueError(f"{sent}: word {v} is {words[v]!r}, expected verb {r['root']!r}")
        if v - s - 1 != r["dep_length"]:
            raise ValueError(f"{sent}: distance {v - s - 1}, file says {r['dep_length']}")
        out.append(dict(sent=sent, words=words, verb_i=v, distance=v - s - 1,
                        condition=r["condition"], item=r["item"], split=r["split"]))
    return pd.DataFrame(out)
