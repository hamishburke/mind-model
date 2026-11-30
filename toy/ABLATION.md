# Ablation

80 ticks, seed 11. Baseline is all four mechanisms on; each row turns one off. The
metric is the value entropy H over the six drives. "frac >1 alive" is the fraction of
ticks where more than one value holds any real share, which is the readout for whether
the being has plurality at all.

| run | H mean | H min | frac >1 alive | weight checksum delta |
|---|---|---|---|---|
| full (baseline) | 1.236 | 1.048 | 1.00 | -440 |
| `--no-ips` | 1.165 | 0.953 | 1.00 | +630 |
| `--no-modular` | 1.216 | 0.861 | 1.00 | -372 |
| `--no-norm` | 0.060 | 0.000 | 0.06 | -272 |
| `--no-outcome` | 0.564 | 0.305 | 0.38 | +1726 |

## What it says

- **Weight normalisation is the load-bearing mechanism.** Remove it and the values
  collapse to one, 0.06 of ticks alive. Nothing else is close to that.
- **Outcome-based training is second.** Without it, 0.38 alive; the values still
  mostly collapse.
- **IPS and modular drives are not individually critical** once the norm is present.
  Each on its own still holds 1.00 alive. Their value is as insurance and structure,
  not as the thing that keeps the being plural.

## Reproduce

    /home/hamishburke/comfy/venv/bin/python model.py --ticks 80 --seed 11
    /home/hamishburke/comfy/venv/bin/python model.py --ticks 80 --seed 11 --no-norm

Read `H mean` and `frac >1 alive` off the summary line.
