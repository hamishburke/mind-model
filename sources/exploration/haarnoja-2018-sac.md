# Soft Actor-Critic Algorithms and Applications

Tuomas Haarnoja, Aurick Zhou, Kristian Hartikainen et al. (11 authors) (2018). arXiv preprint.
<https://arxiv.org/abs/1812.05905>

| Status | Checked 1 Dec 2026 |
|---|---|
| Adapted | Abstract and equation 18 of the PDF read. Matches: J(α) = E[−α log π(a|s) − α H̄], which is J(alpha) = E[-alpha (log pi + H_target)]. |

## What it says

SAC maximises expected return and entropy together, off-policy. This version adds automatic temperature tuning against a target entropy, which makes training less sensitive to hyperparameters.

## What the project takes

The ancestor of equation 7. Run 7 was a home-made version of this tuning, and its temperature ran away because nothing bounded it.

## Where it shows up

Equation 7 in ARCHITECTURE.md. `sim.py` uses a score-gap cost instead of SAC's entropy target.

## Open questions

Would SAC's exact form and target-entropy convention behave better than the score-gap cost?
