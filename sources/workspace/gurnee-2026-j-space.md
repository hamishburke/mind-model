# Verbalizable Representations Form a Global Workspace in Language Models

Wes Gurnee, Nicholas Sofroniew, Adam Pearce et al. (16 authors; last author Jack Lindsey) (2026). arXiv preprint.
<https://arxiv.org/abs/2607.15495>

| Status | Checked 1 Dec 2026 |
|---|---|
| Not yet used | Abstract read. Matches. |

## What it says

The Jacobian lens finds the representations a model is poised to verbalise, called the J-space. The J-space behaves like a global workspace: its contents can be reported, summoned and held, used for silent reasoning, and passed to downstream computation. It carries coherent content only in a middle band of layers, holds tens of concepts at once, and is broadcast more widely than other representations. Post-training installs the Assistant's point of view there.

## What the project takes

A way to measure a workspace in a real language model, which is what `model.py` would need before claiming its controller has one.

## Where it shows up

Cited in ARCHITECTURE.md section 2.2.

## Open questions

Does SmolLM2-135M have a J-space at all, and does training on outcomes move what sits in it?
