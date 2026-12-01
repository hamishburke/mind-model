# A Reinforcement Learning Theory for Homeostatic Regulation; Homeostatic reinforcement learning for integrating reward collection and physiological stability

Mehdi Keramati and Boris S. Gutkin (2011). *Advances in Neural Information Processing Systems* 24. And Mehdi Keramati and Boris Gutkin (2014). *eLife* 3: e04811. doi:10.7554/eLife.04811.
<https://elifesciences.org/articles/04811>

| Status | Checked 1 Dec 2026 |
|---|---|
| Implemented | Both abstracts read. The docs used to cite Keramati, Dezfouli and Piray (2011), which is a different paper on habitual and goal-directed control; the citation has been corrected. |

## What it says

Primary rewards are outcomes that meet physiological needs, and seeking reward turns out to be the same as staying physiologically stable. Animals act to reduce how far internal variables sit from their setpoints. The framework accounts for motivational effects on learning, anticipatory responses and competing motivations.

## What the project takes

The pressure dynamics and the relief term.

## Where it shows up

Equation 1 in ARCHITECTURE.md, and the pressure update in both `sim.py` and `model.py`. Our version accumulates demand rather than measuring error against a setpoint.

## Open questions

Would an explicit setpoint per drive, instead of a ceiling of 1, change the collapse?
