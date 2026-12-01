# Unexpected Benefits of Self-Modeling in Neural Systems

Vickram N. Premakumar, Michael Vaiana, Florin Pop, Judd Rosenblatt, Diogo Schwerz de Lucena, Kirsten Ziman and Michael S. A. Graziano (2024). arXiv preprint.
<https://arxiv.org/abs/2407.10188>

| Status | Checked 1 Dec 2026 |
|---|---|
| Not yet tested | Abstract read. Matches. Earlier docs quoted 'Self-models induce self-regularization' as if it were the title; the real title is above. |

## What it says

Networks trained to predict their own internal states as an auxiliary task become simpler and more parameter-efficient, across architectures, tasks and modalities. The weight distribution narrows and the real log canonical threshold falls, more so as the self-modelling task gets more weight.

## What the project takes

Prediction P7: a self-model head should reduce the being's complexity.

## Where it shows up

ARCHITECTURE.md section 2.2 and prediction P7.

## Open questions

P7 needs a trained self-model head on `model.py`; the linear map in `sim.py` is too small to test it.
