# Self-Upgrading Embodied Agents

Jiajun Fan, Neil He, Qinglong Zheng et al. (21 authors) (2026). arXiv preprint.
<https://arxiv.org/abs/2611.31117>

| Status | Checked 1 Dec 2026 |
|---|---|
| Not yet used | Abstract read. Matches. |

## What it says

A 27B language-model agent works in a household environment by day. At night it reads its own record, finds wasted steps, traces the habit to one direction in its hidden states, and rewrites one weight tensor by reasoning, with no gradient. Acting as its own examiner, it tests each edit against its unchanged self and keeps only what holds. Only the 27B model of four sizes manages it.

## What the project takes

A protocol for letting the being rewrite itself safely: test each edit against the unchanged self and keep only what holds.

## Where it shows up

Not used in the code.

## Open questions

At 135M, would anything like this work at all, given that only the 27B model managed it?
