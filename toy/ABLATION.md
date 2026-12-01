# Ablation

Which of the four mechanisms in `model.py` keeps the values plural? The baseline has all
four on, and each variant switches one off. Every row is 80 ticks on seeds 11 to 15, run
on a CPU with AdamW, weight decay 0. The figures are means across the five seeds, with
the standard deviation in brackets.

H is the value entropy over the six drives. "Plural" is the fraction of ticks with H above
0.5. "Moved" is the L2 distance the weights travelled from the pretrained checkpoint.

| run | H mean | H min | plural | moved |
|---|---|---|---|---|
| full (baseline) | 1.231 (0.109) | 0.916 (0.199) | 1.00 (0.00) | 17.2 (5.8) |
| `--no-ips` | 1.210 (0.077) | 0.883 (0.111) | 1.00 (0.00) | 16.2 (1.6) |
| `--no-modular` | 1.234 (0.075) | 0.916 (0.202) | 1.00 (0.00) | 14.4 (1.6) |
| `--no-norm` | 0.274 (0.193) | 0.000 (0.000) | 0.25 (0.16) | 14.8 (1.4) |
| `--no-outcome` | 1.051 (0.308) | 0.566 (0.280) | 0.86 (0.28) | 37.2 (3.5) |

Per seed, the plural fraction is 0.39, 0.34, 0.09, 0.05 and 0.36 without the norm, and
0.36, 0.96, 1.00, 0.97 and 1.00 without outcome-based training.

## What it says

The norm is what keeps the values plural. Every seed collapses without it: H reaches 0 on
all five, and the being is plural on a quarter of its ticks at best. Nothing else comes
close.

Outcome-based training matters less than the first ablation suggested. Seed 11 collapses
without it, as before, but seeds 12 to 15 stay plural on 96% of ticks or more. The single
seed made it look like the second most important mechanism. Across five seeds it reads
more like protection against a bad draw. Training on the choice instead of the outcome
also moves the weights twice as far.

Switching off IPS or the modular temperatures makes no difference here. For IPS that
isn't the end of it: IPS works by scaling the loss, and AdamW largely cancels a loss scale.
The SGD check below tests it where a loss scale is a step size.

Five seeds still isn't many, and 135M is a small model. The ranking of the norm is clear
at this size. The rest is a small effect, measured on five draws.

## IPS under SGD

IPS scales the loss, which AdamW mostly cancels, so the same comparison was run under
plain SGD, where a loss scale is a step size. Learning rate 4e-5, picked on 12-tick runs
(1e-3 diverged to NaN and 1e-4 moved the weights too far); seeds 11 to 15.

| run | H mean | H min | plural | moved |
|---|---|---|---|---|
| SGD, full | 0.946 (0.059) | 0.641 (0.028) | 1.00 (0.00) | 5.5 (0.2) |
| SGD, `--no-ips` | 1.004 (0.087) | 0.560 (0.036) | 1.00 (0.00) | 5.5 (0.2) |

IPS doesn't decide plurality under SGD either: both stay plural on every tick of every
seed. It raises the lowest entropy a little, from 0.56 to 0.64, about two standard
deviations, while the mean entropy is slightly lower with it than without. That fits IPS
as insurance against the worst ticks, not as the mechanism.

The test is weaker than it looks. Over 80 ticks SGD moved the weights 5.5, a third of
AdamW's 17.2, because the 12-tick calibration didn't carry over. A larger learning rate
might show more.

## The first ablation

The first version of this table was one run on seed 11, on a ROCm GPU, with code that
differed in four ways from today's. `--no-modular` also dropped the pressure term from
arbitration, so it switched off two things at once. AdamW ran with its default weight
decay. Entropy was measured before each tick's update rather than after. And the last
column was a sum of all the weights, which can stay near zero while they change a lot.

| run | H mean | H min | plural | weight checksum delta |
|---|---|---|---|---|
| full (baseline) | 1.236 | 1.048 | 1.00 | -440 |
| `--no-ips` | 1.165 | 0.953 | 1.00 | +630 |
| `--no-modular` | 1.216 | 0.861 | 1.00 | -372 |
| `--no-norm` | 0.060 | 0.000 | 0.06 | -272 |
| `--no-outcome` | 0.564 | 0.305 | 0.38 | +1726 |

It found the norm too. It ranked outcome-based training a clear second, which the
five-seed run doesn't support.

## Reproduce

    python model.py --ticks 80 --seeds 5
    python model.py --ticks 80 --seeds 5 --no-norm

Each run takes about 75 s per seed on a CPU, or longer with several running at once. The
summary block at the end gives the mean and standard deviation of each column.
