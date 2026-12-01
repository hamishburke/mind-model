# Deleted experiments

The refactor of 1 Dec 2026 folded eight scripts into `model.py`. Each was a step in one
line of work. The code is gone; the lessons are here and in `../RESULTS.md`.

- `mind.py` (rule-based). The first toy: drives, a workspace and three controllers (a
  fixed reflex, an uncensored chat model, a pure base model). A base model can't be
  the controller at all; it invents its own turns. An uncensored chat
  model with no values picks the loudest bid and explains it after. The charter
  changed its behaviour.
- `model_controller.py`. The chat model as the postman, choosing by conversation.
  Dropped once the values moved into the model's own logits.
- `dynamic_values.py`. Values in a Python dict, learned from outcomes. Dynamic
  values work, but the signal decides what you get, and a signal of immediate wellbeing
  grows a hedonist.
- `weight_values.py`. Values moved into the model's weights and trained on the choice.
  Training on the choice collapses to one value.
- `learned_exploration.py`. A learned temperature against an entropy target, then
  with a cost on exploring. Exploration can't prevent collapse; it's a
  credit-assignment problem. Without a cost, the temperature runs away.
- `outcome_signal.py`. Outcome-gated training. It stops the freeze, but the
  values still breathe instead of settling.
- `ips_signal.py`. Added inverse probability scaling (arXiv 2601.21669). This was the
  fix: the collapse was built into the update, and more exploration would not help.
- `modular_drives.py`. Modular drives plus weight normalisation. The best so far; its
  content is now `model.py`.

None needs to stay runnable. The one command that matters is in `README.md`.
