# Reward Budgeting Reduces Premature Convergence in Reinforcement Learning for LLM Reasoning

Mengni Jia, Mengyu Zhou, Xiaoxi Jiang and Guanjun Jiang (2026). NeurIPS 2026 (accepted).
<https://arxiv.org/abs/2611.05942>

| Status | Checked 1 Dec 2026 |
|---|---|
| Not yet used | Abstract read. Partly matches: the paper doesn't call entropy 'a symptom'. It says raising entropy alone didn't reliably move the plateau. |

## What it says

RL for reasoning plateaus early as the policy sharpens, and raising entropy alone didn't change that in the authors' experiments. A sharpness factor describes how reward gaps become probability-ratio gaps. Reward budgeting gives each prompt a fixed total reward, which for binary rewards is the exact gradient of a concave objective with diminishing returns.

## What the project takes

Watch sharpness, not only entropy, when the values start to narrow.

## Where it shows up

Not used in the code.

## Open questions

Is there a sharpness factor for the value update in equation 6?
