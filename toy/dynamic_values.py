#!/usr/bin/env python3
"""
dynamic_values.py - values that are learned, not set.

Same layered architecture, but the value weights are not constants. They start
equal and update from the being's own lived outcomes: a drive gains value when
choosing it produces a real improvement for the whole system, and loses value when
it does not. Nothing is installed from outside. The value shares are renormalised
each tick, so value is a contest and one drive's gain is another's loss.

Whether the values settle, oscillate, or lock in is an emergent property, not a
setting. Exploration is the only thing that keeps them from locking.

Standard library only. Prints value shares over time as CSV.
"""

import argparse
import random


class Drive:
    def __init__(self, name, layer, growth, pressure=0.0):
        self.name = name
        self.layer = layer
        self.growth = growth
        self.pressure = pressure

    def tick(self):
        self.pressure = min(1.0, self.pressure + self.growth * (1.0 - self.pressure))

    def satisfy(self, amount=0.8):
        self.pressure = max(0.0, self.pressure - amount)


def scenario():
    return [
        Drive("fear", "instinct", 0.20),
        Drive("hunger", "urge", 0.28),
        Drive("rest", "urge", 0.18),
        Drive("finish_work", "desire", 0.12),
        Drive("health", "value", 0.05),
        Drive("honesty", "value", 0.03),
    ]


def run(ticks, seed, lr, exploration):
    random.seed(seed)
    drives = scenario()
    names = [d.name for d in drives]
    v = {n: 1.0 for n in names}  # equal start: nothing is set
    n = len(drives)
    rows = []

    for t in range(ticks):
        for d in drives:
            d.tick()
        bids = {d.name: d.pressure * v[d.name] for d in drives}

        if random.random() < exploration:
            chosen = random.choice(drives)
        else:
            chosen = max(drives, key=lambda d: bids[d.name])

        # the improvement this action actually produced, for the whole system
        before = 1.0 - sum(d.pressure for d in drives) / n
        chosen.satisfy()
        after = 1.0 - sum(d.pressure for d in drives) / n
        reward = after - before

        # the chosen drive earns, everyone else slowly loses (renormalised below)
        v[chosen.name] += lr * reward * n
        total = sum(v.values())
        v = {k: max(0.02, x / total * n) for k, x in v.items()}

        if t % 10 == 0:
            rows.append([t] + [round(v[k], 3) for k in names])

    print("tick," + ",".join(names))
    for r in rows:
        print(",".join(str(x) for x in r))

    final = {k: round(v[k], 3) for k in names}
    spread = max(final.values()) - min(final.values())
    print(f"# final={final} spread={spread:.3f}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ticks", type=int, default=300)
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--lr", type=float, default=0.08)
    ap.add_argument("--exploration", type=float, default=0.1)
    args = ap.parse_args()
    run(args.ticks, args.seed, args.lr, args.exploration)


if __name__ == "__main__":
    main()
