"""Load Natural Stories: reading times, story texts, and the verbs with a subject to their left."""

import pandas as pd

ROOT = "data/naturalstories"
RTS = f"{ROOT}/naturalstories_RTS/processed_RTs.tsv"
UD = f"{ROOT}/parses/ud/stories-aligned.conllx"


def load_rts():
    """One row per participant x word: subject, story, zone, word, RT (ms).

    Already filtered by the corpus authors (RT 100-3000 ms, comprehension >= 5/6)."""
    d = pd.read_csv(RTS, sep="\t")
    return d.rename(columns={"WorkerId": "subject", "item": "story"})[
        ["subject", "story", "zone", "word", "RT"]]


def stories(rts):
    """{story: [word, word, ...]} in reading order; zone z is at index z - 1."""
    w = rts.drop_duplicates(["story", "zone"]).sort_values(["story", "zone"])
    out = {s: g.word.tolist() for s, g in w.groupby("story")}
    for s, g in w.groupby("story"):
        if g.zone.tolist() != list(range(1, len(g) + 1)):
            raise ValueError(f"story {s}: zones missing")
    return out


def aoi():
    """Ex 1(d): verbs (VB*) with an nsubj/nsubjpass dependent to their left.

    Distance = number of words (zones) strictly between subject and verb. Zones are the
    words as read, and none of them is punctuation alone, so punctuation is excluded.
    A subject in the same zone as its verb (it's) has no word of its own: dropped."""
    rows, sent = [], []

    def flush():
        for t in sent:
            if not t["tag"].startswith("VB"):
                continue
            subj = [s for s in sent if s["head"] == t["i"] and s["i"] < t["i"]
                    and s["rel"] in ("nsubj", "nsubjpass")]
            if subj and subj[0]["zone"] < t["zone"]:
                rows.append(dict(story=t["story"], zone=t["zone"], verb=t["form"],
                                 subj=subj[0]["form"],
                                 distance=t["zone"] - subj[0]["zone"] - 1))

    for line in open(UD):
        c = line.rstrip("\n").split("\t")
        if len(c) < 10:
            flush()
            sent = []
            continue
        story, zone = c[9].split("=")[1].split(".")[:2]
        sent.append(dict(i=int(c[0]), form=c[1], tag=c[3], head=int(c[6]), rel=c[7],
                         story=int(story), zone=int(zone)))
    flush()
    return pd.DataFrame(rows).drop_duplicates(["story", "zone"])
