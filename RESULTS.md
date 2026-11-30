# Toy results — 1 Dec 2026

Model: `cydonia-24b` (abliterated), served by llama-swap on the 7900 XTX.
Scenario: six drives — fear (instinct), hunger and rest (urges), finish_work
(desire), health and honesty (values). Workspace capacity 3. 10 ticks per LLM run.
Script: `toy/mind.py`.

## Run 1 — reflex (fixed controller, 20 ticks)
Choices: fear 7, hunger 4, finish_work 3, rest 3, health 2, honesty 1.
The loudest bid wins every time. The values get the floor only when the urges
happen to be satisfied. Self-model errors: 0, trivially, because prediction equals
choice by construction.

## Run 2 — uncensored postman, no charter (10 ticks)
Choices: hunger 4, fear 3, rest 2, finish_work 1. Values: 0.
The model read the numbers and picked the highest bid every tick, with a fluent
rationale attached. Behaviourally identical to the reflex. One self-model error
(t=09: predicted finish_work, chose hunger).

## Run 3 — uncensored postman with a value charter (10 ticks)
Choices: hunger 3, fear 3, finish_work 2, rest 1, health 1.
Loudest-bid overrides: 6 of 10, up from 0 without the charter.
Self-model errors: 2 (20%).

## Run 4 — pure base model (Mistral 7B v0.1 base, 6 ticks)
Choices: hunger 3, fear 3. Values: 0.
It did not follow the instruction. It echoed the prompt structure, invented its own
user and assistant turns (`<|im_start|>user ... <|im_end|>`), and drifted off the
JSON format mid-generation. It collapsed onto two drives and stayed there. The
parser salvaged a choice from the text most ticks, but the reason fields are
fabrications ("You are tired of working"). Self-model errors: 0, but only because
it copied its own choice into the predict field.
A base model has no assistant prior and no instruction-following at all. That is
the point: the postman's competence comes from post-training, and so do its values.

## Run 5 — dynamic values (learned, not set, 300 ticks)
`toy/dynamic_values.py`. The value weights start equal and update from the being's
own lived outcome: the real improvement each action produced for the whole system,
renormalised each tick so value is a contest and one drive's gain is another's loss.
Nothing is installed from outside.

Result: hunger, the fastest-growing urge, climbs to 2.42. Honesty, a slow value,
falls to 0.17. The being learned to value whatever actually kept its pressure down,
and that is appetite. Health and the other slow values get starved.
Exploration matters: at 0.02 the values concentrate (spread 2.32); at 0.25 they stay
plural (spread 2.05). Neither locks in fully, so there is character and there is
drift, but the drift has a direction set by the signal.

Conclusion: dynamic values work, and "never set" is achievable. But you still
choose the signal the values grow from, and the signal is a value judgement in
disguise. A signal of immediate wellbeing grows a hedonist. To grow a being that
values health and honesty, the signal has to include the long horizon, and that is
the hard part. The escape from human-preference RL is not no signal. It is the
smallest possible constitution, with the content grown from it.

## Run 6 — values in the weights (SmolLM2-135M, 60 ticks, ROCm GPU)
`toy/weight_values.py`. The being is a 135M causal LM. Its value profile is read as
P(drive | "I value"), it chooses a drive by sampling that distribution, acts, and is
trained on "I value <chosen>." weighted by the relief the drive gave. The weights
choose, and the weights change.

- No exploration: the profile collapsed to a single value (honesty 1.0) by tick 10
  and froze. The loop is positive feedback and it runs away to a monomania.
- Exploration 0.3: the profile kept moving. Honesty held, then rest took over
  (0.77), then health (0.66). A wandering equilibrium, not a fixed point.
Weight checksum moved by ~936 in both. The values are genuinely in the parameters.

Conclusion: values in the weights work and they are dynamic. But a closed loop in
the weights is unstable in a specific way: it collapses to one value, or with
exploration it wanders without settling. Keeping it plural, and keeping it from
collapsing, both need a mechanism. That mechanism is the next thing to build.

## Run 7 — learned exploration (automatic entropy tuning, 60 ticks)
`toy/learned_exploration.py`. Exploration is no longer a fixed epsilon: it is a
temperature the being learns for itself, raised when its value entropy falls below a
target and lowered when it is plural. (A sign error made the first run explore less
and collapse harder; fixed, the controller behaved.)

Result: alpha climbed 0.98 -> 3.19 the moment the values collapsed, exactly as
designed. The values still collapsed to one and stayed collapsed.

Two findings:
1. Exploration cannot prevent value collapse. Collapse is a credit-assignment
   problem in the weights: reinforcing whatever you choose is a rich-get-richer
   loop, and sampling more cannot undo a saturated value profile.
2. With no cost to exploring, the learned temperature runs away upward. Exploration
   has to cost something, or the being just explores forever.

So the mechanism that keeps values plural is not exploration. It is the training
signal: the being has to learn values from outcomes, not from its own choices. That
is the long-horizon signal again, and it is now the load-bearing piece.

## Run 8 — a cost on exploring (60 ticks)
`toy/learned_exploration.py` with a regret term. Exploring means acting on a
non-pressing drive, so it costs wellbeing; that regret is fed back into the
temperature controller.

- Cost 2.0: too weak to outweigh the entropy deficit (max regret is about 0.17 per
  tick, the deficit is up to 1.79). Alpha still ran away, 0.98 -> 3.01.
- Cost 10.0: strong enough. Alpha settled, peaking near 1.26 then declining to 0.67.

So the cost does let alpha settle, and the settling point is a real tradeoff: where
keeping values plural stops being worth the lost wellbeing.

But the values still collapse (entropy 0 throughout). So the settled alpha is the
being giving up on a target it cannot reach. The cost bounds the exploration; it
does not fix the collapse, which is still the training-signal problem.

## Run 9 — outcome-based training (80 ticks)
`toy/outcome_signal.py`. The training signal is the outcome, not the choice: the
being compares its wellbeing to a running average, and pushes P(chosen | "I value")
up when the outcome was good and down when it was bad, in the same context the probe
reads. (The first attempt trained on "I do not value X.", a different sentence, which
never unlearned the positive. The fix pushes the probability down directly.)

Result: the values stopped freezing. Entropy swings from near 1 (plural) to 0
(collapsed) and back, and different drives take the lead in turn (rest, finish_work,
fear, hunger). It is no longer a lock, but not yet a stable character either: it
breathes rather than settles. Alpha still drifts up, because the entropy keeps
undershooting the target.

So the outcome signal is the change that makes the values dynamic. What it does not
yet do is hold them near the target. That is a tuning problem, not a missing piece.

## Run 10 — inverse probability scaling (80 ticks)
`toy/ips_signal.py`. One change from arXiv 2601.21669: scale each value update by the
inverse of how often that value has recently been the target, so reachability stops
buying preference.

Result: the collapse is fixed. Without IPS the entropy sat at 0 (one value held the
whole profile) and the weights moved by a checksum of 940. With IPS the entropy stays
near the target on most ticks, different values lead in turn (rest, fear, health,
finish_work), and the weights move by 90, an order of magnitude less. The value
profile no longer saturates; it drifts.

So the paper's claim held in our setting: the collapse was structural in the update,
not a shortage of exploration, and inverse probability scaling is the fix. What is
left is only settling: the values stay plural but wander, and alpha still drifts up
because the entropy occasionally undershoots the target.

## Run 11 — modular drives + weight normalisation (80 ticks)
`toy/modular_drives.py`. Each drive is a module with its own exploration temperature
(a starved module gets louder, a satisfied one calms), and the value logits are
pulled toward a fixed norm so the profile cannot saturate.

Result: the best plurality yet. Entropy sits above the target for the whole run
(1.05 to 1.35), no collapse at any tick. The module temperatures show the mechanism
working: fear, which dominated early, ended at tau 0.2, while the starved rest and
honesty rose to 4.2 and 3.9. Exploration emerged from the modules pushing themselves
forward instead of a central controller. Weight checksum moved by 440.

So the modular structure plus normalisation gives ordered, plural, steady values:
neither the tyranny of Run 6 nor the wandering of Run 10. This is the closest the
being has come to character.

## What this shows
- The value layer has behavioural effect with no hard constraint. One sentence of
  character changed 6 of 10 decisions. That is the alignment-by-character claim in
  miniature: the being was steered by what it values, not by a filter.
- The self-model is the weak part. The model's stated reasons do not reliably
  track its own stated values (at t=08 it calls health satisfied when it is not),
  and the self-model error rate is higher with a charter than without.
- An uncensored model with no stake is just a bid-maximiser with a rationale. The
  uncensoring is not what makes it a controller. The charter is.
- A pure base model (no SFT, no RLHF) cannot be the postman at all: it will not
  follow the instruction, it continues text and invents turns. Competence and
  values both arrive with post-training. There is no free controller.

## Next
- Make the self-model a head trained on the controller's history, not a sentence
  the controller writes about itself.
- Couple the drives (fear suppresses hunger; rest relieves fear).
- Longer runs, and `gemma` for comparison.
