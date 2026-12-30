# StructuralCost results (Exercises 2 and 4) and Exercise 4(e)

GPT-2 small, shared code from `ns/setup`. S = memory samples per word.

## Data
The CSVs are not cleaned, although the README says so. Following the paper, a trial is dropped if any
of its RTs is outside 100-3000 ms. This leaves 40,766 trials (27,103 critical, 13,663 control), 475
participants, 90 item sets, and reproduces the paper's verb means. The files also include 19
participants below 70 % accuracy, who are in the published counts; removing them changes nothing below.
One control sentence (set 21, PP9) has a typo: "the gardeners ... cleans".

## 2(b) Predicted effect of distance, control items (S = 200)
Change in mean surprisal of the verb from distance 0 to 9, in bits (SE over 30 item sets):

| full | λ=1 | λ=2 | λ=4 | λ=8 | λ=16 | λ=32 |
|---|---|---|---|---|---|---|
| +0.79 (0.51) | +0.30 (0.18) | +0.23 (0.22) | +0.79 (0.28) | +1.33 (0.35) | +1.37 (0.40) | +1.21 (0.43) |

Lossy surprisal predicts locality clearly for λ = 4 to 32. For full surprisal the effect is not reliable.

## 2(c) Double minus single embedding (S = 200)
| | full | λ=4 | λ=8 | λ=16 |
|---|---|---|---|---|
| 2xSRC - SRC | -0.54 (0.27) | +0.42 (0.22) | +0.10 (0.24) | -0.15 (0.26) |
| 2xORC - ORC | +0.51 (0.19) | -0.32 (0.14) | -0.21 (0.17) | +0.15 (0.17) |

Readers are faster on both doubles. No predictor clearly predicts both.

## 4(a) Distance
Longer distance slows reading: +0.028 log ms per SD of distance, chi2(1) = 206.7, p < .001.

## 4(b) Best λ
ΔlogLik per observation x 1000:

| | full | λ=1 | λ=2 | λ=4 | λ=8 | λ=16 | λ=32 |
|---|---|---|---|---|---|---|---|
| S = 20 | 1.84 | 0.62 | 0.97 | 1.85 | 2.14 | **2.26** | 2.07 |
| S = 200 | 1.84 | 1.10 | 1.40 | 2.12 | **2.36** | 2.29 | 2.06 |

λ_sc = 16 with the handout's S = 20, but 8 with S = 200. The two are not distinguishable: over 100
resamples of the item sets (S = 200), λ=8 wins 47 times, 16 wins 32, 4 wins 17, 32 wins 2, 1 and 2 win once each.
The advantage of λ=8 over full surprisal is also not certain (95 % interval -0.1 to +1.2).

## 4(c) Does surprisal explain the distance effect? (λ_nat = 8)
Shrinkage of the distance coefficient: full 0.8 %, lossy 12.4 % (S = 20) or 14.3 % (S = 200).
If lossy surprisal explained locality, the coefficient should go to about 0. Most of the effect remains.

## 4(d) Conditions, relative to Baseline (S = 200, λ = 8)
| | alone | with lossy |
|---|---|---|
| PP | 0.065 | 0.088 |
| SRC | 0.072 | 0.083 |
| ORC | 0.163 | 0.162 |
| PP9 (control items only) | 0.077 | 0.104 |
| 2xSRC | 0.067 | 0.078 |
| 2xORC | 0.136 | 0.123 |

Only 2xORC shrinks (10 %). At the same distance (4), ORC costs more than twice as much as PP or SRC, and
lossy surprisal does not absorb that: structure matters beyond distance.

## 4(e) One λ for both?
λ_nat = 8 (16 is almost tied: 0.203 against 0.202). λ_sc = 8 or 16. The data are compatible with a single
rate of about 8 to 16. Two limits:
- On Natural Stories full surprisal beats every λ (0.357 against 0.203). This is not a clean comparison: full
  surprisal sees 200 words, lossy only 20. Full surprisal limited to 20 words would separate the two.
- A similar best λ does not mean lossy surprisal explains locality; 4(c) and 4(d) show it mostly does not.
