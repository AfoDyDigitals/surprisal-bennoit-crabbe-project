"""Compare our full surprisal with the GPT-2 small values published by the dataset's authors.

Evidence for the AI appendix that surprisal.py is right. Their sentences are lowercased and
unpunctuated, so we score exactly those strings. Their first word is skipped, and their log
base is not documented, so the check is a correlation near 1 with a constant ratio
(1 if they use bits, 1.44 if nats).
Only exp_1 is used: the exp_2 GPT-2 small file in their repo is a copy of exp_1.
"""

import pathlib
import sys
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import numpy as np

from shared.surprisal import full_surprisal

BASE = "https://raw.githubusercontent.com/NinaNusb/lm-human-processing/HEAD/data/"


def lines(p):
    return urllib.request.urlopen(BASE + p).read().decode().splitlines()


sents = lines("processed/behavioral/exp_1/sentences/behavioral_sentences.txt")[:60]
ref = lines("outputs/surprisal/exp_1/formatted_word_prob_gpt2_small.txt")[:60]
ours, theirs = [], []
for s, r in zip(sents, ref):
    w, r = s.split(), [float(x) for x in r.split()]
    assert len(w) == len(r), s
    ours += [full_surprisal(w[:i], w[i]) for i in range(1, len(w))]
    theirs += r[1:]
ours, theirs = np.array(ours), np.array(theirs)
ratio = ours / theirs
print(f"{len(ours)} words, r = {np.corrcoef(ours, theirs)[0, 1]:.4f}, "
      f"median ratio = {np.median(ratio):.3f}, "
      f"IQR = {np.percentile(ratio, 25):.3f}-{np.percentile(ratio, 75):.3f}")
