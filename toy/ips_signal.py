#!/usr/bin/env python3
"""
ips_signal.py - the value update, corrected with inverse probability scaling.

Same full loop as outcome_signal.py, with one change taken from arXiv 2601.21669:
value collapse is a structural consequence of the expected-return objective, because
a value that is chosen more often contributes more gradient and so is amplified
further (a rich-get-richer loop). The fix is to scale each update by the inverse of
how often that value has recently been the target. Then reachability stops buying
preference: a popular value and a rare one compete only on outcome.

  step_weight(d) = (1/N) / (freq(d) + eps)

so an average-frequency value gets weight ~1, a dominant one gets a small update, and
a starved one gets a large one.

Everything else is the full architecture: drives, workspace, the model as controller,
values in the weights, learned exploration with a cost, outcome-based training.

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
    ap.add_argument("--out", default="/mnt/storage/models/smollm2-135m-ips")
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
    n = len(NAMES)

    def checksum():
        return torch.cat([p.detach().flatten() for p in model.parameters()]).sum().item()

    before = checksum()
    print(f"target value entropy H* = {target_H:.3f} | outcome-based + inverse prob scaling")
    print("tick,alpha,H_value,outcome," + ",".join(NAMES))

    p = {x: 0.0 for x in NAMES}
    growth = {x: g for x, _, g in DRIVES}
    cost_avg = 0.0
    W_avg = 0.5
    freq = {x: 1.0 / n for x in NAMES}  # recent share of targets, starts uniform

    def wellbeing():
        return 1.0 - sum(p[x] for x in NAMES) / n

    for t in range(args.ticks):
        for x in NAMES:
            p[x] = min(1.0, p[x] + growth[x] * (1.0 - p[x]))

        lg = logits_of(model, tok, dev)
        vprobs = torch.softmax(lg, dim=-1)
        temp = log_alpha.exp().clamp(0.05, 10.0)
        policy = torch.softmax(lg / temp, dim=-1)
        chosen = NAMES[int(torch.multinomial(policy, 1).item())]

        loudest = max(NAMES, key=lambda x: p[x])
        cost = max(0.0, p[loudest] - p[chosen]) / n
        cost_avg = 0.9 * cost_avg + 0.1 * cost
        p[chosen] = max(0.0, p[chosen] - 0.8)

        outcome = wellbeing() - W_avg
        W_avg = 0.95 * W_avg + 0.05 * wellbeing()

        # inverse probability scaling: reachability must not buy preference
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
            logp = torch.log_softmax(logits, dim=-1)[target_id]
            loss = sign * logp * step_weight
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
                  + ",".join(f"{float(vprobs[i]):.3f}" for i in range(n)),
                  flush=True)

    after = checksum()
    print(f"# weight-checksum delta={after - before:.4f}")
    print(f"# final alpha={float(log_alpha.exp()):.3f}")
    model.save_pretrained(args.out)
    print(f"# saved to {args.out}")


if __name__ == "__main__":
    main()
