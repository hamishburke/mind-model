# A layered architecture of consciousness: drives, the global intersection, and the postman

Draft 0.1, 1 December 2026. Working document, aimed at master's-paper level.

Draft 0.2, 1 December 2026. Section 6 written out as equations with a symbol table,
section 7 given eight falsifiable predictions and their measured results, section 8 given
a runnable plan and answered, section 2 given author-year citations. The toy is
`toy/sim.py`: standard library, seven experiments, under a second to run.

Draft 0.3, 1 December 2026. An adversarial review found that `sim.py` took the choice as
the argmax of the scores, so the temperature changed nothing the being did and equation 9
was not implemented. The choice is now drawn from the broadcast policy a*. Every number in
sections 7 and 8.2 was re-measured, and the draft 0.2 numbers are kept beside the new
ones. Also corrected: ignition in P4 uses both conditions of equation 4, P3 is labelled
as a standalone accumulator, P5's minimum is checked by descent rather than random
search, and P8 is averaged over ten seeds. `sim.py --check` fails if any verdict here
stops matching the code.

Draft 0.4, 1 December 2026. Prose rewritten for plainness; no equation, number or verdict
changed.

Draft 0.5, 1 December 2026. Added P9: the controllers scored on the slow drives rather than
on W, since W is what the fixed priority rule minimises. Measured by `sim.py --exp 8`.

## 0. Scope

This document proposes a functional architecture for consciousness: what the system
computes, how its parts interact, and what it predicts. It does not claim to solve the
phenomenal problem, and section 9 says where it stops. The claim is narrower and can be
checked. Attention, integration, control and self-modelling can be built as layers of
competing drives, arbitrated by a learned controller, and the result has the functional
profile people mean when they say "conscious."

## 1. The problem

Models of mind keep failing in two ways.

The first is the homunculus: a little person inside, watching the show. Dennett's
critique of the Cartesian theatre names it. Any controller has to be explained, and
can't simply be assumed.

The second is flatness. Treat cognition as one uniform process and you lose the felt
structure of a mind as a *contest* between wants of different kinds and weights. Most of
the interesting dynamics live in that structure.

The architecture below tries to avoid both. Its controller is itself a learned model, and
it sits over layers of drives with different origins and time horizons.

## 2. Grounding

None of the parts is new. What is new is how they are put together. Each line below names
a source, its year, and the one thing this document takes from it. The `sources/` directory
has a note on each, with what to implement from it.

### 2.1 The classical sources

- Global Workspace Theory (Baars 1988; Dehaene, Kerszberg and Changeux 1998; Dehaene
  and Changeux 2011): consciousness as a limited-capacity workspace where competing
  specialist processes broadcast. Taken: the workspace, the capacity limit and ignition
  (equations 3 and 4).
- Attention Schema Theory (Graziano and Kastner 2011; Graziano and Webb 2014): the brain
  builds a simplified model of its own attention, and "awareness" refers to that model.
  Taken: the postman's self-model is an attention schema, built as a predictive head
  (equation 8).
- Predictive processing and active inference (Friston 2010; Clark 2013): the system
  minimises prediction error, and perception and action are both inference. Taken: the
  outcome signal is a prediction error against the being's own running baseline
  (equation 5).
- Society of Mind (Minsky 1986): mind as a society of simple agents. Taken: the drives
  are separate modules rather than one bid in one softmax.
- Multiple drafts, and pandemonium (Selfridge 1959; Dennett 1991): content is settled by
  competition, never read off a screen. Taken: the workspace has no observer, and the
  winner is whatever wins.
- Somatic marker hypothesis (Damasio 1994): affect as a fast valuation signal in
  decisions. Taken: each drive carries its own valuation, which is what the value layer
  is.
- Dual-process theory (Kahneman 2011): fast and automatic against slow and deliberate.
  Taken: the order of the layers, from fast and hardwired at L0 to slow and constructed
  at L3.
- Homeostatic reinforcement learning (Keramati and Gutkin 2011, 2014): reward from how
  far internal state sits from its setpoints. Taken: the pressure dynamics and the relief
  term (equation 1).
- Freud's structural model (Freud 1923): the crude ancestor of layered drives with a
  mediating controller. Named for lineage; the theory isn't adopted.
- Nietzsche's drive psychology (Nietzsche 1886, Beyond Good and Evil §§6, 12, 19): the
  soul as "a society constructed out of drives and affects" (Norman's translation), in
  which every drive "wants to be master" (Kaufmann). Taken: drives as the primary
  explanatory items, and the self as something the system produces rather than an
  observer of it. PHILOSOPHY.md
  covers the vocabulary the model and the philosophy share.

### 2.2 The computational sources, with authors

- Goldstein and Kirk-Giannini (2024), arXiv:2410.11407. On GWT, a language agent with a
  central workspace and broadcast is a candidate conscious system. They give four GWT
  conditions to test ours against.
- Gurnee et al. (2026), arXiv:2607.15495. A "J-space" in language models: a small,
  privileged set of representations that is reportable, broadcast, and carries tens of
  concepts. A way to measure a workspace in a real model.
- Rahbar (2026), arXiv:2608.05160. The Ignition Index, a scalar for all-or-none ignition
  fitted to probe-accuracy curves. A way to test equation 4 against a model.
- He and Wu (2026), arXiv:2611.26018. A causal protocol that tells relaying a broadcast message
  apart from recombining it. It is the test for whether the postman uses the workspace or
  merely forwards it.
- Dulberg, Dubey, Berwian and Cohen (2023), PNAS 120(28), e2221180120. Modular agents
  with one subagent per need beat a monolithic scalar-reward agent, and exploration
  emerges from the modules. This is the case for modular drives.
- Sinha, Elango and Liu (2026), arXiv:2601.21669. Outcome-level mode collapse follows from
  the expected-return objective itself, whatever the exploration, entropy regularisation
  or optimiser. The fix is inverse probability scaling. Taken directly into equation 6,
  and it explains the collapse recorded as Runs 6 to 8 in RESULTS.md.
- Premakumar, Vaiana, Pop, Rosenblatt, Schwerz de Lucena, Ziman and Graziano (2024),
  arXiv:2407.10188. Training a network to predict its own internal states makes it
  simpler and more parameter-efficient. Taken: the self-model head should reduce the
  being's complexity, which is prediction P7 below.
- Haarnoja et al. (2018), arXiv:1812.05905. Automatic temperature tuning against an
  entropy target, with the loss J(alpha) = E[-alpha (log pi + H*)]. The ancestor of
  equation 7.
- Cowan (2001): the workspace holds few items, near four. Taken: the capacity constant k
  in equation 4.

## 3. The layers

From fast and hardwired to slow and constructed:

- L0, instincts. Fixed action tendencies: avoidance, approach, threat response,
  homeostasis. Hardwired, fast and low-dimensional. They don't learn.
- L1, urges. Affective impulses such as hunger, desire, fear and curiosity. Fast, specific
  to one drive, and modulated by internal state. They learn only their triggers.
- L2, desires. Learned goals and preferences, shaped by reward history. They are what
  "I want" usually means. They form slowly and can conflict with each other.
- L3, values. Stable evaluative priors about what matters across contexts. They set the
  weights the other layers are judged against, and they change slowest of all.
- L4, the postman (controller). A learned policy that reads the workspace and allocates
  attention and action. It is a model trained on the consequences of its own choices, so
  there is no homunculus.
- L5, metacognition. The postman's model of the postman: a self-model built from the
  inside, the same way the attention schema is.

## 4. The intersection (global workspace)

The workspace is where the layers' signals meet. Each active drive sends a bid made of a
scalar urgency, a content vector and a time horizon. The bids compete for a narrow
channel. The winner is broadcast and becomes available everywhere, and it is what the
system is "conscious of" at that moment.

Two properties matter. The first is ignition: above a threshold, the winner recruits the
whole workspace and the state becomes stable and reportable. The second is capacity. Only
a few items can hold the floor at once, which is why consciousness feels serial while the
machinery underneath runs in parallel.

## 5. The postman

The postman has three jobs.

1. Arbitration. It doesn't create drives; it chooses among them. It can suppress, defer
   or amplify.
2. Sequencing. It orders actions over time, holding a deferred drive while a
   higher-priority one acts.
3. Self-modelling. It keeps a running model of its own attention. That is what lets the
   system say what it is attending to, and be wrong about it. Whether its errors resemble
   people's is prediction P2, which holds only in part.

The postman is a *product* of the workspace. It is trained on the workspace's own
history, so it sits inside the system it arbitrates instead of watching from outside.
That removes the little observer, but not the regress: equation 8 moves the question to
why a system that models its own attention should count as aware (section 10).

## 6. Formal sketch

Draft 0.1 carried this sketch. It is kept here because the equations should be checked
against it:

> Each drive `i` at time `t` has state `s_i`, a bid `b_i = f(s_i, context)`, and a
> value weight `v_i`. Attention `a = softmax(b / tau)` with precision `tau`. The
> postman is a policy `pi(a | workspace)` trained to maximise long-horizon value under
> the L3 weights, with a self-model head predicting its own `a`. Ignition is a threshold
> nonlinearity on the winning bid.

The equations follow. Time is discrete, t = 0, 1, 2, ..., and there are N drives indexed
by i. `toy/sim.py` runs the whole system. Every equation here has a line in that file, and
where the code has a comment it uses the same equation number as the heading.

### Symbols

| symbol | meaning | range or type |
|---|---|---|
| N | number of drives | 6 in the toy |
| i, t | drive index, tick index | integers |
| p_i(t) | pressure: how unmet drive i is | [0, 1] |
| g_i | growth rate of drive i, set by its layer | > 0, largest at L0 |
| r_i | relief acting on drive i provides | [0, 1] |
| w_i | baseline salience of drive i | real |
| kappa | gain from pressure to urgency | 1.0 |
| sigma_i | noise on drive i's bid | >= 0 |
| v_i(t) | value weight: what the system endorses | real, ||v|| = nu |
| lambda | endorsement gain: how much value moves attention | >= 0 |
| z_i(t) | arbitration score | real |
| tau(t) | workspace precision (temperature) | (0, inf) |
| k | workspace capacity | integer, 3 in the toy |
| theta_I, delta | ignition level and margin thresholds | real |
| a_i(t) | attention share | simplex |
| a*_i(t) | broadcast content: attention after the capacity cut | simplex, at most k nonzeros |
| W(t) | wellbeing: one minus mean unmet demand | [0, 1] |
| Wbar(t) | running baseline of W | [0, 1] |
| alpha | baseline adaptation rate | (0, 1) |
| u(t) | outcome: deviation of W from its baseline | real |
| phi_i(t) | value profile, softmax(v) | simplex |
| f_i(t) | recent share of choices of drive i | simplex |
| gamma_f | decay of the choice-share memory | (0, 1) |
| s(t) | inverse probability scaling factor | > 0 |
| beta_v | value learning rate | > 0 |
| nu | target norm of v | > 0 |
| mu | soft norm-pull strength | >= 0 |
| c | cost of acting on a non-best drive | > 0 |
| H(a) | Shannon entropy of a | [0, log N] |
| M, m | self-model weight matrix and bias | real |
| e(t) | self-model error | [0, 1] |
| gamma | postman's horizon | [0, 1) |

### (1) Pressure

    p_i(t+1) = clip( p_i(t) + g_i (1 - p_i(t)) - r_i 1[c(t) = i], 0, 1 )

Pressure grows towards a ceiling of 1 and drops when the drive is acted on. The (1 - p)
term stops an unmet drive running to infinity. Growth is fastest when the drive is nearly
satisfied and slows as it saturates, so a long-ignored drive is loud but bounded. This is
the homeostatic-drive form of Keramati and Gutkin (2011, 2014), with demand that
accumulates in place of an error against a setpoint. g_i is the only place the layer
enters the dynamics. L0 instincts build fastest (0.20 for fear in the toy) and L3 values
slowest (0.03 for honesty), so values are slow by construction.

### (2) Bid

    b_i(t) = w_i + kappa log( max(p_i(t), p_floor) ) + eta_i(t),    eta_i ~ Normal(0, sigma_i^2)

The bid is what the drive demands. It is kept apart from v_i, which is what the system
endorses, because the architecture depends on demand and endorsement being able to
disagree. The log turns pressure into urgency with diminishing returns: a drive at 0.9 is
louder than one at 0.5 but not twice as loud. It also keeps scores on a similar scale
across drives whose growth rates differ a lot.

p_floor = 0.02 keeps a satisfied drive quiet without making it infinitely quiet. Without
the floor the log diverges as p goes to zero, and the self-model in equation 8 can't learn,
because its regression target sits near minus fourteen. Running the code is how this
turned up. w_i is the drive's fixed voice, the part of its urgency that doesn't depend on
state, and sigma_i is its noise.

### (3) Scores and attention

    z_i(t) = b_i(t) + lambda v_i(t)
    a(t)   = softmax( z(t) / tau(t) )

The score is demand plus endorsement. lambda couples what the being values to what it
attends to, and it separates a reflex from a controller. With lambda = 0 the being is a
pure bid-maximiser. That is what the uncensored language model in Run 4 turned out to be:
it picked the loudest drive every tick and attached a fluent rationale. tau is the
workspace precision. As tau goes to zero the workspace becomes winner-take-all, which is
Run 1's fixed reflex, and as it goes to infinity it stops discriminating. tau isn't a
hyperparameter here; equation 7 learns it.

### (4) Capacity and ignition

    a*_i(t) = a_i(t) 1[i in top-k(a)] / sum_j a_j 1[j in top-k(a)]          (capacity)
    I(t)    = 1[ z^(1)(t) >= theta_I  and  z^(1)(t) - z^(2)(t) >= delta ]   (ignition)

z^(1) and z^(2) are the largest and second-largest scores. The capacity cut is why the
workspace is serial on top of parallel machinery. Only k items are broadcast, so anything
outside the top k never reaches the modules that would use it. The toy has k = 3; Cowan
(2001) puts the human figure near four.

Ignition needs an absolute level and a margin over the runner-up. The margin is the
condition that matters. A high score that is closely contested isn't a settled content,
and the system should be slow and unreliable there. P3 and P4 test exactly this, which is
why the toy measures the margin and not the level.

### (5) Outcome

    W(t)    = 1 - (1/N) sum_i p_i(t)
    u(t)    = W(t) - Wbar(t),      Wbar(t+1) = (1 - alpha) Wbar(t) + alpha W(t)

W is the being's standing: one minus mean unmet demand, so 1 means fully satisfied. u is
the deviation from the being's own recent average. If the signal were W itself, a being
that was always comfortable would learn nothing from comfort, and a being in a bad state
would learn nothing from getting better. This is the reward-prediction-error form (Schultz
1997; Daw, Niv and Dayan 2005), with the being's homeostatic standing as the reward. It
links to the active-inference reading in section 2.

### (6) Value update

    phi(t)   = softmax( v(t) )
    f_i(t+1) = (1 - gamma_f) f_i(t) + gamma_f 1[c(t) = i]
    s(t)     = (1/N) / ( f_{c(t)}(t) + epsilon )
    v_i(t+1) = v_i(t) + beta_v u(t) s(t) ( 1[i = c(t)] - phi_i(t) )

The bracket is the policy gradient of log phi for the chosen drive. The update raises the
chosen drive's value weight when the outcome beat the baseline and lowers it when it
didn't. So each value has a history that traces back to lived consequence. What is
installed is the starting point (equal weights) and the yardstick W the outcome is measured
against.

The s(t) factor is the correction from Sinha, Elango and Liu (2026). They show that the
expected-return objective multiplies each outcome by how often it occurs. Outcomes that
are merely reachable get reinforced for being reachable, the probability ratio between
outcomes diverges exponentially, and the policy collapses onto a subset however much
exploration is added. Dividing by the recent choice share removes the multiplier and
provably gives a reward-proportional fixed point. Runs 6 to 8 in RESULTS.md show that
collapse and its repair, found by experiment before the paper turned up.

### (6b) The norm, and the floor it puts under plurality

    ||v(t)|| = nu                                (projection)
    v <- v - mu (||v|| - nu) v / ||v||           (soft pull, the alternative)

Softmax ignores a constant added to v but not a scaling of v, so the norm of v alone
bounds how concentrated the value profile can get. Maximising phi_1 subject to
||v|| = nu with Lagrange multipliers gives v_1 = a and v_j = b for j > 1, with

    a = nu sqrt((N-1)/N),   b = -nu / sqrt(N(N-1))

That is one coordinate up and the rest equally down, which concentrates the distribution
as far as the norm allows. The entropy at that point is the floor:

    H_min(nu, N) = -[ p log p + (N-1) q log q ],   p = e^a/(e^a + (N-1)e^b),  q = (1-p)/(N-1)

For N = 6, H_min is 1.766 at nu = 0.5, 1.668 at nu = 1, 1.230 at nu = 2 and 0.318 at
nu = 4. So the norm pull does more than regularise. It puts a floor under value
plurality, and that is why the ablation in toy/ABLATION.md found weight normalisation to
be the load-bearing mechanism, with the other three as insurance. Prediction P5 tests this
directly. The first version of this document put the floor at a vertex of the sphere,
which is wrong, and the numeric check in `sim.py --exp 5` beat it.

### (7) Temperature

    J(tau) = H(a(tau)) - c * sum_i a_i(tau) ( z^(1) - z_i )
    tau(t+1) = tau(t) + beta_tau dJ/dtau

Plurality has value, and acting against the best-scoring drive has a cost. Both terms rise
with tau. A flatter policy has higher entropy, and it also puts more mass on drives
further below the top, so the optimum lies in between. Expanding to second order in 1/tau
gives

    dJ/dtau = Var(z)/tau^2 ( 1/tau - c ),   so the fixed point is   tau* = 1/c

The workspace sharpens in proportion to the cost of exploring. With c = 0 the objective is
pure entropy, the optimum is at tau going to infinity, and the temperature runs away. Run 7
recorded exactly that failure: alpha climbed from 0.98 to 3.19 and never came back. The
same expansion says the closed form holds only while 1/tau is small, so it should hold for
c >= 1 and fail for small c. P6 measures both halves.

There is a negative result here too. Define the cost against pressure instead, as
sum_i a_i ( max_j p_j - p_i ), and its sign depends on the covariance between score and
pressure. In the runs that covariance is negative, because the drives with high value
weights get chosen and therefore relieved. The cost term then raises the temperature
instead of bounding it. With the pressure form, the settled temperature is 2.46, 2.79 and
3.71 for c = 0.2, 2 and 10: it rises with the cost of exploring, which is backwards. The
score-gap form is used because its sign doesn't depend on that covariance. The pressure
form matters more physiologically, since it refers to the body's state, and making it
work is an open problem.

### (8) Self-model

    x(t)      = a*(t)                                  (the broadcast, and nothing else)
    zhat(t+1) = M x(t) + m
    m(t+1)    = softmax( zhat(t+1) / tau(t) )
    M <- M - beta_m ( zhat(t+1) - z(t+1) ) x(t)^T
    e(t+1)    = (1/2) sum_i | m_i(t+1) - a*_i(t+1) |

The self-model reads only what the workspace broadcast and never sees the drives. That
makes it a model of attention instead of a copy of the input, which is the Attention
Schema Theory claim (Graziano and Kastner 2011; Graziano and Webb 2014) in code. Its error
is the total-variation distance between what the being says it attends to and what it
does attend to. A person misreporting their own attention would show up as this quantity.

This is the one place the homunculus is removed. M is a function of the workspace, the
workspace is a function of the drives, and the drives are the system. Nothing stands
outside and watches. The regress moves rather than disappears: the question becomes why a
system that models its own attention should count as aware rather than as merely
computing. Section 9 leaves that question open.

### (9) The postman

    pi_theta(a | w) = softmax( ( b + lambda v ) / tau ),    theta = (lambda, tau, M, m)
    J(theta) = E[ sum_t gamma^t sum_i v_i(t) a_i(t) ]

The postman creates nothing. It sets how sharply to arbitrate (tau), how much values weigh
against demands (lambda) and how to model itself (M, m). It is trained to make the being
attend to what it values over a horizon gamma.

The two implementations do less than this. In `sim.py`, equation 7 learns tau and the
self-model loss trains M, but lambda is a fixed gain of 0.8 and J is never optimised, so
the postman is never trained against its own stated objective. In `model.py` a language
model's parameters play all three roles, read at the probe "I value" and updated by the
outcome loss. Neither implementation closes the loop from J back to the policy, and 8.2
shows what that costs.

## 7. Testable predictions

Draft 0.1 listed four candidates, quoted below. They are written out here as P1 to P9,
each with the measurement that would settle it and the result where `toy/sim.py` has been
run. Verdicts take three values: PROVEN, PARTIAL and UNPROVEN. A run in the toy isn't
evidence about minds, and section 7.2 says what it is evidence about.

> Candidates: that suppressing a drive raises its bid over time (rebound); that the
> self-model diverges from behaviour under load (people misreport their own attention);
> that value conflicts slow arbitration in a measurable way; that ignition threshold
> predicts reportability.

Each result below is from draft 0.3, with the choice sampled from a*. Where draft 0.2
measured it differently, with the choice taken as the argmax and the temperature inert,
its numbers follow.

### 7.1 The predictions

**P1. Rebound.** Suppressing a drive raises its pressure above the control, raises its
score at the moment of release, and makes it take the floor sooner after release.
Measurement: two beings on the same seed, one with `honesty` suppressed for 100 ticks
and then released. Compare pressure at release, mean score over the 50 ticks after
release, and wins in the remaining 100 ticks. `sim.py --exp 1`.
Result: pressure at release 0.214 control against 0.945 suppressed; mean score after
release -0.984 against -0.431; wins 3 against 2. At seeds 1, 2 and 3 the wins are 4
against 3, 4 against 4 and 4 against 2, so the suppressed drive never wins more after
release. The pressure and score halves hold by a wide margin. The win-rate half leans
against the prediction.
Draft 0.2: pressure 0.416 against 0.945; mean score -0.891 against -0.376; wins 3
against 1, too few to read either way.
Verdict: PARTIAL.
Human analogue: a suppressed drive rebounding has the shape of ironic process theory
(Wegner 1994) and of reactance. Those are cognitive, though, and this is a pressure
integral, so the toy supports the integral and says nothing about the psychology.

**P2. Self-model error under load.** The self-model's error rises with the number of
drives and with the noise on the bids.
Measurement: mean total-variation error over the last 200 of 400 ticks, for N = 2, 3, 6
and bid noise 0.05, 0.5, 1.0, 2.0. `sim.py --exp 2`.
Result: error rises with N at every noise level, from 0.176 at N = 2 through 0.305 at
N = 3 to 0.377 at N = 6 (noise 0.05). It doesn't rise steadily with noise at any N. From
noise 0.05 to 2.0 it goes 0.176 to 0.195 at N = 2, 0.305 to 0.350 at N = 3 and 0.377 to
0.384 at N = 6, with dips in between.
Draft 0.2: error rose with N, from 0.033 at N = 2 through 0.236 at N = 3 to 0.388 at
N = 6. It rose with noise at N = 2 (0.033 to 0.094) and at N = 6 (0.388 to 0.427) and was
flat at N = 3 (0.236 to 0.229, inside the noise of the estimate).
Verdict: PARTIAL. The load effect is strong and the noise effect is weak, and the
prediction as written overstates the second.
Human analogue: people misreport their own attention under load. That is the shape of
change blindness (Simons and Chabris 1999) and of confabulated reasons (Nisbett and
Wilson 1977). The toy offers a mechanism for the misreport and makes no claim about
people.

**P3. Arbitration latency.** The time to settle on a content rises as the top-two margin
falls, and is longest when the margin is zero.
Measurement: a leaky evidence accumulator with two alternatives, drift plus and minus
g/2, noise sigma = 0.05, leak 0.02 and threshold 0.4; mean samples to decide over 4000
trials at each margin. `sim.py --exp 3`.
Result: mean samples 51.2, 24.1, 9.6, 4.9, 2.6, 1.5 and 1.0 for margins 0.00, 0.02, 0.05,
0.10, 0.20, 0.40 and 0.80. Monotone decreasing, a factor of fifty across the range. The
numbers are the same in both drafts. The accumulator stands alone, though. It never runs
a `Being`, whose arbitration finishes within one tick, so it shows the known shape of a
leaky accumulator without measuring the architecture.
Verdict: PROVEN for the accumulator; not yet measured in the model. Putting the
accumulator inside `Being.tick()` would make it a test of the architecture.
Human analogue: the response-time cost of conflict is the conflict-monitoring account
(Botvinick et al. 2001), and the shape is that of the drift-diffusion model (Ratcliff
1978). Falsifier: a non-monotone relation, or a decision time that fails to rise as the
margin goes to zero.

**P4. Ignition predicts reportability.** The self-model's report about its own content is
accurate when the workspace ignites and inaccurate when it doesn't.
Measurement: 4 drives, capacity 2, 3000 ticks; accuracy of the self-model's argmax
against the actual argmax, binned by the margin. Ignition uses both conditions of
equation 4. `sim.py --exp 4`.
Result: accuracy 0.37 in [0.00, 0.10) rising to 0.65 in [1.00, 10.00), with no reversal;
ignited ticks 0.54 against unignited 0.38; overall 0.48 against a chance rate of 0.25.
The direction holds and the effect is smaller than in draft 0.2.
Draft 0.2, with ignition judged on the margin alone: accuracy 0.43 in the margin bin
[0.00, 0.10) rising to 0.78 in [1.00, 10.00), with no reversal; ignited ticks 0.72
against unignited 0.55; overall 0.64 against a chance rate of 0.25.
Verdict: PROVEN, in the model.
Human analogue: ignition and reportability are coupled in the global neuronal workspace
account (Dehaene and Changeux 2011; Sergent, Baillet and Dehaene 2005). Falsifier:
accuracy flat in the margin, or unignited ticks reported as accurately as ignited ones.

**P5. The entropy floor.** With ||v|| held at nu, the value entropy never falls below
H_min(nu, N). Without the norm it falls to zero.
Measurement: the closed form checked against projected gradient descent from 20 random
starts on the sphere of radius nu; then the minimum entropy over 300 ticks at nu = 0.5, 1,
2 and 4, with the norm pinned and free. `sim.py --exp 5`.
Result: descent reaches 1.2297 at nu = 2, matching the closed form to four decimals. With
the norm pinned, the minimum entropy is 1.7657, 1.6687, 1.2354 and 0.3674 against floors
of 1.7657, 1.6683, 1.2297 and 0.3185. With the norm free it is 0.0000 and ||v|| runs to
6.42.
Draft 0.2 checked the closed form against 20000 random directions and found it never
beaten (1.2297 against 1.2464 at nu = 2). Random search can't show a minimum, since it
never came near the floor, which is why draft 0.3 uses descent. Draft 0.2's pinned
minimum entropy was 1.7659, 1.6738, 1.2302 and 0.3509 against floors of 1.7657, 1.6683,
1.2297 and 0.3184, above the floor and within 0.03 of it at every nu. With the norm free
it was 0.0000 and ||v|| ran to 8.49.
Verdict: PROVEN, in the model. This one is closer to a theorem than an experiment: it is
proved for the projection and confirmed numerically for both forms.
Falsifier: any nu at which the pinned minimum entropy falls below H_min(nu, N).

**P6. The temperature.** The settled temperature is the reciprocal of the cost of
exploring, tau* = 1/c, but only while 1/tau is small.
Measurement: settled tau over the last 100 of 400 ticks, for c from 0.1 to 10.
`sim.py --exp 6`.
Result: the ratio of settled tau to 1/c is 1.00, 1.00, 1.00 and 1.02 at c = 1, 2, 5 and
10, and 0.88, 0.46 and 0.25 at c = 0.5, 0.2 and 0.1. That is the pattern the expansion's
own validity condition predicts: the closed form holds where it should and fails where it
should. In draft 0.2 the temperature had no effect on behaviour. It now sets how sharply
the choice is drawn.
Draft 0.2: 1.00, 1.00, 1.00 and 1.07 at c = 1, 2, 5 and 10, and 0.84, 0.42 and 0.22 at
c = 0.5, 0.2 and 0.1.
Verdict: PROVEN for c >= 1, UNPROVEN below it, which is what the derivation claims.

**P7. The self-model regularises.** Adding the self-model head reduces the being's
effective complexity, as it does in Premakumar et al. (2024).
Measurement: the real log canonical threshold of the controller's weights with and
without the self-model loss, the measure that paper uses. Not yet run. It needs the
language model in `model.py`, because the linear map in `sim.py` is a 6 by 6 matrix with
no interesting complexity to reduce.
Verdict: not yet run.

**P8. The postman beats a fixed priority rule.** Postman-mediated arbitration gives
higher wellbeing than a fixed priority rule under conflicting values. This is draft 0.1's
question for the toy, stated as a prediction so that it could fail. It did.
Measurement: mean wellbeing over the last 200 of 400 ticks for the postman, the postman
with tau frozen at 1, a fixed priority rule that always takes the highest-pressure drive,
and a bid-maximiser with lambda = 0, on the same drives. `sim.py --exp 7`.
Result: over seeds 11 to 20 (sd across seeds in brackets), mean W is 0.522 (0.009) for the
postman, 0.544 (0.010) with tau frozen at 1, 0.694 (0.000) for the fixed priority rule and
0.660 (0.007) for the bid-maximiser. The postman is worse than the fixed rule by 0.172.
The learned temperature makes it worse: tau settles at 1/c = 0.5 and sharpens the choice
towards what is valued. Value entropy is 1.482, 1.468, 1.520 and 1.496, so the postman
adds nothing to plurality either.
Draft 0.2, on one seed: mean W was 0.462 for the postman, 0.694 for the fixed priority rule
and 0.627 for the bid-maximiser, a gap of 0.232, with value entropy 1.513, 1.520 and 1.530.
Because the choice was the argmax, the temperature did nothing, and the "postman" was the
rule "take the top of b + lambda v". That result was about lambda, not about a controller.
Verdict: UNPROVEN, in the direction of being refuted. Section 8.2 diagnoses the cause. The
postman's objective is circular: it is trained to attend to what it values, its values
are learned from what it attends to, and nothing in the objective refers to the being's
actual standing.

**P9. The postman looks after the slow drives.** P8 scores the controllers on W, which is
mean pressure, and the fixed priority rule minimises pressure by construction. So P8 tests
the rule on its own objective. P9 asks whether the postman buys something the rule can't:
that it keeps the slow L3 drives, health and honesty, better met than the fixed rule.
Stated before it was run.
Measurement: the same four controllers over seeds 11 to 20, last 200 of 400 ticks. Mean
pressure on the L3 drives; the longest run of ticks in which an L3 drive was never chosen;
and the share of ticks with any drive at pressure 0.9 or above. `sim.py --exp 8`.
Result: mean L3 pressure is 0.642 for the postman, 0.589 with tau frozen at 1, 0.326 for
the fixed priority rule and 0.380 for the bid-maximiser. The longest L3 gap is 53.2, 48.4,
23.0 and 33.9 ticks. The share of ticks in crisis is 0.16, 0.12, 0.00 and 0.00. The
postman neglects the slow drives about twice as long as the fixed rule and is the only
controller that lets a drive reach crisis.
Verdict: UNPROVEN, refuted on both measures. The fixed rule is fair to the slow drives
because an ignored drive's pressure keeps rising until it is the loudest. The postman's
values favour the fast drives it chose early, so its endorsement holds the slow ones down.
This removes the reading that P8 failed only because W favours the rule.

### 7.2 What a result in the toy buys

`sim.py` is the equations of section 6 with numbers in them, so a result in it is a
consistency check on the architecture and no more. What it can do is falsify. P1 to P6,
P8 and P9 each state a behaviour the equations are claimed to produce. If one fails, the
equations don't imply the behaviour attributed to them. P8 and P9 failing are the clearest case,
and they cost the architecture one of its claims. Catching that before building the larger
model is the reason the toy exists.

It can't support a claim about minds. P2 and P4 come with human analogues, and an analogy
argues only that the mechanism is the right kind of thing to explain the phenomenon. It
isn't evidence that it does. Moving from the toy to `model.py` means moving from a
consistency check to a system with a language model as the controller, and that is where
the instructive failures have happened so far. A base model can't follow the instruction
at all (Run 4). An uncensored model with no charter is a bid-maximiser with a rationale
(Run 2). And the values collapse unless the update is corrected (Runs 6 to 8).

## 8. Toy model

Draft 0.1 set the toy's question:

> A small agent with N drives of the L0-L2 kinds, a workspace with a capacity of k, and a
> learned postman policy. Question for the toy: does postman-mediated arbitration
> outperform a fixed priority rule under conflicting values? CPU-scale; the GPU is not
> needed unless a learned controller is trained at size.

### 8.1 The plan, as code

`toy/sim.py` is that agent: the equations of section 6 with numbers in them, no language
model and standard library only. It runs in a couple of seconds under `/usr/bin/python3`.
It exists alongside `model.py` because the language model makes everything slow and
ambiguous. A result in `model.py` is a fact about a checkpoint, and a result in `sim.py`
is a fact about the equations.

Run it:

    /usr/bin/python3 sim.py            # all eight experiments, about 3 s
    /usr/bin/python3 sim.py --exp 4    # one of 1..8
    /usr/bin/python3 sim.py --seed 7
    /usr/bin/python3 sim.py --check    # fails if a verdict in section 7 no longer holds

What it implements, in order:

1. Six drives, each with a layer, a growth rate g_i, a relief r_i, a baseline salience w_i
   and a noise sigma_i, held in the `DRIVES` list at the top of the file. Equations 1
   and 2.
2. One value vector v of length N, starting at 0.5 everywhere and projected onto the
   sphere of radius nu after every update. Equations 6 and 6b.
3. One scalar temperature tau, starting at 1 and moved by a finite-difference gradient of
   J(tau). Equation 7.
4. One self-model, an N by N matrix M and a bias m, that predicts the next tick's scores
   from the previous tick's broadcast and is trained online by gradient descent.
   Equation 8.
5. A per-tick loop in `Being.tick()`: accumulate pressure, draw bids, score, softmax, cut
   to capacity k, test ignition, report, draw the choice from a*, relieve, compute the
   outcome, update the values, project the norm, move the temperature, train the
   self-model, record.
6. Seven experiments, one per prediction from section 7 plus the comparison the draft
   asked for. Each prints a table and a one-line statement of what was predicted.

Every parameter sits in the `DEFAULTS` dict, one line each with its equation number, so
the hypothesis changes in one place. The two obvious extensions are adding a drive to
`DRIVES` (the load experiment already does this by slicing the list) and replacing the
linear self-model with a small network.

### 8.2 What it answered

`sim.py --exp 7` answers the draft's question. Draft 0.2 measured it with the choice taken
as the argmax, where the temperature did nothing, on one seed, as the mean over the last
200 of 400 ticks. That table is superseded and kept for the record:

| controller | mean wellbeing W | mean value entropy H | choice spread over the six drives |
|---|---|---|---|
| postman (learned values, learned temperature) | 0.462 | 1.513 | 64, 80, 38, 11, 5, 2 |
| fixed priority rule (loudest demand wins) | 0.694 | 1.520 | 43, 62, 43, 29, 14, 9 |
| bid-maximiser (lambda = 0) | 0.627 | 1.530 | 54, 65, 39, 25, 10, 7 |

Draft 0.3 measured it again with the choice drawn from a*, over seeds 11 to 20, and gives
each drive's share of the choices:

| controller | mean W (sd across seeds) | mean value entropy H | choice share over the six drives |
|---|---|---|---|
| postman (learned values, learned temperature) | 0.522 (0.009) | 1.482 | 0.25, 0.40, 0.20, 0.09, 0.04, 0.03 |
| postman, temperature frozen at 1 | 0.544 (0.010) | 1.468 | 0.26, 0.37, 0.20, 0.10, 0.04, 0.03 |
| fixed priority rule (loudest demand wins) | 0.694 (0.000) | 1.520 | 0.21, 0.31, 0.21, 0.14, 0.07, 0.04 |
| bid-maximiser (lambda = 0) | 0.660 (0.007) | 1.496 | 0.25, 0.29, 0.20, 0.14, 0.07, 0.04 |

The answer is no. The postman has lower wellbeing than the fixed priority rule, by 0.172
(0.232 in draft 0.2). It is no better on plurality either. Value entropy barely moves
between controllers (within 0.02 in draft 0.2, from 1.468 to 1.520 in draft 0.3), because
the norm projection in equation 6b holds the values plural and the controller plays no
part. The postman doesn't spread its
choices more evenly than the reflex, and both are dominated by the two fast drives.

The cause is structural. In equation 9 the postman's objective is to attend to what it
values, and it learns its values from the outcomes of attending. That is circular: the
being is trained to do what it wants, and it wants what it has done. Nothing in the
objective refers to its actual standing W. No gradient pushes it towards drives that are
unmet rather than merely valued, so it drifts towards whichever drive its value vector
happens to favour. The fixed priority rule ignores values entirely, and it keeps pressure
down better precisely because pressure is all it sees.

The fix is to make the postman's objective the being's own standing: maximise the
discounted sum of W, with the values as a prior on attention instead of the target. The
being would still be steered by what it values, so the architecture's claim survives, and
the circularity goes. That is the next build, and it changes one line of the objective
while leaving the architecture alone.

### 8.3 The second implementation

`toy/model.py` is the same architecture with a language model as the controller. The
values live in the model's own weights, read as P(drive | "I value") and updated by the
outcome loss. Its four mechanisms (inverse probability scaling, modular drives, the
value-norm pull and outcome-based training) are the ones the ablation tested. It needs
torch:

    python model.py --ticks 80
    python model.py --ticks 80 --no-norm

The split between the two files is deliberate. `sim.py` says whether the equations imply
the behaviour. `model.py` asks whether a real learned controller with a language model in
it behaves the same way, which is harder and noisier. The answers so far are in
RESULTS.md: a base model can't follow the instruction at all, an uncensored model with no
charter is a bid-maximiser with a rationale, and the values collapse unless the update is
corrected.

### 8.4 What remains

- Tie the postman's objective to W instead of v, per 8.2, and rerun the comparison.
- Couple the drives, so fear suppresses hunger and rest relieves fear. The toy's drives
  are independent, which is the largest simplification left in it.
- Replace the linear self-model with a trained head on the language model, and run P7.
- Make the pressure-based cost of exploring work, per the negative result in section 6.
- Test the workspace against external measures as well as internal ones: the Ignition
  Index (Rahbar 2026) and the causal protocol of He and Wu (2026), which ask whether the
  postman uses the broadcast or merely forwards it.

## 9. Where this stops

This is a functional architecture. It doesn't explain why any of it is *felt*, and it
shouldn't pretend to. The phenomenal question is left open on purpose, and the document
stays honest only as long as it stays open.

## 10. Open problems

- The homunculus regress, and whether a learned self-model fully closes it. Section 6
  argues that it moves the regress rather than closing it.
- Where values come from: are the L3 weights learned, innate, or both?
- Whether the layer boundaries are real or a convenience of the analysis.
- How to test integration without begging the question.
- As written, the postman's objective is circular (8.2). Nobody yet knows whether tying it
  to the being's standing closes the loop or only moves it, and the fix hasn't been run.
- Whether the cost of exploring can refer to the body's state instead of the score, per
  the negative result in section 6. The pressure form is the one with physiological
  meaning, and it is also the one whose sign can't be trusted.
- Whether the entropy floor should be a floor at all. With ||v|| pinned, geometry
  guarantees plurality, so the being can't lose it. A being that can't lose its plurality
  may not be the being the architecture set out to describe.
