# Sources

The research the model stands on, one note per paper. Each note gives the verified
citation, what the paper says, what this project takes from it, where that shows up in
the code or the paper, and what's still open. `classics.md` covers the established texts
in one file.

The list started as a single reading pass on 1 Dec 2026. Every citation was then checked
against its actual page, and the notes record what that found. Eight descriptions only
partly matched the paper, three titles or attributions were wrong, one citation pointed at
the wrong paper (Keramati, Dezfouli and Piray 2011, now Keramati and Gutkin), and one
quote attributed to Nietzsche couldn't be found anywhere and has been taken out.

## Status

- **Implemented**: in the code now.
- **Adapted**: the idea is in the code, changed from the paper's version.
- **Implemented in part**: a thinner version is in the code.
- **Not yet tested** / **Not yet used**: planned or useful, not built.
- **Open issue**: the paper points at a gap in the current design.
- **Background**: informs the thinking; nothing to build.
- **Unverified**: the source couldn't be confirmed. Don't cite it until it is.

## Index

### The workspace

| Source | Status |
|---|---|
| [A Case for AI Consciousness: Language Agents and Global Workspace Theory](workspace/goldstein-2024-language-agents-gwt.md) | Not yet used |
| [Design and evaluation of a global workspace agent embodied in a realistic multimodal environment](workspace/dossa-2024-gw-agent.md) | Open issue |
| [Verbalizable Representations Form a Global Workspace in Language Models](workspace/gurnee-2026-j-space.md) | Not yet used |
| [The Ignition Index: Measuring Global Workspace Dynamics in Language Models](workspace/rahbar-2026-ignition-index.md) | Not yet used |
| [Does the Workspace Do the Work? A Causal Protocol for Verifying Global-Workspace Computation in a Language Model](workspace/he-wu-2026-workspace-causal.md) | Not yet used |

### Drives and homeostasis

| Source | Status |
|---|---|
| [Having multiple selves helps learning agents explore and adapt in complex changing worlds](drives/dulberg-2023-multiple-selves.md) | Implemented in part |
| [Intrinsic Goals for Autonomous Agents: Model-Based Exploration in Virtual Zebrafish Predicts Ethological Behavior and Whole-Brain Dynamics](drives/keller-2025-zebrafish.md) | Background |
| [The Conditions of Physical Embodiment Enable Generalization and Care](drives/christov-moore-2025-embodiment-care.md) | Background |
| [Continuous Homeostatic Reinforcement Learning for Self-Regulated Autonomous Agents](drives/laurencon-2021-continuous-hrrl.md) | Background |
| [A Reinforcement Learning Theory for Homeostatic Regulation](drives/keramati-gutkin-homeostatic-rl.md) | Implemented |
| [Extending homeostasis to thought dynamics for a comprehensive explanation of mind-wandering](drives/shinagawa-2025-mind-wandering.md) | Not yet used |

### Value collapse

| Source | Status |
|---|---|
| [Expected Return Causes Outcome-Level Mode Collapse in Reinforcement Learning and How to Fix It with Inverse Probability Scaling](collapse/sinha-2026-ips.md) | Implemented |
| [A Comparative Theoretical Analysis of Entropy Control Methods in Reinforcement Learning](collapse/lei-2026-entropy-control.md) | Not yet used |
| [Reward Budgeting Reduces Premature Convergence in Reinforcement Learning for LLM Reasoning](collapse/jia-2026-reward-budgeting.md) | Not yet used |
| [Quantile Advantage Estimation: Stabilizing RLVR for LLM Reasoning](collapse/wu-2025-qae.md) | Not yet used |

### Learned exploration

| Source | Status |
|---|---|
| [Soft Actor-Critic Algorithms and Applications](exploration/haarnoja-2018-sac.md) | Adapted |
| [Meta-SAC: Auto-tune the Entropy Temperature of Soft Actor-Critic via Metagradient](exploration/wang-2020-meta-sac.md) | Not yet used |
| [Mind Your Entropy: From Maximum Entropy to Trajectory Entropy-Constrained RL](exploration/zhan-2025-tecrl.md) | Not yet used |

### Self-modifying weights

| Source | Status |
|---|---|
| [AutoHebb: Self-Modifying Neural Networks that Zero-Shot Infer and Continually Learn](plasticity/levine-2026-autohebb.md) | Background |
| [Meta-Reinforcement Learning with Self-Modifying Networks](plasticity/chalvidal-2022-metods.md) | Background |
| [Hebbian Attractor Networks for Robot Locomotion](plasticity/dittrich-2026-hebbian-attractors.md) | Adapted |
| [Self-Upgrading Embodied Agents](plasticity/fan-2026-self-upgrading.md) | Not yet used |

### Self-models

| Source | Status |
|---|---|
| [Unexpected Benefits of Self-Modeling in Neural Systems](self-models/premakumar-2024-self-modelling.md) | Not yet tested |
| [Testing Components of the Attention Schema Theory in Artificial Neural Networks](self-models/farrell-2024-ast-components.md) | Background |
| [Frontiers of Self-Attention and Artificial Consciousness](self-models/normandale-2026-self-attention.md) | Background |

### Nietzsche and Freud

| Source | Status |
|---|---|
| [Modelling the mind: Nietzsche's epistemic ends in his account of drive interaction](philosophy/tricks-2023-modelling-the-mind.md) | Background |
| [Nietzsche and Freud: The 'I' and its drives](philosophy/gardner-2015-nietzsche-freud.md) | Background |
| [Virtuous homunculi: Nietzsche on the order of drives (probable)](philosophy/riccardi-2018-virtuous-homunculi.md) | Unverified |
| [An economic model of the drives from Friston's free energy perspective](philosophy/sikora-2022-economic-drives.md) | Background |
| [Apocalypse Now!: From Freud, Through Lacan, to Stiegler's Psychoanalytic 'Survival Project'](philosophy/featherstone-2020-apocalypse-now.md) | Background |

## What to build next

The original reading pass ended with a priority list. Three of its items are now in the
code, and the ablation in `toy/ABLATION.md` tested how much each matters.

1. Inverse probability scaling in the value update ([sinha-2026-ips](collapse/sinha-2026-ips.md)).
   Built: equation 6 and `--no-ips`.
2. Modular drives ([dulberg-2023-multiple-selves](drives/dulberg-2023-multiple-selves.md)).
   Built in part: per-drive temperatures and `--no-modular`.
3. Normalising the value update ([dittrich-2026-hebbian-attractors](plasticity/dittrich-2026-hebbian-attractors.md)).
   Built as an L2 norm: equation 6b and `--no-norm`.
4. Let the being learn its own entropy target ([wang-2020-meta-sac](exploration/wang-2020-meta-sac.md)).
5. Guard entropy on both sides ([wu-2025-qae](collapse/wu-2025-qae.md)).
6. A self-model head that regularises, which is prediction P7
   ([premakumar-2024-self-modelling](self-models/premakumar-2024-self-modelling.md)).
7. Self-modification tested against the unchanged self ([fan-2026-self-upgrading](plasticity/fan-2026-self-upgrading.md)).
8. Measure the workspace in a real model ([gurnee-2026-j-space](workspace/gurnee-2026-j-space.md),
   [rahbar-2026-ignition-index](workspace/rahbar-2026-ignition-index.md),
   [he-wu-2026-workspace-causal](workspace/he-wu-2026-workspace-causal.md)). First the drives
   need to receive the broadcast ([dossa-2024-gw-agent](workspace/dossa-2024-gw-agent.md)).

## Adding a source

Make a file in the theme folder named `firstauthor-year-short-title.md`, copy the shape of
any existing note, and add a row to the index above. Read the paper's own page before
writing the citation or the summary, and say in the status table what you checked. If
you couldn't check it, mark it Unverified.
