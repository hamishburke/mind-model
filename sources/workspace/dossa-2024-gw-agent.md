# Design and evaluation of a global workspace agent embodied in a realistic multimodal environment

Rousslan Fernand Julien Dossa, Kai Arulkumaran, Arthur Juliani, Shuntaro Sasai and Ryota Kanai (2024). *Frontiers in Computational Neuroscience* 18:1352685. doi:10.3389/fncom.2024.1352685.
<https://pmc.ncbi.nlm.nih.gov/articles/PMC11211627/>

| Status | Checked 1 Dec 2026 |
|---|---|
| Open issue | Abstract and body read. Partly matches: the point about Transformers is a background remark the paper attributes to Butlin et al. (2023), not its own finding. |

## What it says

An embodied agent built to GWT's indicator properties and trained to navigate 3D environments from audiovisual input. At small working-memory sizes it beats a standard recurrent architecture. The body notes that a Transformer's residual stream resembles a limited-capacity workspace but is neither recurrent nor available to downstream modules.

## What the project takes

A warning. A workspace that doesn't broadcast back to the modules is a bottleneck, not a workspace, so our drives should receive the broadcast too.

## Where it shows up

Equation 8 and section 4 of ARCHITECTURE.md describe the broadcast.

## Open questions

In `sim.py` only the self-model reads the broadcast a*. Should the drives' bids depend on it?
