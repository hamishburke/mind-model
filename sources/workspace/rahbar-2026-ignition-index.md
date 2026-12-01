# The Ignition Index: Measuring Global Workspace Dynamics in Language Models

Saman Rahbar (2026). arXiv preprint. The page lists v1 as 26 May 2026, early for a 2608 id.
<https://arxiv.org/abs/2608.05160>

| Status | Checked 1 Dec 2026 |
|---|---|
| Not yet used | Abstract read. Partly matches: transformers show 89% more aggregate ignition than state-space models, and Mamba's profiles are near-linear. That is a difference of degree, not 'SSMs don't ignite'. |

## What it says

The Ignition Index fits a four-parameter sigmoid to per-layer probe accuracy against signal strength and takes the steepness as the measure. Across 11 models from five families, transformers ignite more steeply than state-space models. The predicted links to model scale and signal strength were not confirmed.

## What the project takes

A test of equation 4. Our ignition is a threshold rule written into the code. This would measure whether anything like it happens in a trained model.

## Where it shows up

ARCHITECTURE.md sections 2.2 and 8.4.

## Open questions

Could the index be computed on `model.py`'s controller across ticks, rather than across inputs?
