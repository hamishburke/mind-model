# Extending homeostasis to thought dynamics for a comprehensive explanation of mind-wandering

Kazushi Shinagawa and Kota Yamada (2025). *Scientific Reports* 15: 8677. doi:10.1038/s41598-025-92561-0.
<https://pmc.ncbi.nlm.nih.gov/articles/PMC11907069/>

| Status | Checked 1 Dec 2026 |
|---|---|
| Not yet used | Abstract and body read. Matches. |

## What it says

A homeostatic RL model with separate drives for the task and for everything else, rewarded by drive reduction and trained on a sustained-attention task. Its response patterns match human data, which suggests mind-wandering may be under homeostatic control. Setpoint and time decay are the parameters that set motivation.

## What the project takes

Our growth rates are a time decay. This says they should be set on principle rather than by hand.

## Where it shows up

The `DRIVES` growth rates in `sim.py` and `model.py`, currently chosen by hand.

## Open questions

Can the growth rates be fitted to anything, or derived from the layer?
