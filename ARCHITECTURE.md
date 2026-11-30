# A layered architecture of consciousness: drives, the global intersection, and the postman

Draft 0.1 — 1 December 2026. Working document. Master's-paper level target.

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

- Global Workspace Theory (Baars 1988; Dehaene and Changeux) — consciousness as a
  limited-capacity workspace where competing specialist processes broadcast.
- Attention Schema Theory (Graziano 2013) — the brain builds a simplified model of
  its own attention; that model is what "awareness" refers to.
- Predictive processing and active inference (Friston; Clark 2013) — the system
  minimises prediction error; perception and action are both inference.
- Society of Mind (Minsky 1986) — mind as a society of simple agents.
- Multiple drafts and pandemonium (Dennett 1991) — content is settled by
  competition, not read off a screen.
- Somatic marker hypothesis (Damasio 1994) — affect as a fast valuation signal in
  decision.
- Dual-process theory (Kahneman 2011) — fast automatic vs slow deliberate.
- Freud's structural model (id/ego/superego) — the crude ancestor of the layered
  drives plus a mediating controller; named for lineage, not adopted as theory.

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

Placeholder — to be made precise in the next pass. Each drive `i` at time `t` has
state `s_i`, a bid `b_i = f(s_i, context)`, and a value weight `v_i`. Attention
`a = softmax(b / tau)` with precision `tau`. The postman is a policy
`pi(a | workspace)` trained to maximise long-horizon value under the L3 weights,
with a self-model head predicting its own `a`. Ignition is a threshold nonlinearity
on the winning bid. Equations to be written out and justified.

## 7. Testable predictions

Placeholder. Candidates: that suppressing a drive raises its bid over time
(rebound); that the self-model diverges from behaviour under load (people misreport
their own attention); that value conflicts slow arbitration in a measurable way;
that ignition threshold predicts reportability.

## 8. Toy model

Placeholder. A small agent with N drives of the L0–L2 kinds, a workspace with a
capacity of k, and a learned postman policy. Question for the toy: does
postman-mediated arbitration outperform a fixed priority rule under conflicting
values? CPU-scale; the GPU is not needed unless a learned controller is trained at
size.

## 9. Where this stops

It is a functional architecture. It does not explain why any of it is *felt*, and
it should not pretend to. The phenomenal question is left open on purpose, and the
document's honesty depends on keeping it that way.

## 10. Open problems

- Homunculus regress, and whether "learned self-model" fully closes it.
- The origin of values: are L3 weights learned, innate, or both?
- Whether the layer boundaries are real or analytic conveniences.
- How to test integration without begging the question.
