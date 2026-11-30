# mind-model

A working model of one idea: that a mind is a set of **drives** competing for a single
workspace, arbitrated by a **learned controller** whose own weights hold its **values**,
and that those values grow from lived outcomes rather than being set.

The question it exists to ask is whether the values stay plural, which is what we mean
by character, or whether one drive captures them, which is what we mean by tyranny. The
metric is the value entropy over the drives: near log(3) means about three are alive,
zero means one has taken everything.

Two entry points:

- **`toy/sim.py`** - the architecture as equations with numbers in them. Standard
  library only, seven experiments, under a second to run. Start here.
- **`toy/model.py`** - the being itself: a 135M language model whose weights hold the
  values, trained on its own lived outcomes. Needs torch and, comfortably, a GPU.

## What it has found so far

**Weight normalisation is the load-bearing mechanism.** Remove it and the values
collapse to one drive; nothing else is close. Outcome-based training is second.
Inverse probability scaling and modular drives, which the project's own history treated
as the breakthroughs, turn out to be insurance once the norm is present.

The formal simulation adds a negative result worth more than the positives: the postman
(learned values, learned temperature) **does not** beat a fixed priority rule on
wellbeing. The plurality comes from the norm, not from the controller.

Both of those are small-scale findings, on a 135M model and a simulation, and they are
stated as such. The working record is kept honest about what is measured and what is
asserted.

## Run it

    /usr/bin/python3 toy/sim.py                 # all seven experiments, stdlib
    python toy/model.py --ticks 80              # the being; needs torch

Compare the baseline against a variant on the same seed by switching one mechanism off:

    python toy/model.py --ticks 80 --no-norm
    python toy/model.py --ticks 80 --no-ips

## Layout

- `toy/sim.py` - the formal architecture as a simulation.
- `toy/model.py` - the language-model being, with four `--no-*` switches.
- `toy/ABLATION.md` - the mechanism ablation.
- `toy/EXPERIMENTS.md` - the deleted experiments and what they taught.
- `ARCHITECTURE.md` - the design, its equations, and eight measured predictions.
- `RESULTS.md`, `PROGRESS.md`, `SOURCES.md`, `PHILOSOPHY.md`, `BRIEF.md` - the working
  record, in the order it happened.

## Licence

MIT. See `LICENSE`.
