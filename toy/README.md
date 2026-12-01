# toy

Two implementations of the same being. `sim.py` is the equations in section 6 of
ARCHITECTURE.md, run with numbers: no language model, standard library only. Its eight
experiments test the predictions in section 7. `model.py` puts a 135M language model in
the controller's place.

Start with `sim.py`. It runs in about two seconds, and what it shows is a fact about the
equations rather than about one checkpoint.

## Run the simulation

    /usr/bin/python3 sim.py            # all eight experiments
    /usr/bin/python3 sim.py --exp 4    # one of 1..8
    /usr/bin/python3 sim.py --seed 7
    /usr/bin/python3 sim.py --check    # exit 1 if a verdict no longer matches EXPECTED

The experiments, in order: rebound after suppression, self-model error under load,
arbitration latency against the top-two margin, ignition against reportability, the
entropy floor set by the norm, the settled temperature against the cost of exploring, and
the postman against a fixed priority rule over ten seeds, and the same
controllers scored on how well they look after the slow drives.

Experiment 3 is a standalone accumulator. It never runs the being. `--ticks` only
lengthens experiments 2 and 5.

Each run ends with a verdict for every check. `EXPECTED` at the top of `sim.py` holds the
verdicts ARCHITECTURE.md records, so change the two together.

## Run the model

    pip install -r requirements.txt
    python model.py --ticks 80

That is the baseline, with all four mechanisms on. It prints the value entropy H every ten
ticks and a summary line at the end. H near 1.10 (log 3) means about three values are
alive. H = 0 means one value has taken everything.

The model is pinned to a Hugging Face revision in `REVISION`. A GPU helps, but the CPU is
fine: an 80-tick run takes about 75 s.

## Compare a variant with the baseline

Switch off one mechanism and run the same seeds. A single seed can't rank mechanisms, so
use `--seeds` and compare means:

    python model.py --ticks 80 --seeds 5 --no-ips
    python model.py --ticks 80 --seeds 5 --no-modular
    python model.py --ticks 80 --seeds 5 --no-norm
    python model.py --ticks 80 --seeds 5 --no-outcome

`--no-modular` swaps the learned per-drive temperatures for one fixed temperature of 1.
Arbitration still sees pressure.

IPS works by scaling the loss, and AdamW mostly cancels a loss scale. Run it with
`--optim sgd` as well (see ABLATION.md).

Read `H mean`, `H min` and the fraction of ticks with H above `ALIVE_H` (0.5) off the
summary. The mechanism whose removal drops that fraction most is the one keeping the
values plural.

## Change the hypothesis

The drives and their growth rates are the `DRIVES` list at the top of `model.py`. The
four mechanisms are the `--no-*` flags in `main()`. The value readout is the prompt in
`PROBE`.

## Files

- `model.py`: the being, with a language model as the controller.
- `sim.py`: the equations alone, eight experiments.
- `ABLATION.md`: which of the four mechanisms in `model.py` matters.
- `EXPERIMENTS.md`: notes from the eight scripts that were deleted.
- `requirements.txt`: pinned torch and transformers for `model.py`.
- `../RESULTS.md`: the run-by-run record of `model.py`.
