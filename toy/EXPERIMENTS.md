# Deleted experiments

The refactor of 1 Dec 2026 collapsed nine scripts into `model.py`. Each was a step in
one line of work. The code is gone; the lessons are here and in `../RESULTS.md`.

- **mind.py** (rule-based). The first toy: drives, a workspace, three controllers (a
  fixed reflex, an uncensored chat model, a pure base model). Learned: a pure base
  model cannot be the controller at all (it invents its own turns); an uncensored chat
  model with no values is a bid-maximiser with a rationale. The charter was what
  changed behaviour.
- **model_controller.py**. The chat model as the postman, choosing by conversation.
  Superseded when the values moved into the model's own logits.
- **dynamic_values.py**. Values as a Python dict, learned from outcomes. Learned:
  dynamic values work, but the signal is what you choose, and an immediate-wellbeing
  signal grows a hedonist.
- **weight_values.py**. Values moved into the model's weights, trained on the choice.
  Learned: choice-based training collapses to one value.
- **learned_exploration.py**. A learned temperature against an entropy target, then
  with a cost on exploring. Learned: exploration cannot prevent collapse (it is a
  credit-assignment problem), and without a cost the temperature runs away.
- **outcome_signal.py**. Outcome-gated training. Learned: it stops the freeze, but the
  values still breathe rather than settle.
- **ips_signal.py**. Added inverse probability scaling (arXiv 2601.21669). Learned:
  this is the fix; the collapse was structural in the update, not a shortage of
  exploration.
- **modular_drives.py**. Modular drives plus weight normalisation. The current best;
  its content is now `model.py`.

Nothing here needs to stay runnable. The one command that matters is in `README.md`.
