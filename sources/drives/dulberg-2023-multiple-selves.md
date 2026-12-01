# Having multiple selves helps learning agents explore and adapt in complex changing worlds

Zack Dulberg, Rachit Dubey, Isabel M. Berwian and Jonathan D. Cohen (2023). *PNAS* 120(28): e2221180120. doi:10.1073/pnas.2221180120.
<https://pmc.ncbi.nlm.nih.gov/articles/PMC10334746/>

| Status | Checked 1 Dec 2026 |
|---|---|
| Implemented in part | Abstract read. Matches. |

## What it says

An agent built as several subagents, one per physiological need, against a monolithic agent with one aggregate reward, on a task of keeping several variables in homeostasis. The modular agents explore without being told to, cope better when the environment shifts, and scale better as conflicting needs are added.

## What the project takes

The case for separate drive modules over one bid in one softmax, and a route to plural values that doesn't force them.

## Where it shows up

`model.py`: per-drive temperatures, switched off by `--no-modular`. `sim.py` has no modules: every drive bids into one softmax.

## Open questions

The per-drive temperatures in `model.py` are a thin version of a module. What does `toy/ABLATION.md` say about whether they matter, and would full subagents behave differently?
