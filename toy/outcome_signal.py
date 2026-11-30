#!/usr/bin/env python3
"""
outcome_signal.py - the being learns its values from outcomes, not from choices.

The full architecture in one loop:
  - drives build pressure and bid for the workspace
  - the being chooses by sampling its own value distribution (in the weights)
  - the exploration temperature is learned, and exploring carries a cost
  - the training signal is the OUTCOME, not the choice:
        the being compares its wellbeing now to a running average, and
        if the outcome was good it reinforces the value it acted on,
        if the outcome was bad it trains against it ("I do not value X.")
    So it is never reinforced merely for choosing something. It is reinforced for
    what the choice did to it.

Everything is in the weights of a small model (SmolLM2-135M), on the ROCm GPU.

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
    ap.add_argument("--alpha-lr", type=float, default=0.02)
    ap.add_argument("--beta", type=float, default=6.0)
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--target-values", type=float, default=3.0)
    ap.add_argument("--out", default="/mnt/storage/models/smollm2-135m-outcome")
    args = ap.parse_args()

    torch.manual_seed(args.seed)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(MODEL)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32).to(dev)
    model.train()
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr)
    log_alpha = torch.tensor(math.log(1.0), requires_grad=True, device=dev)
    alpha_opt = torch.optim.Adam([log_alpha], lr=args.alpha_lr)
    target_H = math.log(args.target_values)

    def checksum():
        return torch.cat([p.detach().flatten() for p in model.parameters()]).sum().item()

    before = checksum()
    print(f"target value entropy H* = {target_H:.3f} | outcome-based training")
    print("tick,alpha,H_value,outcome," + ",".join(NAMES))

    p = {n: 0.0 for n in NAMES}
    growth = {n: g for n, _, g in DRIVES}
    cost_avg = 0.0
    W_avg = 0.5

    def wellbeing():
        return 1.0 - sum(p[n] for n in NAMES) / len(NAMES)

    for t in range(args.ticks):
        for n in NAMES:
            p[n] = min(1.0, p[n] + growth[n] * (1.0 - p[n]))

        lg = logits_of(model, tok, dev)
        vprobs = torch.softmax(lg, dim=-1)
        temp = log_alpha.exp().clamp(0.05, 10.0)
        policy = torch.softmax(lg / temp, dim=-1)
        chosen = NAMES[int(torch.multinomial(policy, 1).item())]

        loudest = max(NAMES, key=lambda n: p[n])
        cost = max(0.0, p[loudest] - p[chosen]) / len(NAMES)
        cost_avg = 0.9 * cost_avg + 0.1 * cost

        p[chosen] = max(0.0, p[chosen] - 0.8)

        # the outcome: how this action left the whole being, against a running average
        outcome = wellbeing() - W_avg
        W_avg = 0.95 * W_avg + 0.05 * wellbeing()

        # train on the outcome, not the choice, in the SAME context the probe reads.
        # positive outcome: raise P(chosen | "I value"); negative: lower it.
        prompt_ids = tok(PROBE, return_tensors="pt").to(dev)
        target_id = tok(" " + chosen, add_special_tokens=False).input_ids[0]
        sign = -1.0 if outcome >= 0 else 1.0
        steps = 1 + int(min(abs(outcome) * 20, 5))
        for _ in range(steps):
            logits = model(**prompt_ids).logits[0, -1]
            logp = torch.log_softmax(logits, dim=-1)[target_id]
            loss = sign * logp
            loss.backward()
            opt.step()
            opt.zero_grad()

        H_value = entropy(vprobs)
        alpha_loss = log_alpha * ((H_value - target_H) + args.beta * cost_avg)
        alpha_opt.zero_grad()
        alpha_loss.backward()
        alpha_opt.step()

        if t % 10 == 0 or t == args.ticks - 1:
            print(f"{t},{float(log_alpha.exp()):.3f},{H_value:.3f},{outcome:+.3f},"
                  + ",".join(f"{float(vprobs[i]):.3f}" for i in range(len(NAMES))),
                  flush=True)

    after = checksum()
    print(f"# weight-checksum delta={after - before:.4f}")
    print(f"# final alpha={float(log_alpha.exp()):.3f}")
    model.save_pretrained(args.out)
    print(f"# saved to {args.out}")


if __name__ == "__main__":
    main()
