#!/usr/bin/env python3
"""
model.py - the being. One file, one experiment.

The model idea in one place. A set of drives build pressure and compete for a
workspace; a small language model is the controller, and its own weights hold the
values; a training signal grows those values from lived outcomes.

Four mechanisms, each switchable, so you can run the baseline and a variant on the
same seed and read the answer off one number:

  --no-ips       drop inverse probability scaling   (the values collapse)
  --no-modular   one shared exploration temperature (starved drives starve)
  --no-norm      drop the value-norm pull           (the profile saturates)
  --no-outcome   train on the choice, not the outcome

Default is all four on: the current best, which holds the values plural.

The metric is the value entropy H over the six drives. H near log(3) ~ 1.10 means
about three values are alive; H = 0 means one has taken everything; H above the
target and steady is character.

Run (ROCm torch lives in the ComfyUI venv):
  /home/hamishburke/comfy/venv/bin/python model.py --ticks 80
  /home/hamishburke/comfy/venv/bin/python model.py --ticks 80 --no-ips

Change the hypothesis in `run()`: the drives and their growth rates, the target
plurality, and the four switches above.
"""

import argparse
import math

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

# --- the being's drives: name, layer, how fast the pressure builds -------------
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
PROBE = "I value"  # the context the value profile is read from


def value_logits(model, tok, dev):
    """The being's value profile: its own logits over the six drive names."""
    model.eval()
    ids = tok(PROBE, return_tensors="pt").to(dev)
    with torch.no_grad():
        lg = model(**ids).logits[0, -1]
    idx = [tok(" " + n, add_special_tokens=False).input_ids[0] for n in NAMES]
    out = lg[idx]
    model.train()
    return out


def entropy(probs):
    return float(-(probs * torch.log(probs + 1e-8)).sum())


def run(args):
    torch.manual_seed(args.seed)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(MODEL)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32).to(dev)
    model.train()
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr)
    n = len(NAMES)
    target_H = math.log(args.target_values)
    first_tok = {x: tok(" " + x, add_special_tokens=False).input_ids[0] for x in NAMES}

    def checksum():
        return torch.cat([p.detach().flatten() for p in model.parameters()]).sum().item()

    before = checksum()
    variant = ",".join(k for k in ("ips", "modular", "norm", "outcome")
                       if not getattr(args, k)) or "full"
    print(f"variant: {variant}  | target H* = {target_H:.3f}  | ticks {args.ticks} "
          f"seed {args.seed}")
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

        lg = value_logits(model, tok, dev)
        vprobs = torch.softmax(lg, dim=-1)

        # --- arbitration ---------------------------------------------------
        if args.modular:
            scores = torch.tensor(
                [float(lg[i]) + math.log(max(p[NAMES[i]], 1e-6)) for i in range(n)]
            )
            policy = torch.softmax(scores / torch.tensor([tau[x] for x in NAMES]), -1)
        else:
            policy = torch.softmax(lg, -1)  # one shared temperature, no modules
        chosen = NAMES[int(torch.multinomial(policy, 1).item())]
        p[chosen] = max(0.0, p[chosen] - 0.8)
        if args.modular:
            for x in NAMES:
                tau[x] = (max(0.2, tau[x] * 0.95) if x == chosen
                          else min(5.0, tau[x] * 1.02))

        # --- outcome -------------------------------------------------------
        outcome = wellbeing() - W_avg
        W_avg = 0.95 * W_avg + 0.05 * wellbeing()

        # --- inverse probability scaling ----------------------------------
        for x in NAMES:
            freq[x] = 0.98 * freq[x]
        freq[chosen] += 0.02
        step_weight = ((1.0 / n) / (freq[chosen] + 1e-3)) if args.ips else 1.0

        # --- value update --------------------------------------------------
        prompt_ids = tok(PROBE, return_tensors="pt").to(dev)
        sign = (-1.0 if outcome >= 0 else 1.0) if args.outcome else -1.0
        steps = 1 + int(min(abs(outcome) * 20, 5))
        for _ in range(steps):
            logits = model(**prompt_ids).logits[0, -1]
            logp = torch.log_softmax(logits, dim=-1)[first_tok[chosen]]
            loss = sign * logp * step_weight
            if args.norm:
                v6 = logits[[first_tok[x] for x in NAMES]]
                loss = loss + args.norm_coeff * (v6.norm() - args.target_norm) ** 2
            loss.backward()
            opt.step()
            opt.zero_grad()

        H = entropy(vprobs)
        trace.append(H)
        if t % 10 == 0 or t == args.ticks - 1:
            print(f"{t},{H:.3f}," + ",".join(f"{float(vprobs[i]):.3f}" for i in range(n)),
                  flush=True)

    after = checksum()
    alive = sum(1 for h in trace if h > 0.5) / len(trace)
    print(f"# weight-checksum delta={after - before:.1f}")
    print(f"# H mean={sum(trace)/len(trace):.3f} min={min(trace):.3f} "
          f"max={max(trace):.3f} | fraction of ticks with >1 value alive={alive:.2f}")
    if args.save:
        model.save_pretrained(args.save)
        print(f"# saved to {args.save}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ticks", type=int, default=80)
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--lr", type=float, default=8e-5)
    ap.add_argument("--target-values", type=float, default=3.0)
    ap.add_argument("--target-norm", type=float, default=4.0)
    ap.add_argument("--norm-coeff", type=float, default=1.0)
    ap.add_argument("--save", default=None)
    # the four switches; each turns a mechanism OFF for the variant run
    ap.add_argument("--no-ips", dest="ips", action="store_false")
    ap.add_argument("--no-modular", dest="modular", action="store_false")
    ap.add_argument("--no-norm", dest="norm", action="store_false")
    ap.add_argument("--no-outcome", dest="outcome", action="store_false")
    ap.set_defaults(ips=True, modular=True, norm=True, outcome=True)
    run(ap.parse_args())


if __name__ == "__main__":
    main()
