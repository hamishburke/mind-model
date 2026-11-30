# toy

One model, one command, one place to change the hypothesis.

## Run it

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

- `model.py` - the being.
- `EXPERIMENTS.md` - what the eight deleted scripts taught, kept as notes.
- `../RESULTS.md` - the run-by-run record.
