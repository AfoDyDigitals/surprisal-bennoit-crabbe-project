"""Shared surprisal code. Both halves of the project import this file.

Do not edit on a feature branch — changes go through a PR both partners review.
If the two halves compute surprisal differently, the two lambdas are not comparable
and the project's question cannot be answered.
"""

import numpy as np
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

LAMBDAS = (1, 2, 4, 8, 16, 32)   # forgetting rates used everywhere
S = 20                   # memory states per word
D = 20                   # context window for lossy surprisal (words)
W = 200                  # context window for full surprisal (words)
SEED = 0

_dev = "cuda" if torch.cuda.is_available() else "cpu"
_tok = AutoTokenizer.from_pretrained("gpt2")
_lm = AutoModelForCausalLM.from_pretrained("gpt2").to(_dev).eval()
_rng = np.random.default_rng(SEED)


def reset_rng(seed=SEED):
    """Call at the start of a run so results are reproducible."""
    global _rng
    _rng = np.random.default_rng(seed)


def surprisal_batch(contexts, target):
    """-log2 P(target | context) in bits, for each context (a list of words)."""
    tgt = _tok.encode(" " + target)
    seqs = [[_tok.bos_token_id] + (_tok.encode(" ".join(c)) if c else []) + tgt
            for c in contexts]
    lens = torch.tensor([len(s) for s in seqs])
    ids = torch.full((len(seqs), int(lens.max())), _tok.eos_token_id)
    for b, s in enumerate(seqs):
        ids[b, :len(s)] = torch.tensor(s)
    mask = (torch.arange(ids.shape[1])[None, :] < lens[:, None]).long()
    with torch.no_grad():
        logp = torch.log_softmax(
            _lm(ids.to(_dev), attention_mask=mask.to(_dev)).logits, dim=-1)
    out = []
    for b, s in enumerate(seqs):
        n = len(s) - len(tgt)                      # first target token position
        out.append(-sum(logp[b, n - 1 + j, t].item()
                        for j, t in enumerate(tgt)) / np.log(2))
    return np.array(out)


def keep_prob(d, lam):
    """Probability a word d words back is still remembered."""
    return np.exp(-np.asarray(d) / lam)


def sample_memory(context_words, lam, d_window=D):
    """One memory state: keep each of the last d_window words with prob exp(-d/lam)."""
    ctx = context_words[-d_window:]
    d = np.arange(len(ctx), 0, -1)                 # distance to target
    keep = _rng.random(len(ctx)) < keep_prob(d, lam)
    return [w for w, k in zip(ctx, keep) if k]


def full_surprisal(context_words, target, w_window=W):
    return surprisal_batch([context_words[-w_window:]], target)[0]


def lossy_surprisal(context_words, target, lam, s=S, d_window=D):
    """Average surprisal over s memory states. One forward pass for all s."""
    states = [sample_memory(context_words, lam, d_window) for _ in range(s)]
    return surprisal_batch(states, target).mean()


def all_surprisals(context_words, target, lambdas=LAMBDAS, s=S):
    """{'surp_full':..., 'surp_lam1':..., ...} — the predictor set for one word."""
    out = {"surp_full": full_surprisal(context_words, target)}
    for lam in lambdas:
        out[f"surp_lam{lam}"] = lossy_surprisal(context_words, target, lam, s)
    return out


def word_tokens(word):
    """Ex 1(b): inspect how GPT-2 splits a word into subword tokens."""
    return _tok.convert_ids_to_tokens(_tok.encode(" " + word))
