# Hebbian Attractor Networks for Robot Locomotion

Alexander Dittrich, Fuda van Diggelen and Dario Floreano (2026). arXiv preprint.
<https://arxiv.org/abs/2603.22512>

| Status | Checked 1 Dec 2026 |
|---|---|
| Adapted | Abstract read. Partly matches: the abstract says 'local weight update normalization'. Earlier docs said 'max-normalised', which the abstract doesn't confirm. |

## What it says

Normalising local weight updates turns plastic networks into attractor systems. With slow updates and averaged activations the weights settle to fixed points; with fast updates they oscillate in limit cycles. The result carries over to a simulated quadruped.

## What the project takes

The idea that normalising the value update lets the values settle instead of collapsing or running away.

## Where it shows up

The norm projection in equation 6b and `sim.py`, and the norm pull in `model.py` (`--no-norm`). Ours is an L2 norm on the value vector or the drive logits, not a local Hebbian normalisation.

## Open questions

The norm is the mechanism the ablation finds load-bearing. Is it doing what the paper describes (attractors), or only putting a floor under entropy, as section 6b proves?
