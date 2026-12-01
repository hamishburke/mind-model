# Does the Workspace Do the Work? A Causal Protocol for Verifying Global-Workspace Computation in a Language Model

Diaoxuan He and Linqian Wu (2026). arXiv preprint. Earlier docs cited this as 'Wu (2026)'.
<https://arxiv.org/abs/2611.26018>

| Status | Checked 1 Dec 2026 |
|---|---|
| Not yet used | Abstract read. Content matches; the attribution was incomplete and has been corrected. |

## What it says

Accuracy and ablation can't tell whether a module combined a broadcast message with its own knowledge or just passed on an answer computed elsewhere. The protocol transplants a message from another input, chosen so that ignoring, relaying and recombining predict different answers. It classifies built networks correctly, finds all three behaviours among trained ones, and finds recombination in 97% of cases in a language model whose modules talk only through a workspace.

## What the project takes

The test for whether the postman uses the workspace or only forwards it.

## Where it shows up

ARCHITECTURE.md sections 2.2 and 8.4.

## Open questions

`sim.py` has no modules that consume the broadcast, so there is nothing yet to test. See dossa-2024-gw-agent.
