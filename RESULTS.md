# Toy results, 1 Dec 2026

Model: `cydonia-24b` (abliterated), served by llama-swap on the 7900 XTX.
Scenario: six drives. Fear is an instinct, hunger and rest are urges, finish_work is a
desire, and health and honesty are values. Workspace capacity 3. 10 ticks per LLM run.
Script: `toy/mind.py`.

## Run 1: reflex (fixed controller, 20 ticks)
Choices: fear 7, hunger 4, finish_work 3, rest 3, health 2, honesty 1.
The loudest bid wins every time. The values get the floor only when the urges
happen to be satisfied. Self-model errors: 0, trivially, because the prediction is
the choice by construction.

## Run 2: uncensored postman, no charter (10 ticks)
Choices: hunger 4, fear 3, rest 2, finish_work 1. Values: 0.
The model read the numbers and picked the highest bid every tick, then wrote a fluent
reason for it. It behaved exactly like the reflex. One self-model error (t=09:
predicted finish_work, chose hunger).

## Run 3: uncensored postman with a value charter (10 ticks)
Choices: hunger 3, fear 3, finish_work 2, rest 1, health 1.
Loudest-bid overrides: 6 of 10, up from 0 without the charter.
Self-model errors: 2 (20%).

## Run 4: pure base model (Mistral 7B v0.1 base, 6 ticks)
Choices: hunger 3, fear 3. Values: 0.
It didn't follow the instruction. It echoed the prompt structure, invented its own
user and assistant turns (`<|im_start|>user ... <|im_end|>`) and drifted off the JSON
format mid-generation. It collapsed onto two drives and stayed there. The parser
salvaged a choice from the text on most ticks, but the reason fields are made up
("You are tired of working"). Self-model errors: 0, only because it copied its own
choice into the predict field.
A base model has no assistant prior and follows no instructions. So the postman's
competence comes from post-training, and so do its values.

## Run 5: dynamic values (learned, not set, 300 ticks)
`toy/dynamic_values.py`. The value weights start equal and update from the being's
own outcome: how much each action actually improved the whole system. They are
renormalised each tick, so value is a contest and one drive's gain is another's loss.
Nothing is installed from outside.

Result: hunger, the fastest-growing urge, climbs to 2.42. Honesty, a slow value,
falls to 0.17. The being learned to value whatever kept its pressure down, which is
appetite, and health and the other slow values starve.
Exploration matters. At 0.02 the values concentrate (spread 2.32); at 0.25 they stay
plural (spread 2.05). Neither setting locks in fully, so there is character and there
is drift, and the signal sets the drift's direction.

Conclusion: dynamic values work, and "never set" is achievable. But you still choose
the signal the values grow from, and that choice is a value judgement. A signal of
immediate wellbeing grows a hedonist. To grow a being that values health and honesty,
the signal has to cover the long horizon, which is the hard part. Getting away from
human-preference RL still needs a signal: the smallest constitution that works, with
the content grown from it.

## Run 6: values in the weights (SmolLM2-135M, 60 ticks, ROCm GPU)
`toy/weight_values.py`. The being is a 135M causal LM. Its value profile is read as
P(drive | "I value"). It chooses a drive by sampling that distribution, acts, and is
trained on "I value <chosen>." weighted by the relief the drive gave. The weights
choose, and the weights change.

- No exploration: the profile collapsed to a single value (honesty 1.0) by tick 10
  and froze. The loop feeds back on itself and runs away to one value.
- Exploration 0.3: the profile kept moving. Honesty held, then rest took over
  (0.77), then health (0.66). It wandered and never reached a fixed point.

The weight checksum moved by ~936 in both, so the values really are in the parameters.

Conclusion: values in the weights work and change over time. A closed loop in the
weights is unstable, though: it collapses to one value, or with exploration it wanders
without settling. Keeping it plural and stopping the collapse both need a mechanism,
which is the next thing to build.

## Run 7: learned exploration (automatic entropy tuning, 60 ticks)
`toy/learned_exploration.py`. Exploration is now a temperature the being learns for
itself instead of a fixed epsilon. It goes up when value entropy falls below a target
and down when the values are plural. (A sign error made the first run explore less and
collapse harder. Once fixed, the controller behaved.)

Result: alpha climbed 0.98 -> 3.19 the moment the values collapsed, as designed. The
values still collapsed to one and stayed there.

Two findings:
1. Exploration can't prevent value collapse. Collapse is a credit-assignment problem
   in the weights: reinforcing whatever you choose makes the rich get richer, and
   sampling more can't undo a saturated value profile.
2. With no cost to exploring, the learned temperature runs away upward. Exploring has
   to cost something, or the being explores forever.

So exploration won't keep the values plural. The training signal has to: the being
must learn values from outcomes instead of from its own choices. That is the
long-horizon signal again, and everything now rests on it.

## Run 8: a cost on exploring (60 ticks)
`toy/learned_exploration.py` with a regret term. Exploring means acting on a drive that
isn't pressing, so it costs wellbeing, and that regret feeds back into the temperature
controller.

- Cost 2.0: too weak to outweigh the entropy deficit (max regret is about 0.17 per
  tick, and the deficit reaches 1.79). Alpha still ran away, 0.98 -> 3.01.
- Cost 10.0: strong enough. Alpha settled, peaking near 1.26 and then falling to 0.67.

So the cost lets alpha settle, and where it settles is a real trade-off: the point
where keeping values plural stops being worth the lost wellbeing.

The values still collapse, though (entropy 0 throughout). The settled alpha is the being
giving up on a target it can't reach. The cost bounds the exploration and leaves the
collapse alone, which is still the training-signal problem.

## Run 9: outcome-based training (80 ticks)
`toy/outcome_signal.py`. The being trains on the outcome instead of the choice. It
compares its wellbeing to a running average and pushes P(chosen | "I value") up after a
good outcome and down after a bad one, in the same context the probe reads. (The first
attempt trained on "I do not value X.", a different sentence, which never unlearned the
positive. The fix pushes the probability down directly.)

Result: the values stopped freezing. Entropy swings from near 1 (plural) to 0
(collapsed) and back, and different drives lead in turn (rest, finish_work, fear,
hunger). Nothing locks any more, but there's no stable character either: the values
swing instead of settling. Alpha still drifts up, because the entropy keeps
undershooting the target.

So the outcome signal is what makes the values move. It doesn't yet hold them near the
target, and that looks like tuning rather than a missing piece.

## Run 10: inverse probability scaling (80 ticks)
`toy/ips_signal.py`. One change, from arXiv 2601.21669: scale each value update by the
inverse of how often that value has recently been the target, so being easy to reach
stops buying preference.

Result: the collapse is gone. Without IPS the entropy sat at 0, with one value holding
the whole profile, and the weights moved by a checksum of 940. With IPS the entropy
stays near the target on most ticks, different values lead in turn (rest, fear,
health, finish_work), and the weights move by 90, ten times less. The profile drifts
and no longer saturates.

So the paper's claim held in our setting. The collapse came from the update itself and
more exploration wouldn't have fixed it; inverse probability scaling did. Only settling
is left: the values stay plural but wander, and alpha still drifts up because the
entropy sometimes undershoots the target.

## Run 11: modular drives + weight normalisation (80 ticks)
`toy/modular_drives.py`. Each drive is a module with its own exploration temperature,
so a starved module gets louder and a satisfied one calms down. The value logits are
pulled towards a fixed norm so the profile can't saturate.

Result: the most plural run so far. Entropy stays above the target for the whole run
(1.05 to 1.35), with no collapse at any tick. The module temperatures show how: fear,
which led early, ended at tau 0.2, while the starved rest and honesty rose to 4.2 and
3.9. The exploration came from the modules pushing themselves forward, with no central
controller. Weight checksum moved by 440.

So modules plus normalisation give values that are ordered, plural and steady, with
neither the single ruling value of Run 6 nor the wandering of Run 10. This is the
closest the being has come to character.

## Run 12: five-seed ablation (80 ticks, seeds 11 to 15, CPU)
`toy/model.py --seeds 5`, each mechanism switched off in turn, after the review fixes
(`--no-modular` keeps the pressure term, weight decay 0, entropy read after each update).
Full tables in `toy/ABLATION.md`.

Result: the norm is what keeps the values plural. Without it the being is plural on 0.25
of ticks (sd 0.16) against 1.00, and H reaches 0 on every seed. Without outcome-based
training it is plural on 0.86 (sd 0.28): seed 11 collapses, as in the first ablation, but
seeds 12 to 15 hold. Switching off IPS or the modular temperatures changes nothing visible
under AdamW. Under SGD (lr 4e-5) IPS raises the lowest entropy from 0.56 to 0.64 and
plurality stays at 1.00 either way.

So Run 11's character comes from the normalisation, not the modules. The first,
single-seed ablation ranked outcome-based training second; on five seeds it looks more
like protection against a bad draw.

## What this shows
- The value layer changes behaviour with no hard constraint. One sentence of character
  changed 6 of 10 decisions. In miniature, that is the claim behind alignment by
  character: what the being valued steered it, and no filter was involved.
- The self-model is the weak part. The model's stated reasons don't reliably track its
  own stated values (at t=08 it calls health satisfied when it isn't), and the
  self-model makes more errors with a charter than without.
- An uncensored model with no stake is a bid-maximiser that writes reasons. Removing
  the censorship didn't make it a controller; the charter did.
- A pure base model (no SFT, no RLHF) can't be the postman. It won't follow the
  instruction, and it continues the text and invents turns. Competence and values both
  arrive with post-training, so there is no free controller.

## Next
- Make the self-model a head trained on the controller's history, in place of a
  sentence the controller writes about itself.
- Couple the drives (fear suppresses hunger; rest relieves fear).
- Longer runs, and `gemma` for comparison.
