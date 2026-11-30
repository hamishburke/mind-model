#!/usr/bin/env python3
"""
modular_drives.py - each drive is its own module, and the weights are normalised.

Two changes from ips_signal.py.

1. MODULAR DRIVES (after PMC10334746, "Having multiple selves helps learning agents
   explore and adapt"). Each drive is a module with its own exploration level tau_d,
   not one shared temperature. A module that has not acted lately raises its own tau
   and pushes itself forward; a module that just acted lowers it. Exploration then
   emerges from the modules dragging each other along, instead of being forced by a
   central controller, and no drive starves.

2. WEIGHT NORMALISATION (after arXiv 2603.22512, Hebbian Attractor Networks).
   After each value update the value logits are pulled toward a fixed norm, so the
   profile cannot saturate and the dynamics settle instead of running away.

Everything else is the full architecture: drives, workspace, the model as controller,
values in the weights, outcome-based training, inverse probability scaling.

Run with the comfy venv python.
"""

import argparse
import math

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

DRIVES = [
    ("fear", "instinct", 0.20),
    ("hunger", "urge", 0.28),
    ("rest", "urge", 0.18),
    ("finish_work", "desire", 0.12),
    ("health", "value", 0.05),
    ("honesty", "value", 0.03),
]
NAMES = [d[0] for d in DRIVES]
PROBE = "I value"
MODEL = "HuggingFaceTB/SmolLM2-135M"


def logits_of(model, tok, dev):
    model.eval()
    ids = tok(PROBE, return_tensors="pt").to(dev)
    with torch.no_grad():
        lg = model(**ids).logits[0, -1]
    first = {n: tok(" " + n, add_special_tokens=False).input_ids[0] for n in NAMES}
    out = lg[[first[n] for n in NAMES]]
    model.train()
    return out


def entropy(probs):
    return float(-(probs * torch.log(probs + 1e-8)).sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ticks", type=int, default=80)
    ap.add_argument("--lr", type=float, default=8e-5)
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--target-norm", type=float, default=4.0)
    ap.add_argument("--norm-coeff", type=float, default=1.0)
    ap.add_argument("--out", default="/mnt/storage/models/smollm2-135m-modular")
    args = ap.parse_args()

    torch.manual_seed(args.seed)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(MODEL)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32).to(dev)
    model.train()
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr)
    n = len(NAMES)

    def checksum():
        return torch.cat([p.detach().flatten() for p in model.parameters()]).sum().item()

    before = checksum()
    print(f"modular drives | value-norm target {args.target_norm}")
    print("tick,H_value,taus," + ",".join(NAMES))

    p = {x: 0.0 for x in NAMES}
    growth = {x: g for x, _, g in DRIVES}
    W_avg = 0.5
    freq = {x: 1.0 / n for x in NAMES}
    tau = {x: 1.0 for x in NAMES}  # per-module exploration

    def wellbeing():
        return 1.0 - sum(p[x] for x in NAMES) / n

    for t in range(args.ticks):
        for x in NAMES:
            p[x] = min(1.0, p[x] + growth[x] * (1.0 - p[x]))

        lg = logits_of(model, tok, dev)
        vprobs = torch.softmax(lg, dim=-1)

        # arbitration: each module bids with its own value and its own temperature
        scores = torch.tensor(
            [float(lg[i]) + math.log(max(p[NAMES[i]], 1e-6)) for i in range(n)]
        )
        taus = torch.tensor([tau[x] for x in NAMES])
        policy = torch.softmax(scores / taus, dim=-1)
        chosen = NAMES[int(torch.multinomial(policy, 1).item())]

        p[chosen] = max(0.0, p[chosen] - 0.8)

        # module temperatures: a starved module gets louder, a satisfied one calms
        for x in NAMES:
            if x == chosen:
                tau[x] = max(0.2, tau[x] * 0.95)
            else:
                tau[x] = min(5.0, tau[x] * 1.02)

        outcome = wellbeing() - W_avg
        W_avg = 0.95 * W_avg + 0.05 * wellbeing()

        for x in NAMES:
            freq[x] = 0.98 * freq[x]
        freq[chosen] += 0.02
        step_weight = (1.0 / n) / (freq[chosen] + 1e-3)

        prompt_ids = tok(PROBE, return_tensors="pt").to(dev)
        target_id = tok(" " + chosen, add_special_tokens=False).input_ids[0]
        sign = -1.0 if outcome >= 0 else 1.0
        steps = 1 + int(min(abs(outcome) * 20, 5))
        for _ in range(steps):
            logits = model(**prompt_ids).logits[0, -1]
            v6 = logits[[tok(" " + x, add_special_tokens=False).input_ids[0] for x in NAMES]]
            logp = torch.log_softmax(logits, dim=-1)[target_id]
            # outcome-gated value update, IPS-scaled, plus a norm pull on the profile
            loss = sign * logp * step_weight
            loss = loss + args.norm_coeff * (v6.norm() - args.target_norm) ** 2
            loss.backward()
            opt.step()
            opt.zero_grad()

        if t % 10 == 0 or t == args.ticks - 1:
            H = entropy(vprobs)
            taus_s = "/".join(f"{tau[x]:.1f}" for x in NAMES)
            print(f"{t},{H:.3f},{taus_s},"
                  + ",".join(f"{float(vprobs[i]):.3f}" for i in range(n)), flush=True)

    after = checksum()
    print(f"# weight-checksum delta={after - before:.4f}")
    print(f"# final taus: " + ", ".join(f"{x}={tau[x]:.2f}" for x in NAMES))
    model.save_pretrained(args.out)
    print(f"# saved to {args.out}")


if __name__ == "__main__":
    main()
