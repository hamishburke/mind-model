# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A research toy, not an application. It models a mind as drives competing for a limited workspace, with a learned controller (the "postman") whose weights hold the values. The question is whether the values stay plural or one drive captures them. The metric throughout is the value entropy H over the drives: near log 3 ≈ 1.10 means about three are alive, 0 means collapse. `ARCHITECTURE.md` is the paper, and the two scripts in `toy/` implement it.

## Commands

There's no build or lint config. `sim.py --check` is the test: it exits 1 if any experiment's verdict differs from `EXPECTED` at the top of `sim.py`.

    /usr/bin/python3 toy/sim.py              # all seven experiments, stdlib only, about 2 s
    /usr/bin/python3 toy/sim.py --exp 4      # one experiment, 1..7
    /usr/bin/python3 toy/sim.py --check      # the regression gate

    pip install -r toy/requirements.txt      # pinned torch and transformers
    python toy/model.py --ticks 80                        # baseline, about 75 s on CPU
    python toy/model.py --ticks 80 --seeds 5 --no-norm    # ablation; also --no-ips --no-modular --no-outcome
    python toy/model.py --ticks 80 --seeds 5 --optim sgd  # IPS only acts cleanly under SGD

On this machine `/usr/bin/python3` has torch and transformers installed, so it runs both scripts. Keep `sim.py` standard library only. In `sim.py`, `--ticks` only lengthens experiments 2 and 5. In `model.py`, `--target-values` is printed but not used.

## Architecture

Both scripts use the same six drives (fear, hunger, rest, finish_work, health, honesty), but each has its own `DRIVES` list with a different shape. Changing one doesn't change the other.

- **`toy/sim.py` runs the equations.** It transcribes equations 1 to 9 of `ARCHITECTURE.md` section 6. `Being.tick()` is the per-tick loop: pressure, bids, scores, softmax at temperature tau, capacity cut to k, ignition test, self-model report, a choice *sampled* from the cut attention a*, relief, outcome, value update with IPS, norm projection, temperature step, self-model update. The sampling is what makes tau matter. An earlier version took the argmax, and tau did nothing. `DEFAULTS` holds every parameter, each tagged with its equation. Each `exp_*` returns a dict of named boolean checks that `main()` compares against `EXPECTED`. Experiment 3 is a standalone accumulator and doesn't run a `Being`.
- **`toy/model.py` is the being.** It's the same architecture with SmolLM2-135M, pinned by `REVISION`, as the controller. The value profile is the model's next-token logits over each drive name's first token after the prompt `PROBE = "I value"`. Training on outcomes moves those weights. The four mechanisms (IPS, modular per-drive temperatures, norm pull, outcome-based training) switch off with the `--no-*` flags. The optimiser is AdamW with `weight_decay=0`. Because IPS scales the loss and Adam mostly cancels a loss scale, an IPS result under AdamW needs an `--optim sgd` check beside it.

Results go back into the docs. `sim.py` numbers live in `ARCHITECTURE.md` sections 7 and 8, with their verdicts mirrored in `EXPECTED`. `model.py` runs go into `RESULTS.md` and `toy/ABLATION.md`. If you change an equation or a default, rerun, then update the docs and `EXPECTED` together.

## Working record

- `PROGRESS.md` is a timestamped log. Add new entries at the end.
- When a result changes, `ARCHITECTURE.md` records the old number beside the new one and says why it changed.
- The docs keep measured results apart from asserted ones, and they record negative results (for example P8: the postman doesn't beat a fixed priority rule). Claim only what a run showed, and give its scale: 135M model, number of seeds, simulation.
- Rank mechanisms on several seeds, never one.
- Prose follows the user's writing rules: UK spelling, no em dashes, no AI-slop flourishes.
- `sources/` has one note per paper, indexed in `sources/README.md`, with a status (Implemented, Adapted, Not yet used, Background, Unverified). Read a paper's own page before citing or summarising it; the first reading pass got a citation, three titles and a Nietzsche quote wrong.
- `toy/EXPERIMENTS.md` holds what the deleted scripts taught. The project prefers one script with switches over many variant scripts.
