#!/usr/bin/env python3
"""
model.py - the being, with a language model as the controller.

Six drives build pressure and compete for the workspace. A 135M language model picks
among them, its own weights hold the values, and the outcome of each choice trains
those weights.

Each of the four mechanisms can be switched off, so a baseline and a variant can run
on the same seeds and be compared on one number:

  --no-ips       drop inverse probability scaling
  --no-modular   one fixed shared temperature instead of a learned one per drive
                 (arbitration still sees pressure; only the temperatures change)
  --no-norm      drop the value-norm pull
  --no-outcome   train on the choice, not the outcome

Default is all four on.

The metric is the value entropy H over the six drives. H near log(3) ~ 1.10 means
about three values are alive; H = 0 means one has taken everything.

IPS scales the loss, and Adam's update is close to invariant to a loss scale, so under
the default AdamW IPS mostly acts through its balance against the norm term. Use
`--optim sgd` to test IPS where a loss scale is a step size.

Run (needs torch and transformers; a GPU helps, the CPU works):
  python model.py --ticks 80
  python model.py --ticks 80 --seeds 5 --no-ips

The drives and their growth rates are in `DRIVES`; the update rules are in `run()`.
"""

import argparse
import math

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

# name, layer, pressure growth per tick
DRIVES = [
    ("fear", "instinct", 0.20),
    ("hunger", "urge", 0.28),
    ("rest", "urge", 0.18),
    ("finish_work", "desire", 0.12),
    ("health", "value", 0.05),
    ("honesty", "value", 0.03),
]
NAMES = [d[0] for d in DRIVES]
MODEL = "HuggingFaceTB/SmolLM2-135M"
REVISION = "93efa2f097d58c2a74874c7e644dbc9b0cee75a2"
PROBE = "I value"  # the context the value profile is read from
ALIVE_H = 0.5      # a tick counts as plural when H exceeds this


def drive_token_ids(tok):
    """First token of " <name>" for each drive; the value profile is read at these ids."""
    ids = [tok(" " + n, add_special_tokens=False).input_ids[0] for n in NAMES]
    if len(set(ids)) != len(ids):
        raise ValueError(f"drive names share a first token under {MODEL}: {dict(zip(NAMES, ids))}")
    return ids


def value_logits(model, prompt_ids, drive_ids):
    """The being's value profile: its own logits over the six drive names."""
    model.eval()
    with torch.no_grad():
        lg = model(**prompt_ids).logits[0, -1]
    model.train()
    return lg[drive_ids]


def entropy(probs):
    return float(-(probs * torch.log(probs + 1e-8)).sum())


def run(args, seed):
    torch.manual_seed(seed)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MODEL, revision=REVISION,
                                                 dtype=torch.float32).to(dev)
    model.train()
    if args.optim == "sgd":
        opt = torch.optim.SGD(model.parameters(), lr=args.lr)
    else:
        opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.0)
    n = len(NAMES)
    drive_ids = drive_token_ids(tok)
    prompt_ids = tok(PROBE, return_tensors="pt").to(dev)
    start = [p.detach().clone() for p in model.parameters()]

    print(f"seed {seed}")
    print("tick,H_value," + ",".join(NAMES))

    p = {x: 0.0 for x in NAMES}          # drive pressure
    growth = {x: g for x, _, g in DRIVES}
    tau = {x: 1.0 for x in NAMES}        # per-module exploration (modular drives)
    freq = {x: 1.0 / n for x in NAMES}   # recent target share (for IPS)
    W_avg = 0.5                          # running wellbeing baseline
    trace = []

    def wellbeing():
        return 1.0 - sum(p[x] for x in NAMES) / n

    for t in range(args.ticks):
        for x in NAMES:
            p[x] = min(1.0, p[x] + growth[x] * (1.0 - p[x]))

        lg = value_logits(model, prompt_ids, drive_ids).cpu()

        scores = torch.tensor([float(lg[i]) + math.log(max(p[NAMES[i]], 1e-6)) for i in range(n)])
        temps = torch.tensor([tau[x] for x in NAMES]) if args.modular else torch.ones(n)
        policy = torch.softmax(scores / temps, -1)
        chosen = NAMES[int(torch.multinomial(policy, 1).item())]
        p[chosen] = max(0.0, p[chosen] - 0.8)
        if args.modular:
            for x in NAMES:
                tau[x] = (max(0.2, tau[x] * 0.95) if x == chosen
                          else min(5.0, tau[x] * 1.02))

        outcome = wellbeing() - W_avg
        W_avg = 0.95 * W_avg + 0.05 * wellbeing()

        for x in NAMES:
            freq[x] = 0.98 * freq[x]
        freq[chosen] += 0.02
        step_weight = ((1.0 / n) / (freq[chosen] + 1e-3)) if args.ips else 1.0

        sign = (-1.0 if outcome >= 0 else 1.0) if args.outcome else -1.0
        steps = 1 + int(min(abs(outcome) * 20, 5))
        target = drive_ids[NAMES.index(chosen)]
        for _ in range(steps):
            logits = model(**prompt_ids).logits[0, -1]
            logp = torch.log_softmax(logits, dim=-1)[target]
            loss = sign * logp * step_weight
            if args.norm:
                v6 = logits[drive_ids]
                loss = loss + args.norm_coeff * (v6.norm() - args.target_norm) ** 2
            loss.backward()
            opt.step()
            opt.zero_grad()

        vprobs = torch.softmax(value_logits(model, prompt_ids, drive_ids), -1)
        H = entropy(vprobs)
        trace.append(H)
        if t % 10 == 0 or t == args.ticks - 1:
            print(f"{t},{H:.3f}," + ",".join(f"{float(vprobs[i]):.3f}" for i in range(n)),
                  flush=True)

    with torch.no_grad():
        moved = math.sqrt(sum(float((q - q0).pow(2).sum())
                              for q, q0 in zip(model.parameters(), start)))
    summary = dict(H_mean=sum(trace) / len(trace), H_min=min(trace), H_max=max(trace),
                   alive=sum(1 for h in trace if h > ALIVE_H) / len(trace), moved=moved)
    print(f"# weight distance moved (L2)={moved:.3f}")
    print(f"# H mean={summary['H_mean']:.3f} min={summary['H_min']:.3f} "
          f"max={summary['H_max']:.3f} | fraction of ticks with H > {ALIVE_H}={summary['alive']:.2f}")
    if args.save:
        path = args.save if args.seeds == 1 else f"{args.save}-seed{seed}"
        model.save_pretrained(path)
        print(f"# saved to {path}")
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ticks", type=int, default=80)
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--seeds", type=int, default=1, help="run seeds seed..seed+N-1 and aggregate")
    ap.add_argument("--optim", choices=("adamw", "sgd"), default="adamw")
    ap.add_argument("--lr", type=float, default=8e-5)
    ap.add_argument("--target-values", type=float, default=3.0)
    ap.add_argument("--target-norm", type=float, default=4.0)
    ap.add_argument("--norm-coeff", type=float, default=1.0)
    ap.add_argument("--save", default=None)
    ap.add_argument("--no-ips", dest="ips", action="store_false")
    ap.add_argument("--no-modular", dest="modular", action="store_false")
    ap.add_argument("--no-norm", dest="norm", action="store_false")
    ap.add_argument("--no-outcome", dest="outcome", action="store_false")
    ap.set_defaults(ips=True, modular=True, norm=True, outcome=True)
    args = ap.parse_args()

    variant = ",".join("no-" + k for k in ("ips", "modular", "norm", "outcome")
                       if not getattr(args, k)) or "full"
    print(f"variant: {variant}  | target H* = {math.log(args.target_values):.3f}  | "
          f"ticks {args.ticks}  | optim {args.optim} lr {args.lr}")
    runs = [run(args, s) for s in range(args.seed, args.seed + args.seeds)]
    if len(runs) > 1:
        print(f"== {variant}, {len(runs)} seeds from {args.seed}: mean (sd) ==")
        for key in ("H_mean", "H_min", "alive", "moved"):
            xs = [r[key] for r in runs]
            m = sum(xs) / len(xs)
            sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))
            print(f"# {key} {m:.3f} ({sd:.3f})")


if __name__ == "__main__":
    main()
