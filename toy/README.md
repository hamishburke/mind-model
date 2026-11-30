# toy

One model, one command, one place to change the hypothesis.

There are two implementations. `sim.py` is the equations of ARCHITECTURE.md section 6 with
numbers in them, no language model, standard library only, and it answers the predictions
in section 7. `model.py` is the same architecture with a language model as the controller.
Start with `sim.py`: it is a second to run and the result is a fact about the equations
rather than about a checkpoint.

## Run the simulation

    /usr/bin/python3 sim.py            # all seven experiments, about 0.7 s
    /usr/bin/python3 sim.py --exp 4    # one of 1..7
    /usr/bin/python3 sim.py --ticks 2000 --seed 7

Experiment 1 is rebound, 2 is self-model error under load, 3 is arbitration latency
against the top-two margin, 4 is ignition against reportability, 5 is the entropy floor
from the norm projection, 6 is the settled temperature against the cost of exploring, and
7 is the postman against a fixed priority rule. The measured results are written into
ARCHITECTURE.md section 7.

## Run the model

ROCm torch lives in the ComfyUI venv, so call that python:

    /home/hamishburke/comfy/venv/bin/python model.py --ticks 80

That is the baseline: all four mechanisms on. It prints the value entropy H per tick
and a summary line. H near 1.10 (log 3) means about three values are alive; H = 0
means one value has taken everything.

## Compare baseline vs variant

Same seed, one switch flipped:

    /home/hamishburke/comfy/venv/bin/python model.py --ticks 80 --no-ips
    /home/hamishburke/comfy/venv/bin/python model.py --ticks 80 --no-modular
    /home/hamishburke/comfy/venv/bin/python model.py --ticks 80 --no-norm
    /home/hamishburke/comfy/venv/bin/python model.py --ticks 80 --no-outcome

Read the answer off the summary line: `H mean`, `H min`, and the fraction of ticks
with more than one value alive. The mechanism that matters most for keeping the values
plural is the one whose removal drops that fraction.

## Change the hypothesis

Everything is in `model.py`. The drives and their growth rates are the `DRIVES` list
at the top. The plurality target is `--target-values`. The four mechanisms are the
`--no-*` flags wired in `main()`. The value readout is `PROBE`.

## Files

- `model.py` - the being, with a language model as the controller.
- `sim.py` - the equations alone, standard library, seven experiments.
- `EXPERIMENTS.md` - what the eight deleted scripts taught, kept as notes.
- `ABLATION.md` - which of the four mechanisms in `model.py` is load-bearing.
- `../RESULTS.md` - the run-by-run record of `model.py`.
