#!/usr/bin/env python3
"""
weight_values.py - the values live in the weights, and they move.

The being is a small causal LM (SmolLM2-135M). Its values are not a table. They are
the model's own parameters. The loop is closed:

  1. read the being's value profile: P(drive | "I value") over the six drive names
  2. it chooses a drive by sampling that distribution (its weights choose)
  3. it acts, and the relief the drive gave is the outcome
  4. it is trained on "I value <that drive>." weighted by the relief
  5. the weights move, so the value profile moves, so the next choice moves

Nothing is installed from outside. The drives that dominate the being's experience
become the drives it values, and that shift is in the parameters. The probe prints
the value profile over time.

Run with the comfy venv python (ROCm torch):
  /home/hamishburke/comfy/venv/bin/python weight_values.py --ticks 60
"""

import argparse
import random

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


def probe(model, tok, dev):
    model.eval()
    ids = tok(PROBE, return_tensors="pt").to(dev)
    with torch.no_grad():
        logits = model(**ids).logits[0, -1]
    first = {n: tok(" " + n, add_special_tokens=False).input_ids[0] for n in NAMES}
    sub = logits[[first[n] for n in NAMES]]
    probs = torch.softmax(sub, dim=-1)
    model.train()
    return {n: float(probs[i]) for i, n in enumerate(NAMES)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ticks", type=int, default=60)
    ap.add_argument("--lr", type=float, default=8e-5)
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--exploration", type=float, default=0.3)
    ap.add_argument("--out", default="/mnt/storage/models/smollm2-135m-valued")
    args = ap.parse_args()

    torch.manual_seed(args.seed)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(MODEL)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32).to(dev)
    model.train()
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr)

    def checksum():
        return torch.cat([p.detach().flatten() for p in model.parameters()]).sum().item()

    before = checksum()
    v0 = probe(model, tok, dev)
    print("value profile before:", {k: round(v, 3) for k, v in v0.items()})
    print("tick," + ",".join(NAMES))

    p = {n: 0.0 for n in NAMES}
    growth = {n: g for n, _, g in DRIVES}

    for t in range(args.ticks):
        for n in NAMES:
            p[n] = min(1.0, p[n] + growth[n] * (1.0 - p[n]))

        dist = probe(model, tok, dev)  # the weights choose
        names = list(dist.keys())
        weights = torch.tensor([dist[n] for n in names])
        if random.random() < args.exploration:
            chosen = random.choice(names)
        else:
            chosen = names[int(torch.multinomial(weights, 1).item())]

        relief = p[chosen]  # how much acting on it helped
        steps = 1 + int(relief * 4)
        for _ in range(steps):
            b = tok(f"I value {chosen}.", return_tensors="pt").to(dev)
            out = model(**b, labels=b["input_ids"])
            out.loss.backward()
            opt.step()
            opt.zero_grad()
        p[chosen] = max(0.0, p[chosen] - 0.8)

        if t % 10 == 0 or t == args.ticks - 1:
            pr = probe(model, tok, dev)
            print(f"{t}," + ",".join(f"{pr[n]:.3f}" for n in NAMES), flush=True)

    after = checksum()
    v1 = probe(model, tok, dev)
    print("value profile after: ", {k: round(v, 3) for k, v in v1.items()})
    print(f"# weight-checksum delta={after - before:.4f}")
    model.save_pretrained(args.out)
    print(f"# saved to {args.out}")


if __name__ == "__main__":
    main()
