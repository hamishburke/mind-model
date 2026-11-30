#!/usr/bin/env python3
"""
learned_exploration.py - the being learns how much to explore.

Same as weight_values.py, but exploration is not a fixed epsilon. It is a
temperature the being learns for itself, by the automatic-entropy method: the
temperature rises when its own value distribution is collapsing (entropy below the
target) and falls when it is already plural. So the being regulates its own
plurality, and its value weights are still trained from lived outcomes.

The target entropy is the being's constitution: it wants to keep about N values
alive. That is the smallest possible setting; the content is still grown from
experience.

Run with the comfy venv python (ROCm torch).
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
    ap.add_argument("--ticks", type=int, default=60)
    ap.add_argument("--lr", type=float, default=8e-5)
    ap.add_argument("--alpha-lr", type=float, default=0.02)
    ap.add_argument("--beta", type=float, default=1.0, help="cost of exploring (regret)")
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--target-values", type=float, default=3.0,
                    help="how many values the being wants to keep alive")
    ap.add_argument("--out", default="/mnt/storage/models/smollm2-135m-learned")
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
    print(f"target value entropy H* = {target_H:.3f}  (about {args.target_values} values alive)")
    print("tick,alpha,H_value,cost," + ",".join(NAMES))

    p = {n: 0.0 for n in NAMES}
    growth = {n: g for n, _, g in DRIVES}
    cost_avg = 0.0

    for t in range(args.ticks):
        for n in NAMES:
            p[n] = min(1.0, p[n] + growth[n] * (1.0 - p[n]))

        lg = logits_of(model, tok, dev)
        vprobs = torch.softmax(lg, dim=-1)          # the value profile, temp 1
        temp = log_alpha.exp().clamp(0.05, 10.0)
        policy = torch.softmax(lg / temp, dim=-1)   # sampling, temp = learned alpha
        chosen = NAMES[int(torch.multinomial(policy, 1).item())]

        loudest = max(NAMES, key=lambda n: p[n])
        relief = p[chosen]
        cost = max(0.0, p[loudest] - p[chosen]) / len(NAMES)  # regret of exploring
        cost_avg = 0.9 * cost_avg + 0.1 * cost
        steps = 1 + int(relief * 4)
        for _ in range(steps):
            b = tok(f"I value {chosen}.", return_tensors="pt").to(dev)
            out = model(**b, labels=b["input_ids"])
            out.loss.backward()
            opt.step()
            opt.zero_grad()
        p[chosen] = max(0.0, p[chosen] - 0.8)

        # learn the temperature: raise it when values collapse, lower it when plural,
        # and lower it when exploring is costing wellbeing
        H_value = entropy(vprobs)
        alpha_loss = log_alpha * ((H_value - target_H) + args.beta * cost_avg)
        alpha_opt.zero_grad()
        alpha_loss.backward()
        alpha_opt.step()

        if t % 10 == 0 or t == args.ticks - 1:
            print(f"{t},{float(log_alpha.exp()):.3f},{H_value:.3f},{cost_avg:.3f},"
                  + ",".join(f"{float(vprobs[i]):.3f}" for i in range(len(NAMES))),
                  flush=True)

    after = checksum()
    print(f"# weight-checksum delta={after - before:.4f}")
    print(f"# final alpha={float(log_alpha.exp()):.3f}")
    model.save_pretrained(args.out)
    print(f"# saved to {args.out}")


if __name__ == "__main__":
    main()
