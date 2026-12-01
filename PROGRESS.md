# Progress log

## 2026-12-01 00:20
- Started the project from Hamish's late-night brief.
- Wrote BRIEF.md: the idea as Hamish gave it, my reading of it, and open questions.
- Wrote ARCHITECTURE.md draft 0.1: scope, problem, grounding, the six layers, the
  global intersection and the postman, with placeholders for the formal sketch,
  predictions and toy, then limits and open problems.
- Next: write section 6 as equations, fill in predictions and the toy, add citations.
  Scheduled a background job to carry on.

## 2026-12-01 01:05
- Built the toy, `toy/mind.py`, standard library only. It runs.
- Ran three set-ups on `cydonia-24b` (uncensored, local): reflex baseline, postman
  with no charter, postman with a value charter.
- Result: the charter changed 6 of 10 choices (overrides 0 -> 6) with no hard
  constraint. The self-model is the weak part, at 20% error with the charter.
- Wrote `RESULTS.md` and `toy/README.md`.
- Next: self-model as a trained head, drive coupling, longer runs, second model.

## 2026-12-01 01:20
- Pulled `TheBloke/Mistral-7B-v0.1-GGUF` (pure base, no SFT/RLHF) to
  /mnt/storage/models/mistral-7b-v0.1-base (4,368,438,912 bytes, verified).
- Added `mistral-7b-base` to the llama-swap config (backed up first) and a `base`
  controller to `toy/mind.py`.
- Ran it. It ignores the instructions, invents its own turns and drifts off JSON.
  Competence and values both come from post-training, so there is no free controller.
- Next: self-model as a trained head, drive coupling, longer runs, second model.

## 2026-12-01 01:40
- Built `toy/dynamic_values.py`. Value weights start equal and update from the
  being's own outcomes, renormalised so value is a contest. Nothing is set.
- Result: the values drift towards hunger (the fastest urge) and starve health and
  honesty. Exploration decides whether they concentrate or stay plural.
- Finding: "never set" works, but you still choose the signal, and that choice is a
  value judgement. A signal of immediate wellbeing grows a hedonist. A long-horizon
  signal is the open problem and the next build.
- Next: long-horizon signal, a meta-value the being can rewrite, run on the model.

## 2026-12-01 02:15
- Found the training stack: the comfy venv has ROCm torch 2.9 on the gfx1100
  (7900 XTX) and transformers 5.23. No peft or accelerate, so updates are
  full-parameter.
- Built `toy/weight_values.py`. The values live in a 135M model's weights, read as
  P(drive | "I value"), chosen by sampling and updated by training on the outcome.
- Two runs. With no exploration the values collapsed to one and froze. With
  exploration 0.3 they kept moving (honesty -> rest -> health). Weight checksum moved
  by ~936.
- Finding: values in the weights work and change, but a closed loop either collapses
  or wanders. Keeping them plural needs a mechanism, which is the next build.
- Next: long-horizon signal; learned exploration; run on the 7B base.

## 2026-12-01 02:45
- Built `toy/learned_exploration.py`. The being learns its own exploration
  temperature (automatic entropy tuning against a target plurality). Fixed a sign
  error that made it explore less and collapse harder.
- Result: alpha climbed 0.98 -> 3.19 on collapse, as designed, but the values still
  collapsed and stayed there.
- Finding: exploration can't prevent value collapse, which is a credit-assignment
  problem in the weights. With no cost to exploring, the temperature runs away.
- Next: train on outcomes instead of choices; put a cost on exploring.

## 2026-12-01 03:10
- Added a cost on exploring (the regret of acting on a drive that isn't pressing) to
  `toy/learned_exploration.py`, fed into the temperature controller.
- Result: cost 2.0 was too weak and alpha still ran away (0.98 -> 3.01). Cost 10.0
  settled it, peaking near 1.26 and falling to 0.67. The cost lets alpha settle where
  plurality stops being worth the lost wellbeing.
- The values still collapse, so alpha settles on a target it can't reach. The
  collapse is still the training-signal problem, and nothing else is left.
- Next: outcome-based training signal; make the cost itself learned.

## 2026-12-01 03:35
- Built `toy/outcome_signal.py`, the full loop with outcome-gated training. The first
  attempt trained on "I do not value X." and had no effect, because that is a
  different context from the probe. Fixed by pushing P(chosen | "I value") down
  directly after a bad outcome.
- Result: the values stopped freezing. Entropy swings from ~1 to 0 and back, and
  different drives lead in turn. There's no lock any more, and no stable character yet.
- Finding: the outcome signal makes the values move. Holding them near the target
  now looks like tuning.
- Next: tune the entropy to settle; run the full loop on the 7B base; write it up.

## 2026-12-01 04:05
- Searched the literature and saved 18 sources to `SOURCES.md`, each with what to
  take from it. Wrote `PHILOSOPHY.md`, mapping Nietzsche and Freud onto the
  architecture and the runs.
- arXiv 2601.21669 shows value collapse follows from the expected-return objective
  whatever the exploration, and fixes it with inverse probability scaling. That
  matches Runs 6-8.
- Added an incorporation plan to SOURCES.md: IPS in the value update, then modular
  drives.
- Next: implement IPS in the value update; split the drives into modules.

## 2026-12-01 02:20
- Built `toy/ips_signal.py`: outcome-based training plus inverse probability scaling
  in the value update (arXiv 2601.21669).
- Result: no more collapse. Entropy stays near the target on most ticks, and the
  weight checksum moves by 90, down from 940. The values stay plural and drift.
- This matches the paper in our setting: the collapse came from the update. What's
  left is settling, and alpha still drifts up.
- Next: split the drives into modules; weight normalisation for settling.

## 2026-12-01 02:40
- Built `toy/modular_drives.py`. Each drive is a module with its own exploration
  temperature (starved modules get louder), and a norm pull acts on the value logits.
- Result: entropy stayed above the target for the whole run, with no collapse.
  Starved modules (rest, honesty) raised their own tau to ~4, and fear, which led
  early, fell to 0.2. The exploration came from the modules.
- Ordered, plural and steady, with no single drive in charge and no wandering.
  Weight checksum moved by 440.
- Next: run the full loop on the 7B base; let the modules learn their own values.

## 2026-12-01 02:55 (deletion-first refactor)
- Put the repo under git. Baseline commit `74dfb07`.
- Collapsed nine toy scripts into one `toy/model.py` with four `--no-*` switches.
  Deleted the old scripts and kept their lessons in `toy/EXPERIMENTS.md`.
  Production code: 1216 lines deleted, 182 added.
- Behaviour preserved: the same seed reproduces the baseline trajectory and checksum
  (-440.3). Ablation in `toy/ABLATION.md`.
- Result: weight normalisation carries the load. Without it the values collapse
  (0.06 of ticks plural). Outcome training comes second (0.38). IPS and modularity
  hold at 1.00 each without the other, so they act as insurance.
- Next experiment: see the report. One obvious command: `model.py --ticks 80`.

## 2026-12-01 04:35 (ARCHITECTURE.md draft 0.2, and the equations as code)
- Wrote section 6 as equations 1 to 9 with a symbol table: pressure, bid, scores and
  attention, capacity and ignition, outcome, the value update with inverse probability
  scaling, the norm and the entropy floor it puts under plurality, the temperature, the
  self-model and the postman's objective. Each symbol is defined and each equation
  justified. The draft 0.1 sketch is kept verbatim as a quote above them.
- Filled section 7 with eight falsifiable predictions, each with its measurement and
  result. Verdicts: P3 latency, P4 ignition against reportability and P5 the entropy
  floor are PROVEN in the model; P6 the temperature holds for c >= 1 and not below,
  as the derivation says; P1 rebound and P2 self-model error under load are PARTIAL;
  P7 not run; P8 refuted.
- Wrote section 8 as a runnable plan and answered its question. Added sections 2.1 and
  2.2 with author-year citations, checked by search: Goldstein and Kirk-Giannini 2024,
  Gurnee et al. 2026, Rahbar 2026, Wu 2026, Dulberg et al. 2023, Sinha et al. 2026,
  Premakumar et al. 2024, Haarnoja et al. 2018, plus the classical set.
- Built `toy/sim.py`: the equations with numbers, standard library, seven experiments in
  0.7 s under `/usr/bin/python3`. It measures every prediction above.
- Three results:
  1. P8 is refuted. The postman loses to a fixed priority rule on wellbeing, 0.462
     against 0.694, and gains nothing on plurality, because the norm projection holds
     the values plural whatever the controller does. Cause: the postman's objective is
     circular. It is trained to attend to what it values, and its values are learned
     from what it attends to.
  2. The pressure-based cost of exploring has the wrong sign once the scores decorrelate
     from the pressures, which they do. The settled temperature rises with the cost
     instead of falling (2.46, 2.79, 3.71 at c = 0.2, 2, 10). The score-gap form
     replaces it and gives tau* = 1/c, confirmed to three decimals for c >= 1.
  3. The norm projection turns value plurality into a theorem. The minimum entropy
     over ||v|| = nu sits at one coordinate up and the rest equally down, and 20,000
     random directions never beat the closed form.
- Running the code caught two errors, both now fixed in the document. The entropy
  floor was first placed at a vertex of the sphere, which the check beat. And the bid
  log needed a floor at 0.02, or the self-model's regression target runs to minus
  fourteen and never learns.
- Also updated `toy/README.md` to cover both implementations.
- Next: tie the postman's objective to W rather than to v and rerun the comparison;
  couple the drives (fear suppresses hunger, rest relieves fear); replace the linear
  self-model with a trained head on the language model and run P7; make the
  pressure-based cost of exploring work; test the workspace with the Ignition Index and
  the causal protocol from SOURCES.md.

## 2026-12-01 13:15 (adversarial review, fixes, five-seed ablation, sources checked)
- An adversarial review of the code found that `sim.py` took the choice as the argmax of
  the scores, so the temperature changed nothing the being did. The choice is now drawn
  from a*. Every `sim.py` number in ARCHITECTURE.md sections 7 and 8.2 was re-measured;
  the old figures are kept beside the new ones. P8 still fails: over seeds 11 to 20 the
  postman's mean W is 0.522 against 0.694 for the fixed priority rule.
- Other `sim.py` fixes: ignition in P4 uses both conditions of equation 4, P3 is labelled
  as a standalone accumulator, P5's minimum is checked by projected descent, entropy no
  longer goes negative, and each experiment returns named checks. `sim.py --check` fails
  if a verdict stops matching `EXPECTED`.
- `model.py` fixes: `--no-modular` no longer drops the pressure term, sampling always runs
  on the CPU generator, AdamW runs with weight decay 0, entropy is measured after each
  update, the checksum is now the L2 distance the weights moved, the model revision is
  pinned, and `--seeds` and `--optim sgd` were added. `toy/requirements.txt` pins torch
  2.8.0 and transformers 4.57.6.
- Reran the ablation on five seeds (toy/ABLATION.md). The norm holds up: without it the
  being is plural on 0.25 of ticks against 1.00. Outcome-based training drops from a
  clear second to a one-seed effect: seed 11 collapses without it, seeds 12 to 15 don't.
  IPS and the modular temperatures make no difference under AdamW. The IPS check under
  SGD is calibrated (lr 4e-5) but not finished.
- Checked every citation against its own page and moved SOURCES.md into `sources/`, one
  note per paper. Fixed: Keramati, Dezfouli and Piray (2011) was the wrong paper (now
  Keramati and Gutkin 2011, 2014); "Wu (2026)" is He and Wu; two titles; the Freud quote.
  A quote attributed to Nietzsche couldn't be found and came out of PHILOSOPHY.md.
- Rewrote the prose across the repo to remove AI-writing tells. README.md is now written
  for a non-technical reader, in the first person.
- Next: finish the SGD check on IPS; give the drives the broadcast so the workspace
  measures in `sources/workspace/` have something to test; the earlier list above still
  stands.

## 2026-12-01 13:40 (IPS under SGD)
- Finished the IPS check under SGD (lr 4e-5, seeds 11 to 15, toy/ABLATION.md). Both
  variants stay plural on every tick. IPS raises the lowest entropy from 0.56 to 0.64 and
  does nothing else visible. SGD moved the weights a third as far as AdamW, so the test is
  weaker than the AdamW one.

## 2026-12-01 14:10 (P9: the slow drives)
- P8 scores the controllers on W, which the fixed priority rule minimises by
  construction. Added P9, stated before running: the postman keeps the slow L3 drives
  better met than the fixed rule. `sim.py --exp 8`, seeds 11 to 20.
- Refuted on both measures. Mean L3 pressure 0.642 for the postman against 0.326 for the
  fixed rule; longest L3 gap 53.2 ticks against 23.0; the postman is the only controller
  with ticks in crisis (0.16). The fixed rule is fair to slow drives because an ignored
  drive's pressure keeps rising until it is the loudest.
- README now defines "better" (wellbeing is 1 minus mean pressure, judged against a
  running average) and reports P9 beside P8.

## 2026-12-01 15:00 (philosophy checked against the texts)
- Checked every Nietzsche, Freud and Kant claim against named translations. Rewrote
  PHILOSOPHY.md. Removed: slave/master morality as installed/grown values (it is about
  ressentiment), "self-legislation" (by Kant's test, values grown from outcomes are
  heteronomous), eternal recurrence and amor fati for Run 9, genealogy as making values
  one's own, collapse as the death drive. Corrected: Nietzsche worried about anarchy as
  well as tyranny, and his society of drives has a governing class (BGE §19). The §12
  quote is Norman's translation. Every correction is listed at the end of the file.
- Found a gap in the reasoning, not just the reading: entropy measures spread, not rank
  order, so the metric can't tell character from a crowd that values everything equally.
  Stated in PHILOSOPHY.md and the README; a rank-order measure is the next step.
- ARCHITECTURE.md section 5 said the regress "stops" while sections 6 and 10 say it moves.
  Now consistent.
