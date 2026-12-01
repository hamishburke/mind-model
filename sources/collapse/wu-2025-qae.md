# Quantile Advantage Estimation: Stabilizing RLVR for LLM Reasoning

Junkang Wu, Kexin Huang, Jiancan Wu, An Zhang, Xiang Wang and Xiangnan He (2025). arXiv preprint.
<https://arxiv.org/abs/2509.22611>

| Status | Checked 1 Dec 2026 |
|---|---|
| Not yet used | Abstract read. The content matches, but earlier docs gave the title as 'Quantile Advantage Estimation for Entropy-Safe Reasoning', which is wrong. |

## What it says

Training swings between entropy collapse and entropy explosion, and the authors blame the mean baseline in GRPO-style methods. A per-group quantile baseline gates hard and easy queries differently, and they prove two-sided bounds on the one-step entropy change.

## What the project takes

Guard against explosion as well as collapse. Run 7's temperature ran away because only one side was guarded.

## Where it shows up

`sim.py` clamps tau to [0.05, 10], a crude two-sided guard. Nothing like the paper's method is implemented.

## Open questions

None yet.
