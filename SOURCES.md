# Sources

Papers and texts the mind-model overlaps with, gathered 1 Dec 2026. Each line says
what it is and what we can take from it. Sorted by theme.

## The architecture itself (global workspace)

- **A case for AI consciousness: language agents and global workspace theory.**
  arXiv 2410.11407. Argues a language agent with a central workspace, competing
  input modules and broadcast is, on GWT, a candidate conscious system. Take: our
  drives/workspace/postman split is the shape they formalise; their four GWT
  conditions are a checklist to test ours against.
- **Design and evaluation of a global workspace agent embodied in a realistic
  multimodal environment.** PMC11211627. A GWT agent built and evaluated; notes a
  plain Transformer's residual stream is workspace-like but not recurrent and not
  broadcast back to modules. Take: our drives must broadcast back, or we have a
  bottleneck, not a workspace.
- **Verbalizable Representations Form a Global Workspace in Language Models.**
  arXiv 2607.15495. The Jacobian lens finds a "J-space" in LLMs: a small privileged
  set of representations, reportable and broadcast, carrying tens of concepts. Take:
  a method to *measure* a workspace in a real model, and evidence post-training
  installs the Assistant's point of view in it.
- **The Ignition Index: Measuring Global Workspace Dynamics in Language Models.**
  arXiv 2608.05160. A scalar for all-or-none "ignition" in a model; transformers show
  it, state-space models do not. Take: a way to test whether our workspace has real
  ignition rather than graded build-up.
- **Does the Workspace Do the Work?** arXiv 2611.26018. A causal protocol that
  separates relaying a broadcast message from recombining it. Take: a test for
  whether our postman actually uses the workspace or just forwards.

## Drives, homeostasis, and value plurality

- **Having multiple selves helps learning agents explore and adapt in complex
  changing worlds.** PMC10334746. Modular agents (one subagent per need) beat a
  monolithic scalar-reward agent; exploration emerges for free because modules drag
  each other along. Take: the strongest argument that our drives should be separate
  modules, not one bid, and a direct route to keeping values plural.
- **Intrinsic Goals for Autonomous Agents: Model-Based Exploration in Virtual
  Zebrafish.** arXiv 2506.00138. Intrinsic drives with a learned world model,
  homeostatic action costs. Take: the homeostatic cost idea, which is our "cost of
  exploring" done properly.
- **The Conditions of Physical Embodiment Enable Generalization and Care.**
  arXiv 2510.07117. Grounds homeostatic drives in Heidegger (being-in-the-world,
  being-towards-death) and Spinoza's conatus; formalises an intrinsic drive as
  empowerment. Take: the philosophical spine for a being that has something at
  stake, and the argument that care follows from mortality.
- **Continuous Homeostatic Reinforcement Learning for Self-Regulated Autonomous
  Agents.** arXiv 2109.06580. Reward from the deviation of internal state from
  setpoints; links drive-reduction theory to RL. Take: the standard formalisation to
  borrow for our pressure/setpoint dynamics.
- **Extending homeostasis to thought dynamics (mind-wandering).** PMC11907069.
  Setpoint and time-decay as the parameters that control motivation. Take: our
  growth rates are time-decay; make them principled.

## Value collapse and how to stop it (the core finding)

- **Expected Return Causes Outcome-Level Mode Collapse in RL and How to Fix It with
  Inverse Probability Scaling.** arXiv 2601.21669. Shows collapse is a *structural*
  consequence of the expected-return objective, independent of exploration, entropy
  regularisation or the optimiser; the fix is inverse probability scaling (IPS-GRPO).
  Take: this is exactly our Run 7/9 result, named and proved, plus the fix. The
  richest single source for the next build.
- **A Comparative Theoretical Analysis of Entropy Control Methods in RL.**
  arXiv 2604.09676. Entropy change is governed by the covariance between
  log-probabilities and logit updates; covariance-based methods beat global entropy
  regularisation. Take: a sharper tool than a flat entropy target.
- **Reward Budgeting Reduces Premature Convergence.** arXiv 2611.05942. Entropy is a
  diagnostic, not the cause; a "sharpness factor" describes the real pressure. Take:
  watch sharpness, not only entropy.
- **Quantile Advantage Estimation for Entropy-Safe Reasoning.** arXiv 2509.22611.
  Two-sided entropy safety: avoid collapse *and* explosion. Take: our alpha ran away
  because we only guarded one side.

## Learned exploration (the temperature)

- **Soft Actor-Critic (and its automatic temperature tuning).** arXiv 1812.05905.
  The origin of learning the temperature against an entropy target, with the loss
  J(alpha) = E[-alpha (log pi + H_target)]. Take: our Run 7 is a hand-rolled version
  of this; adopt their exact form and the target-entropy convention.
- **Meta-SAC.** arXiv 2007.01932. Tunes the temperature by metagradient instead of a
  fixed entropy target. Take: a principled way to learn the *target itself*, which is
  closer to "the exploration is learned, not fixed" than a fixed H*.
- **Mind Your Entropy: Trajectory Entropy-Constrained RL.** arXiv 2511.11592.
  Constrains trajectory entropy rather than per-step entropy. Take: our plurality
  target should probably be over a trajectory, not one tick.

## Self-modifying weights (the values living in the parameters)

- **AutoHebb: Self-Modifying Neural Networks that Zero-Shot Infer and Continually
  Learn.** arXiv 2610.40757. Online Hebbian plasticity gated by a global
  "neuromodulator", meta-learned. Take: an alternative to backprop for the value
  update, and evidence that autonomous control of learning matters.
- **Meta-Reinforcement Learning with Self-Modifying Networks (MetODS).** Dynamic
  weights updated as a function of their own synaptic state and reward. Take: the
  self-referential update rule, closer to a being that rewrites itself.
- **Hebbian Attractor Networks for Robot Locomotion.** arXiv 2603.22512.
  Max-normalised plasticity turns weight dynamics into attractors (fixed points and
  limit cycles) shaped by update frequency and averaging window. Take: the mechanism
  that could make our values *settle into character* instead of breathing or
  collapsing. High value for the current open problem.
- **Self-Upgrading Embodied Agents.** arXiv 2611.31117. An agent rewrites one of its
  own tensors at night by reasoning, with a self-examiner that tests every edit
  against its unchanged self. Take: a protocol for safe self-modification, and
  evidence it holds without collapse over rounds.

## Self-models (the postman modelling the postman)

- **Attention Schema Theory** (Graziano). Consciousness as a schematic model of
  attention; also an engineering foundation for artificial consciousness. Take: the
  postman's self-model is literally an attention schema; build it as a predictive
  head.
- **Self-models induce self-regularization.** arXiv 2407.10188. Training a network to
  predict its own internal states makes it simpler, more regularised, more
  parameter-efficient. Take: a self-model head is not decoration; it should reduce
  the being's complexity. A testable prediction for our architecture.
- **Testing Components of the Attention Schema Theory in Artificial Neural Networks.**
  arXiv 2411.00983. Attention schemas improve modelling and cooperating with others.
  Take: the self-model is also the route to modelling other beings.
- **Frontiers of Self-Attention and Artificial Consciousness.** AAAI-SS. Attention
  self-modelling as the tractable target for consciousness research. Take: framing.

## Nietzsche and Freud (the vocabulary)

- **Nietzsche, Beyond Good and Evil §12** — the soul as "a society constructed out of
  drives and affects". The architecture's direct ancestor: many drives, one ordered
  society, no homunculus.
- **Modelling the mind: Nietzsche's epistemic ends in his account of drive
  interaction.** Tandfonline, 2023. Reads Nietzsche's drive psychology as a *fictive
  model*, not a literal explanation, and defends it against the homunculus charge.
  Take: the licence to treat our model the same way, and the warning about the
  homunculus we already try to avoid.
- **Nietzsche and Freud: The I and Its Drives** (Gardner). Drives as an enduring
  motivational context that outstrips conscious awareness and is *realised in*
  action, not merely a cause of it. Take: the exact sense in which our drives are
  not just inputs to a policy.
- **The drives as the primary explanatory items of Nietzsche's psychology.**
  PhilArchive. Drives have urging character, affective orientation, and embody an
  evaluative perspective ("each drive is the drive to something good, as seen from a
  standpoint"). Take: our drives should carry their own valuations, which is what
  the value layer is.
- **An economic model of the drives from Friston's free energy perspective.**
  Frontiers in Human Neuroscience, 2022. Reads Freud's drive theory through the free
  energy principle; drive as "a demand on the mind for work". Take: the bridge
  between Freud and the modern formalism, and a defence of drive-talk as science.
- **Apocalypse Now!: From Freud, through Lacan, to Stiegler.** PMC7214559. On the
  drive as a cybernetic feedback loop, and the death drive as a terminal,
  self-reproducing loop. Take: the vocabulary for our collapse finding (the
  repetition compulsion, the death drive) as a real dynamical phenomenon.

## What to incorporate, in priority order

1. **Inverse probability scaling in the value update** (2601.21669). The direct fix
   for the collapse. Scale each value update by the inverse of how often that value
   has recently been chosen, so popularity stops amplifying itself. This maps onto
   `outcome_signal.py` almost directly and is the single highest-value change.
2. **Modular drives** (PMC10334746). Make each drive its own sub-policy rather than
   one bid in one softmax. Plurality then emerges from the modules instead of having
   to be forced, and exploration comes free. The biggest structural change, and the
   one most likely to produce character.
3. **Weight normalisation for attractor dynamics** (2603.22512). Normalise the value
   update so the weights settle into fixed points or limit cycles instead of running
   away or freezing. The mechanism for "settling into character".
4. **Learn the target entropy itself** (Meta-SAC, 2007.01932). Stop handing the being
   a plurality level; let it set its own, which is what "the exploration is learned,
   not fixed" really means.
5. **Two-sided entropy control** (2509.22611). Guard against explosion as well as
   collapse. Our alpha ran away because we only watched one side.
6. **A self-model head that regularises** (2407.10188). Build the postman's
   self-model as a trained predictive head and test the paper's claim that it reduces
   the being's complexity. A clean, falsifiable prediction.
7. **Self-modification with a self-examiner** (2611.31117). For any weight edit, test
   it against the unchanged self and keep only what holds. The safety protocol for
   letting the being rewrite itself.
8. **Measure the workspace** (2607.15495, 2608.05160, 2611.26018). Apply the Jacobian
   lens, the Ignition Index and the causal protocol to check whether our workspace
   ignites and whether the postman actually uses it.

The first two are the next build. One fixes the collapse directly; the other removes
the condition that causes it.
