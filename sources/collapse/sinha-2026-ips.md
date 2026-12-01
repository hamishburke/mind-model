# Expected Return Causes Outcome-Level Mode Collapse in Reinforcement Learning and How to Fix It with Inverse Probability Scaling

Abhijeet Sinha, Sundari Elango and Dianbo Liu (2026). ICML 2026, PMLR 306: 113750–113765.
<https://arxiv.org/abs/2601.21669>

| Status | Checked 1 Dec 2026 |
|---|---|
| Implemented | Abstract read. Matches. |

## What it says

Policies trained on expected return collapse onto a few outcomes even when many are equally good. Under idealised dynamics the log-probability ratio between two outcomes grows linearly with their reward gap, so collapse follows from the objective whatever the exploration, entropy regularisation or optimiser. Inverse probability scaling provably fixes it; IPS-GRPO applies it to reasoning and molecule generation.

## What the project takes

The explanation for the collapse in Runs 6 to 8, and the fix: scale each value update by the inverse of how often that value was chosen recently.

## Where it shows up

Equation 6 in ARCHITECTURE.md and `sim.py`; the `--no-ips` switch in `model.py`.

## Open questions

In `model.py` IPS scales the loss, and AdamW mostly cancels a loss scale, so its ablation needs an `--optim sgd` run beside it. See `toy/ABLATION.md`.
