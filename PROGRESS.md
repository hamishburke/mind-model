# Progress log

## 2026-12-01 00:20
- Created project from Hamish's late-night brief.
- Wrote BRIEF.md (his idea, my reading, open questions).
- Wrote ARCHITECTURE.md draft 0.1: scope, problem, grounding, the six layers,
  the global intersection, the postman, a formal sketch placeholder, predictions
  placeholder, toy placeholder, limits, open problems.
- Next: formalise section 6 with equations, fill predictions and toy, deepen
  citations. Scheduled a background job to continue.

## 2026-12-01 01:05
- Built the toy: `toy/mind.py`, standard library, runs.
- Ran three configurations on `cydonia-24b` (uncensored, local): reflex baseline,
  postman with no charter, postman with a value charter.
- Result: the charter changed 6 of 10 choices (overrides 0 -> 6) with no hard
  constraint. The self-model is the weak part (20% error with charter).
- Wrote `RESULTS.md`, `toy/README.md`.
- Next: self-model as a trained head, drive coupling, longer runs, second model.

## 2026-12-01 01:20
- Pulled `TheBloke/Mistral-7B-v0.1-GGUF` (pure base, no SFT/RLHF) to
  /mnt/storage/models/mistral-7b-v0.1-base (4,368,438,912 bytes, verified).
- Added `mistral-7b-base` to llama-swap config (backed up first) and a `base`
  controller to `toy/mind.py`.
- Ran it: it does not follow instructions, invents its own turns, drifts off JSON.
  Competence and values both come from post-training. No free controller.
- Next: self-model as a trained head, drive coupling, longer runs, second model.

## 2026-12-01 01:40
- Built `toy/dynamic_values.py`: value weights start equal and update from the
  being's own outcomes, renormalised so value is a contest. Nothing set.
- Result: the values drift toward hunger (the fastest urge) and starve health and
  honesty. Exploration controls whether they concentrate or stay plural.
- Finding: "never set" is achievable, but the signal is what you choose, and the
  signal is a value judgement. Immediate-wellbeing signal grows a hedonist. The
  long-horizon signal is the open problem and the next build.
- Next: long-horizon signal, meta-value the being can rewrite, run on the model.

## 2026-12-01 02:15
- Found the training stack: comfy venv has ROCm torch 2.9 on the gfx1100 (7900 XTX),
  transformers 5.23. No peft/accelerate, so full-parameter updates used.
- Built `toy/weight_values.py`: the values live in a 135M model's weights, read as
  P(drive | "I value"), chosen by sampling, updated by training on the outcome.
- Two runs: no exploration collapsed to one value and froze; exploration 0.3 kept
  the values moving (honesty -> rest -> health). Weight checksum moved by ~936.
- Finding: values in the weights work and are dynamic, but a closed loop collapses
  or wanders. Keeping values plural needs a mechanism, and that is the next build.
- Next: long-horizon signal; learned exploration; run on the 7B base.

## 2026-12-01 02:45
- Built `toy/learned_exploration.py`: the exploration temperature is learned by the
  being (automatic entropy tuning against a target plurality). Fixed a sign error
  that made it explore less and collapse harder.
- Result: alpha climbed 0.98 -> 3.19 on collapse, exactly as designed, but the
  values still collapsed and stayed collapsed.
- Finding: exploration cannot prevent value collapse (it is a credit-assignment
  problem in the weights), and with no cost to exploring, the temperature runs away.
- Next: outcome-based training signal instead of choice-based; a cost to exploring.

## 2026-12-01 03:10
- Added a cost on exploring (regret of acting on a non-pressing drive) to
  `toy/learned_exploration.py`, fed into the temperature controller.
- Result: cost 2.0 too weak, alpha still ran away (0.98 -> 3.01); cost 10.0 settled
  it (peak ~1.26, then down to 0.67). The cost is the mechanism that lets alpha
  settle, at the point where plurality stops being worth the lost wellbeing.
- The values still collapse, so alpha settles on an unreachable target. The collapse
  is still the training-signal problem, and it is now the only thing left.
- Next: outcome-based training signal; make the cost itself learned.

## 2026-12-01 03:35
- Built `toy/outcome_signal.py`: full loop with outcome-gated training. First attempt
  trained "I do not value X." and it never bit (different context from the probe);
  fixed to push P(chosen | "I value") down directly on a bad outcome.
- Result: the values stopped freezing. Entropy breathes from ~1 to 0 and back, and
  different drives take the lead in turn. No longer a lock, not yet a stable character.
- Finding: the outcome signal is what makes the values dynamic. Holding them near the
  target is now a tuning problem, not a missing piece.
- Next: tune the entropy to settle; run the full loop on the 7B base; write it up.

## 2026-12-01 04:05
- Searched the literature and saved 18 sources to `SOURCES.md`, each with what to
  take from it. Wrote `PHILOSOPHY.md` mapping Nietzsche and Freud onto the
  architecture and the runs.
- Key find: arXiv 2601.21669 shows value collapse is a structural consequence of the
  expected-return objective, independent of exploration, and fixes it with inverse
  probability scaling. That is our Runs 6-8 result, named and proved.
- Incorporation plan added to SOURCES.md: IPS in the value update and modular drives
  are the next two builds.
- Next: implement IPS in the value update; modularise the drives.

## 2026-12-01 02:20
- Built `toy/ips_signal.py`: outcome-based training plus inverse probability scaling
  in the value update (arXiv 2601.21669).
- Result: the collapse is fixed. Entropy now stays near the target most ticks and the
  weights move by a checksum of 90, down from 940. The values stay plural and drift
  instead of freezing.
- Confirms the paper's claim in our setting: collapse was structural in the update.
  What remains is settling, and alpha still drifts up.
- Next: modularise the drives; weight normalisation for settling.

## 2026-12-01 02:40
- Built `toy/modular_drives.py`: each drive its own module with its own exploration
  temperature (starved modules get louder), plus a norm pull on the value logits.
- Result: the best plurality yet. Entropy above the target for the whole run, no
  collapse. Starved modules (rest, honesty) raised their own tau to ~4; the early
  dominator (fear) fell to 0.2. Exploration emerged from the modules.
- This is the closest to character: ordered, plural, steady. Neither tyranny nor
  wandering. Weight checksum moved by 440.
- Next: run the full loop on the 7B base; make the modules learn their own values.

## 2026-12-01 02:55 (deletion-first refactor)
- Repo put under git. Baseline commit `74dfb07`.
- Collapsed nine toy scripts into one `toy/model.py` with four `--no-*` switches; the
  superseded scripts are deleted and their lessons kept in `toy/EXPERIMENTS.md`.
  Production code: 1216 lines deleted, 182 added.
- Behaviour preserved: same seed reproduces the baseline trajectory and checksum
  (-440.3). Ablation in `toy/ABLATION.md`.
- Key result: weight normalisation is the load-bearing mechanism. Remove it and the
  values collapse (0.06 of ticks plural); outcome training second (0.38); IPS and
  modularity are insurance, not load-bearing (1.00 each).
- Next experiment: see the report. One obvious command: `model.py --ticks 80`.
