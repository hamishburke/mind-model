# A layered architecture of consciousness: drives, the global intersection, and the postman

Draft 0.1 — 1 December 2026. Working document. Master's-paper level target.

Draft 0.2, 1 December 2026. Section 6 written out as equations with a symbol table,
section 7 filled with eight falsifiable predictions and their measured results, section 8
given as a runnable plan and answered, section 2 given author-year citations. The toy is
`toy/sim.py`, standard library, seven experiments, under a second to run. Nothing above
this line was rewritten.

## 0. Scope

This document proposes a functional architecture for consciousness: what the
system computes, how its parts interact, and what it would predict. It does not
claim to solve the phenomenal problem, and it says where it stops. The claim is
narrower and checkable: that attention, integration, control and self-modelling
can be built as a layered system of competing drives arbitrated by a learned
controller, and that this reproduces the functional profile people mean when they
say "conscious."

## 1. The problem

Two failures recur in models of mind.

The first is the homunculus: putting a little person inside to watch the show.
Dennett's Cartesian theatre critique names it. Any controller must itself be
explained, not assumed.

The second is flatness: treating cognition as one uniform process and losing the
felt structure of mind as a *contest* between wants of different kinds and
weights. The structure is not decoration; it is where the interesting dynamics
live.

The architecture below tries to avoid both: a controller that is itself a learned
model, sitting over a layered field of drives of different origins and time
horizons.

## 2. Grounding

The architecture is not new in its parts; it is a particular assembly of parts that
already have literatures. Each line names the source, the year, and the one thing this
document takes from it. The full list, with what to implement from each, is in
SOURCES.md.

### 2.1 The classical sources

- Global Workspace Theory (Baars 1988; Dehaene, Kerszberg and Changeux 1998; Dehaene
  and Changeux 2011): consciousness as a limited-capacity workspace where competing
  specialist processes broadcast. Taken: the workspace, the capacity limit, and
  ignition (equations 3 and 4).
- Attention Schema Theory (Graziano and Kastner 2011; Graziano and Webb 2014): the
  brain builds a simplified model of its own attention, and that model is what
  "awareness" refers to. Taken: the postman's self-model is literally an attention
  schema, built as a predictive head (equation 8).
- Predictive processing and active inference (Friston 2010; Clark 2013): the system
  minimises prediction error; perception and action are both inference. Taken: the
  outcome signal is a prediction error against the being's own running baseline
  (equation 5).
- Society of Mind (Minsky 1986): mind as a society of simple agents. Taken: the
  drives are separate modules, not one bid in one softmax.
- Multiple drafts, and pandemonium (Selfridge 1959; Dennett 1991): content is settled
  by competition, not read off a screen. Taken: the workspace has no observer; the
  winner is whatever wins.
- Somatic marker hypothesis (Damasio 1994): affect as a fast valuation signal in
  decision. Taken: each drive carries its own valuation, which is what the value layer
  is.
- Dual-process theory (Kahneman 2011): fast automatic against slow deliberate. Taken:
  the layer ordering, fast and hardwired at L0 to slow and constructed at L3.
- Homeostatic reinforcement learning (Keramati, Dezfouli and Piray 2011): reward from
  the deviation of internal state from setpoints. Taken: the pressure dynamics and the
  relief term (equation 1).
- Freud's structural model (Freud 1923): the crude ancestor of layered drives plus a
  mediating controller; named for lineage, not adopted as theory.
- Nietzsche's drive psychology (Nietzsche 1886, Beyond Good and Evil §12): the soul as
  "a society constructed out of drives and affects". Taken: drives as the primary
  explanatory items, and the self as a simplification rather than an owner. The
  vocabulary the model and the philosophy share is in PHILOSOPHY.md.

### 2.2 The computational sources, with authors

- Goldstein and Kirk-Giannini (2024), arXiv:2410.11407. A language agent with a central
  workspace and broadcast is, on GWT, a candidate conscious system; they give four GWT
  conditions to test ours against.
- Gurnee et al. (2026), arXiv:2607.15495. A "J-space" in language models: a small
  privileged set of representations, reportable and broadcast, carrying tens of
  concepts. A method to measure a workspace in a real model.
- Rahbar (2026), arXiv:2608.05160. The Ignition Index: a scalar for all-or-none
  ignition fitted to probe-accuracy curves. A way to test equation 4 against a model.
- Wu (2026), arXiv:2611.26018. A causal protocol separating relaying a broadcast
  message from recombining it, which is the test for whether the postman uses the
  workspace or merely forwards.
- Dulberg, Dubey, Berwian and Cohen (2023), PNAS 120(28), e2221180120. Modular agents
  with one subagent per need beat a monolithic scalar-reward agent, and exploration
  emerges from the modules. The argument for modular drives.
- Sinha, Elango and Liu (2026), arXiv:2601.21669. Outcome-level mode collapse is a
  structural consequence of the expected-return objective, independent of exploration,
  entropy regularisation or the optimiser; the fix is inverse probability scaling.
  Taken directly into equation 6, and it is the explanation of the collapse recorded as
  Runs 6 to 8 in RESULTS.md.
- Premakumar, Vaiana, Pop, Rosenblatt, Schwerz de Lucena, Ziman and Graziano (2024),
  arXiv:2407.10188. Training a network to predict its own internal states makes it
  simpler and more parameter-efficient. Taken: the self-model head should reduce the
  being's complexity, which is prediction P7 below.
- Haarnoja et al. (2018), arXiv:1812.05905. Automatic temperature tuning against an
  entropy target, with the loss J(alpha) = E[-alpha (log pi + H*)]. The ancestor of
  equation 7.
- Cowan (2001): the capacity of the workspace is small, near four, not one and not
  many. Taken: the capacity constant k in equation 4.

## 3. The layers

Working from fast and hardwired to slow and constructed:

- **L0 Instincts.** Fixed action tendencies: avoidance, approach, threat
  response, homeostasis. Hardwired, fast, low-dimensional. They do not learn.
- **L1 Urges.** Affective impulses: hunger, desire, fear, curiosity. Drive-
  specific, fast, modulated by internal state. They learn only their triggers.
- **L2 Desires.** Learned goals and preferences, shaped by reward history. They
  are what "I want" usually refers to. Slow to form, can conflict with each other.
- **L3 Values.** Stable evaluative priors: what matters across contexts. They set
  the weights the other layers are judged against, and change slowest of all.
- **L4 The postman (controller).** A learned policy that reads the workspace and
  allocates attention and action. Not a homunculus: it is itself a model, trained
  on the consequences of its choices.
- **L5 Metacognition.** The postman's model of the postman: a self-model built the
  same way the attention schema is, from the inside.

## 4. The intersection (global workspace)

The workspace is the moment where the layers' signals meet. Each active drive
emits a bid: a scalar urgency, a content vector, and a time horizon. Bids compete
for a limited channel. What wins is broadcast, becomes globally available, and is
what the system is "conscious of" at that instant.

Two properties matter. Ignition: above a threshold the winner recruits the whole
workspace and the state becomes stable and reportable. And capacity: only a few
items can hold the floor at once, which is why consciousness feels serial on top
of parallel machinery.

## 5. The postman

The postman does three jobs:

1. Arbitration. It does not originate drives; it selects among them. It can
   suppress, defer, or amplify.
2. Sequencing. It orders actions across time, holding a deferred drive while a
   higher-priority one acts.
3. Self-modelling. It maintains a running model of its own attentional state,
   which is what makes the system able to say what it is attending to, and to be
   wrong about it in the specific ways people are wrong about themselves.

The regress is cut by making the postman a *product* of the workspace rather than
an external observer: it is trained on the workspace's own history, so it is
inside the system it arbitrates. There is no ghost; there is a learned model that
happens to model the thing it is part of.

## 6. Formal sketch

Draft 0.1 carried this sketch, kept verbatim below because the equations are meant to
be checked against it, not to replace it:

> Each drive `i` at time `t` has state `s_i`, a bid `b_i = f(s_i, context)`, and a
> value weight `v_i`. Attention `a = softmax(b / tau)` with precision `tau`. The
> postman is a policy `pi(a | workspace)` trained to maximise long-horizon value under
> the L3 weights, with a self-model head predicting its own `a`. Ignition is a threshold
> nonlinearity on the winning bid.

Written out below. Time is discrete, t = 0, 1, 2, ..., and there are N drives indexed by
i. A run of the whole system is `toy/sim.py`; every equation here has a line in that file,
and where the code carries a comment it uses the same equation number as the heading.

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

Pressure grows logistically toward a ceiling of 1 and is relieved when the drive is
acted on. The term (1 - p) is what stops an unmet drive running to infinity: it grows
fastest when it is nearly satisfied and slows as it saturates, so a drive that has been
ignored for a long time is loud but not unbounded. This is the homeostatic-drive form of
Keramati, Dezfouli and Piray (2011), with a demand that accumulates rather than an error
against a setpoint. g_i is the only place the layer is written into the dynamics: L0
instincts accumulate fastest (0.20 for fear in the toy), L3 values slowest (0.03 for
honesty), which is what makes values slow-moving by construction rather than by
assertion.

### (2) Bid

    b_i(t) = w_i + kappa log( max(p_i(t), p_floor) ) + eta_i(t),    eta_i ~ Normal(0, sigma_i^2)

The bid is what the drive demands. It is deliberately separate from v_i, which is what
the system endorses: the architecture's whole point is that demand and endorsement can
disagree. The log converts pressure into urgency with diminishing returns, so a drive at
0.9 is louder than one at 0.5 without being twice as loud, and it keeps the scale of the
score roughly comparable across drives of very different growth rates. p_floor = 0.02
keeps a satisfied drive silent rather than infinitely silent; without a floor the log
diverges as p goes to zero, and the self-model in equation 8 becomes numerically
unlearnable because its regression target takes values near minus fourteen. This was
found by running it. w_i is the drive's fixed voice, the part of its urgency that does
not depend on state, and sigma_i is its noise.

### (3) Scores and attention

    z_i(t) = b_i(t) + lambda v_i(t)
    a(t)   = softmax( z(t) / tau(t) )

The score is demand plus endorsement. lambda is the coupling between what the being
values and what it attends to, and it is the parameter that makes the difference between
a reflex and a controller: lambda = 0 is a pure bid-maximiser, which is what the
uncensored language model in Run 4 turned out to be, picking the loudest drive every
tick with a fluent rationale attached. tau is the workspace precision. tau going to zero
is winner-take-all, which is Run 1's fixed reflex; tau going to infinity is
undifferentiated. tau is not a hyperparameter here, it is learned in equation 7.

### (4) Capacity and ignition

    a*_i(t) = a_i(t) 1[i in top-k(a)] / sum_j a_j 1[j in top-k(a)]          (capacity)
    I(t)    = 1[ z^(1)(t) >= theta_I  and  z^(1)(t) - z^(2)(t) >= delta ]   (ignition)

where z^(1) and z^(2) are the largest and second largest scores. The capacity cut is why
the workspace is serial on top of parallel machinery: only k items are broadcast, so
whatever is not in the top k does not reach the modules that would use it. k = 3 in the
toy; Cowan (2001) puts the human figure near four. Ignition requires both an absolute
level and a margin over the runner-up, and the second condition is the substantive one:
a high score that is closely contested is not a settled content, and the system should
be slow and unreliable there. That is what prediction P3 and P4 test, and it is why the
margin, not the level, is the variable the toy measures.

### (5) Outcome

    W(t)    = 1 - (1/N) sum_i p_i(t)
    u(t)    = W(t) - Wbar(t),      Wbar(t+1) = (1 - alpha) Wbar(t) + alpha W(t)

W is the being's standing: one minus the mean unmet demand, so 1 is fully satisfied. u is
the deviation from the being's own recent average rather than the level itself. This
matters: a being that is always comfortable would learn nothing from comfort if the
signal were W, and a being in a bad state would learn nothing from improvement. It is
the reward-prediction-error form (Schultz 1997; Daw, Niv and Dayan 2005) with the being's
own homeostatic standing as the reward, which is the bridge to the active-inference
reading in section 2.

### (6) Value update

    phi(t)   = softmax( v(t) )
    f_i(t+1) = (1 - gamma_f) f_i(t) + gamma_f 1[c(t) = i]
    s(t)     = (1/N) / ( f_{c(t)}(t) + epsilon )
    v_i(t+1) = v_i(t) + beta_v u(t) s(t) ( 1[i = c(t)] - phi_i(t) )

The bracket is the policy gradient of log phi for the chosen drive, so the update raises
the value weight of the chosen drive when the outcome beat the baseline and lowers it
when it did not. Values therefore have a genealogy: they are traceable to lived
consequence, not installed. The s(t) factor is the correction from Sinha, Elango and Liu
(2026). Their result is that the expected-return objective multiplies each outcome by how
often it occurs, so outcomes that are merely reachable get reinforced for being reachable,
the probability ratio between outcomes diverges exponentially, and the policy collapses
onto a subset regardless of how much exploration is added. Dividing by the recent choice
share removes the multiplier and provably gives a reward-proportional fixed point. Runs 6
to 8 in RESULTS.md are that collapse and its repair, found empirically before the paper
was found.

### (6b) The norm, and the floor it puts under plurality

    ||v(t)|| = nu                                (projection)
    v <- v - mu (||v|| - nu) v / ||v||           (soft pull, the alternative)

Softmax is invariant to adding a constant to v but not to scaling it, so the norm of v
alone bounds how concentrated the value profile can be. Maximising phi_1 subject to
||v|| = nu by Lagrange multipliers gives v_1 = a and v_j = b for j > 1 with

    a = nu sqrt((N-1)/N),   b = -nu / sqrt(N(N-1))

one coordinate up and the rest equally down, which spreads the distribution as far as the
norm allows. The entropy there is the floor:

    H_min(nu, N) = -[ p log p + (N-1) q log q ],   p = e^a/(e^a + (N-1)e^b),  q = (1-p)/(N-1)

For N = 6: H_min is 1.766 at nu = 0.5, 1.668 at nu = 1, 1.230 at nu = 2 and 0.318 at
nu = 4. So the norm pull is not a regulariser in the ordinary sense. It is a floor under
value plurality, and it is why the ablation in toy/ABLATION.md found weight normalisation
to be the load-bearing mechanism and the other three to be insurance. Prediction P5 tests
this directly, and the first version of this document stated the floor wrongly (at a
vertex of the sphere) until the numeric check in `sim.py --exp 5` beat it.

### (7) Temperature

    J(tau) = H(a(tau)) - c * sum_i a_i(tau) ( z^(1) - z_i )
    tau(t+1) = tau(t) + beta_tau dJ/dtau

Plurality is worth something and acting against the best-scoring drive costs something.
Both terms rise with tau, the first because a flatter policy is higher-entropy and the
second because a flatter policy puts more mass on drives further below the top, so the
optimum is interior. Expanding to second order in 1/tau gives

    dJ/dtau = Var(z)/tau^2 ( 1/tau - c ),   so the fixed point is   tau* = 1/c

The workspace sharpens in proportion to the cost of exploring. With c = 0 the objective
is pure entropy, the optimum is at tau going to infinity, and the temperature runs away;
that is the failure recorded as Run 7, where alpha climbed 0.98 to 3.19 and never came
back. The same expansion says the closed form should hold only while 1/tau is small, so
it should hold for c >= 1 and fail for small c; P6 measures both halves of that claim.

One negative result belongs here rather than in a footnote. If the cost term is instead
defined against pressure, as sum_i a_i ( max_j p_j - p_i ), its sign depends on the
covariance between score and pressure, and in the runs that covariance is negative: the
drives with high value weights are the ones that get chosen and therefore relieved. The
cost term then raises the temperature instead of bounding it. Measured, with the
pressure form, the settled temperature is 2.46, 2.79 and 3.71 for c = 0.2, 2 and 10, that
is, increasing in the cost of exploring, which is backwards. The score-gap form is used
because its sign does not depend on that covariance. The pressure form is the more
interesting one physiologically, since it references the body's state, and making it work
is an open problem.

### (8) Self-model

    x(t)      = a*(t)                                  (the broadcast, and nothing else)
    zhat(t+1) = M x(t) + m
    m(t+1)    = softmax( zhat(t+1) / tau(t) )
    M <- M - beta_m ( zhat(t+1) - z(t+1) ) x(t)^T
    e(t+1)    = (1/2) sum_i | m_i(t+1) - a*_i(t+1) |

The self-model reads only what the workspace broadcast, not the drives themselves. That
is what makes it a model of attention rather than a copy of the input, and it is the
Attention Schema Theory claim (Graziano and Kastner 2011; Graziano and Webb 2014) in
code. Its error is the total-variation distance between what the being says it is
attending to and what it is attending to, which is the quantity a person's misreport of
their own attention would correspond to. The homunculus regress is cut here and nowhere
else: M is a function of the workspace, the workspace is a function of the drives, and
the drives are the system. Nothing stands outside and observes. The regress is not
removed, it is relocated: the question becomes why a system that models its own attention
should be said to be aware rather than merely to compute, and section 9 leaves that
where it is.

### (9) The postman

    pi_theta(a | w) = softmax( ( b + lambda v ) / tau ),    theta = (lambda, tau, M, m)
    J(theta) = E[ sum_t gamma^t sum_i v_i(t) a_i(t) ]

The postman originates nothing. It sets how sharply to arbitrate (tau), how much weight
values carry against demands (lambda), and how to model itself (M, m), and it is trained
to make the being attend to what it values over a horizon gamma. What the two
implementations actually do is narrower than this. In `sim.py`, tau is learned by equation
7 and M is trained on the self-model loss, but lambda is a fixed gain of 0.8 and J itself
is never optimised, so the postman is not trained against its own stated objective. In
`model.py` the three roles are played by a language model's parameters, read at the probe
"I value" and updated by the outcome loss. Neither implementation closes the loop from J
back to the policy, and 8.2 shows what that costs.

## 7. Testable predictions

Draft 0.1 listed four candidates, kept verbatim below. They are written out as P1 to P6,
each with the measurement that would settle it and the result where `toy/sim.py` has been
run. The verdicts are three-valued: PROVEN, PARTIAL, UNPROVEN. A run in the toy is not
evidence about minds, and section 7.2 says exactly what it is evidence about.

> Candidates: that suppressing a drive raises its bid over time (rebound); that the
> self-model diverges from behaviour under load (people misreport their own attention);
> that value conflicts slow arbitration in a measurable way; that ignition threshold
> predicts reportability.

### 7.1 The predictions

**P1. Rebound.** Suppressing a drive raises its pressure above the control, raises its
score at the moment of release, and it takes the floor sooner after release.
Measurement: two beings on the same seed, one with drive `honesty` suppressed for 100
ticks and then released. Compare pressure at release, mean score over the 50 ticks after
release, and wins in the remaining 100 ticks. `sim.py --exp 1`.
Result: pressure at release 0.416 control against 0.945 suppressed; mean score after
release -0.891 against -0.376; wins 3 against 1, which is too few to read. The pressure
and score halves hold by a wide margin; the win-rate half is unresolved at this length
and should not be claimed either way.
Verdict: PARTIAL.
Human analogue: the rebound of a suppressed drive is the shape of ironic process theory
(Wegner 1994) and of reactance, with the difference that those are cognitive and this one
is a pressure integral. The honest reading is that the toy supports the integral, not the
psychology.

**P2. Self-model error under load.** The error of the self-model rises with the number of
drives and with the noise on the bids.
Measurement: mean total-variation error over the last 200 of 400 ticks, for N = 2, 3, 6
and bid noise 0.05, 0.5, 1.0, 2.0. `sim.py --exp 2`.
Result: error rises with N, from 0.033 at N = 2 through 0.236 at N = 3 to 0.388 at N = 6,
and rises with noise at N = 2 (0.033 to 0.094) and at N = 6 (0.388 to 0.427) but is flat
at N = 3 (0.236 to 0.229, which is inside the noise of the estimate).
Verdict: PARTIAL. The load effect is strong and the noise effect is weak, and the
prediction as written overstates the second.
Human analogue: people misreport their own attention under load, which is the shape of
change blindness (Simons and Chabris 1999) and of confabulated reasons (Nisbett and
Wilson 1977). The toy gives a mechanism for the misreport, not a claim about people.

**P3. Arbitration latency.** The time to settle on a content rises as the top-two margin
falls, and is longest when the margin is zero.
Measurement: a leaky evidence accumulator with two alternatives, drift plus and minus
g/2, noise sigma = 0.05, leak 0.02 and threshold 0.4; mean samples to decide over 4000
trials at each margin. `sim.py --exp 3`.
Result: mean samples 51.2, 24.1, 9.6, 4.9, 2.6, 1.5 and 1.0 for margins 0.00, 0.02, 0.05,
0.10, 0.20, 0.40 and 0.80. Monotone decreasing, with a factor of fifty across the range.
Verdict: PROVEN, in the model.
Human analogue: the response-time cost of conflict is the conflict-monitoring account
(Botvinick et al. 2001), and the qualitative shape is that of the drift-diffusion model
(Ratcliff 1978). Falsifier: a non-monotone relation, or a decision time that fails to
rise as the margin goes to zero.

**P4. Ignition predicts reportability.** The self-model's report about its own content is
accurate when the workspace ignites and inaccurate when it does not.
Measurement: 4 drives, capacity 2, 3000 ticks; accuracy of the self-model's argmax
against the actual argmax, binned by the margin. `sim.py --exp 4`.
Result: accuracy 0.43 in the margin bin [0.00, 0.10) rising to 0.78 in [1.00, 10.00),
with no reversal; ignited ticks 0.72 against unignited 0.55; overall 0.64 against a chance
rate of 0.25.
Verdict: PROVEN, in the model.
Human analogue: ignition and reportability are coupled in the global neuronal workspace
account (Dehaene and Changeux 2011; Sergent, Baillet and Dehaene 2005). Falsifier:
accuracy flat in the margin, or unignited ticks reported as accurately as ignited ones.

**P5. The entropy floor.** With ||v|| held at nu the value entropy never falls below
H_min(nu, N); without the norm it falls to zero.
Measurement: 20000 random directions on the sphere of radius nu against the closed form;
then the minimum entropy over 300 ticks at nu = 0.5, 1, 2 and 4, with the norm pinned and
free. `sim.py --exp 5`.
Result: the closed form is never beaten by random search (1.2297 against 1.2464 at
nu = 2), so the floor is the true minimum rather than a bound. With the norm pinned, the
minimum entropy is 1.7659, 1.6738, 1.2302 and 0.3509 against floors of 1.7657, 1.6683,
1.2297 and 0.3184, that is, above the floor and within 0.03 of it at every nu. With the
norm free the minimum entropy is 0.0000 and ||v|| runs to 8.49.
Verdict: PROVEN, in the model. This one is theorem-shaped rather than empirical: it is
proved for the projection and confirmed numerically for both forms.
Falsifier: any nu at which the pinned minimum entropy falls below H_min(nu, N).

**P6. The temperature.** The settled temperature is the reciprocal of the cost of
exploring, tau* = 1/c, and only while 1/tau is small.
Measurement: settled tau over the last 100 of 400 ticks, for c from 0.1 to 10.
`sim.py --exp 6`.
Result: the ratio of settled tau to 1/c is 1.00, 1.00, 1.00 and 1.07 at c = 1, 2, 5 and
10, and 0.84, 0.42 and 0.22 at c = 0.5, 0.2 and 0.1. The expansion's own validity
condition predicts exactly that pattern, so the two halves agree: the closed form holds
where it should and fails where it should.
Verdict: PROVEN for c >= 1, UNPROVEN below it, which is what the derivation claims.

**P7. The self-model regularises.** Adding the self-model head reduces the being's
effective complexity, as it does in Premakumar et al. (2024).
Measurement: the real log canonical threshold of the controller's weights with and
without the self-model loss, which is the measure that paper uses. Not yet run: it needs
the language model in `model.py` rather than the linear map in `sim.py`, since a 6 by 6
matrix has no interesting complexity to reduce.
Verdict: not yet run.

**P8. The postman beats a fixed priority rule.** Postman-mediated arbitration produces
higher wellbeing than a fixed priority rule under conflicting values. This is the draft
0.1 question for the toy, stated here as a prediction so that it can fail, and it did.
Measurement: mean wellbeing over the last 200 of 400 ticks for the postman, a fixed
priority rule that always takes the highest-pressure drive, and a bid-maximiser with
lambda = 0, same drives and same seed. `sim.py --exp 7`.
Result: mean W is 0.462 for the postman, 0.694 for the fixed priority rule and 0.627 for
the bid-maximiser. The postman is worse by 0.232, and its advantage on plurality is zero:
the value entropy is 1.513, 1.520 and 1.530 respectively, so the norm projection and not
the controller is what holds the values plural.
Verdict: UNPROVEN, in the direction of being refuted. The cause is diagnosed in 8.2: the
postman's objective is circular, since it is trained to attend to what it values while its
values are learned from what it attends to, and nothing in the objective refers to the
being's actual standing.

### 7.2 What a result in the toy buys

`sim.py` is the equations of section 6 with numbers in them, so a result in it is a
consistency check on the architecture and nothing more. What it can do is falsify: each of
P1 to P6 and P8 states a behaviour the equations are claimed to produce, and any of them
failing would mean the equations do not imply the behaviour attributed to them. P8 failing
is the clearest case, and it cost the architecture one of its claims. That is the whole
value of building the toy before building the larger model.

What it cannot do is support a claim about minds. P2 and P4 in particular have human
analogues attached, and the analogy is an argument that the mechanism is the right kind
of thing to explain the phenomenon, not evidence that it does. The step from the toy to
the model in `model.py` is the step from a consistency check to a system with a language
model in the controller's place, and that step is where the interesting failures have
been so far: a base model cannot follow the instruction at all (Run 4), an uncensored
model with no charter is a bid-maximiser with a rationale (Run 2), and the values
collapse unless the update is corrected (Runs 6 to 8).

## 8. Toy model

Draft 0.1 set the toy's question, kept verbatim:

> A small agent with N drives of the L0-L2 kinds, a workspace with a capacity of k, and a
> learned postman policy. Question for the toy: does postman-mediated arbitration
> outperform a fixed priority rule under conflicting values? CPU-scale; the GPU is not
> needed unless a learned controller is trained at size.

### 8.1 The plan, as code

`toy/sim.py` is that agent. It is the equations of section 6 with numbers in them, no
language model, standard library only, and it runs in under a second under
`/usr/bin/python3`. The reason for a second implementation alongside `model.py` is that
the language model makes everything expensive and ambiguous: a result in `model.py` is a
fact about a checkpoint, and a result in `sim.py` is a fact about the equations.

Run it:

    /usr/bin/python3 sim.py            # all seven experiments, about 0.7 s
    /usr/bin/python3 sim.py --exp 4    # one of 1..7
    /usr/bin/python3 sim.py --ticks 2000 --seed 7

The plan it implements, in order:

1. Six drives, each with a layer, a growth rate g_i, a relief r_i, a baseline salience w_i
   and a noise sigma_i, held in the `DRIVES` list at the top of the file. Equation 1 and 2.
2. One value vector v of length N, initialised at 0.5 everywhere, projected onto the
   sphere of radius nu after every update. Equations 6 and 6b.
3. One scalar temperature tau, initialised at 1, moved by a finite-difference gradient of
   J(tau). Equation 7.
4. One self-model: an N by N matrix M and a bias m, predicting the next tick's scores from
   the previous tick's broadcast, trained online by gradient descent. Equation 8.
5. A per-tick loop in `Being.tick()`: accumulate pressure, draw bids, score, softmax,
   cut to capacity k, test ignition, report, choose, relieve, compute the outcome, update
   the values, project the norm, move the temperature, train the self-model, record.
6. Seven experiments, each one prediction from section 7 plus the comparison the draft
   asked for, each printing a table and a one-line statement of what was predicted.

Every parameter is in the `DEFAULTS` dict, one line each with the equation it belongs to,
so the hypothesis is changed in one place. To extend it, the two natural moves are to add
a drive to `DRIVES` (which the load experiment already does by slicing the list) and to
replace the linear self-model with a small network.

### 8.2 What it answered

The draft's question, answered by `sim.py --exp 7`, three controllers on the same drives
and the same seed, mean over the last 200 of 400 ticks:

| controller | mean wellbeing W | mean value entropy H | choice spread over the six drives |
|---|---|---|---|
| postman (learned values, learned temperature) | 0.462 | 1.513 | 64, 80, 38, 11, 5, 2 |
| fixed priority rule (loudest demand wins) | 0.694 | 1.520 | 43, 62, 43, 29, 14, 9 |
| bid-maximiser (lambda = 0) | 0.627 | 1.530 | 54, 65, 39, 25, 10, 7 |

The answer is no. The postman is worse on wellbeing than the fixed priority rule, by 0.232,
and it is not better on plurality either: the value entropy is within 0.02 across all
three controllers, because what holds the values plural is the norm projection in equation
6b, not the controller at all. The postman also does not spread its choices more evenly
than the reflex; both are dominated by the two fast drives.

The reason is structural, and it is the most useful thing the toy produced. The postman's
objective in equation 9 is to attend to what it values, and the values are learned from the
outcomes of attending. That is circular: the being is trained to do what it wants, and it
wants what it has done. Nothing in the objective refers to the being's actual standing W,
so there is no gradient pushing it toward drives that are unmet rather than merely valued,
and it drifts toward whichever drive its value vector happens to favour. The fixed priority
rule, which is blind to values, is better at keeping pressure down precisely because
pressure is all it sees.

The fix is to make the postman's objective the being's own standing rather than its values:
maximise the discounted sum of W, with the values as a prior on attention rather than as
the target. That keeps the architecture's claim intact, that the being is steered by what it
values rather than by a filter, while removing the circularity. It is the next build, and
it is a change to one line of the objective rather than to the architecture.

### 8.3 The second implementation

`toy/model.py` is the same architecture with a language model in the controller's place.
The values live in the model's own weights, read as P(drive | "I value"), updated by the
outcome loss; the four mechanisms of that file (inverse probability scaling, modular
drives, the value-norm pull, outcome-based training) are the ones the ablation found
load-bearing or not. It needs the ROCm venv:

    /home/hamishburke/comfy/venv/bin/python model.py --ticks 80
    /home/hamishburke/comfy/venv/bin/python model.py --ticks 80 --no-norm

The division of labour between the two files is deliberate. `sim.py` says whether the
equations imply the behaviour. `model.py` says whether a real learned controller with a
language model in it behaves the same way, which is a harder and noisier question, and the
answers so far are in RESULTS.md: a base model cannot follow the instruction at all, an
uncensored model with no charter is a bid-maximiser with a rationale, and the values
collapse unless the update is corrected.

### 8.4 What remains

- Tie the postman's objective to W instead of to v, per 8.2, and re-run the comparison.
- Couple the drives: fear should suppress hunger, rest should relieve fear. The toy's
  drives are independent, which is the largest simplification left in it.
- Replace the linear self-model with a trained head on the language model, and run P7.
- Make the pressure-based cost of exploring work, per the negative result in section 6.
- Test the workspace against the external measures rather than internal ones: the Ignition
  Index (Rahbar 2026) and the causal protocol of Wu (2026), which ask whether the postman
  uses the broadcast or merely forwards it.

## 9. Where this stops

It is a functional architecture. It does not explain why any of it is *felt*, and
it should not pretend to. The phenomenal question is left open on purpose, and the
document's honesty depends on keeping it that way.

## 10. Open problems

- Homunculus regress, and whether "learned self-model" fully closes it. Section 6 says it
  relocates rather than closes it.
- The origin of values: are L3 weights learned, innate, or both?
- Whether the layer boundaries are real or analytic conveniences.
- How to test integration without begging the question.
- The postman's objective is circular as written, per 8.2. Whether tying it to the being's
  standing closes the loop or only moves it is not yet known, and the fix has not been run.
- Whether the cost of exploring can be made to reference the body's state rather than the
  score, per the negative result in section 6. The pressure form is the one that means
  something physiologically and the one whose sign cannot be trusted.
- Whether the entropy floor should be a floor. With ||v|| pinned, plurality is guaranteed
  by geometry, which means the being cannot lose it, and a being that cannot lose its
  plurality is not obviously the same being the architecture set out to describe.
