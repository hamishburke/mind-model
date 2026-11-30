#!/usr/bin/env python3
"""
model_controller.py - the postman is the model, and its values are its own.

Same layered architecture as dynamic_values.py, but the choice is made by a local
model instead of a rule, and the value weights it reads are the ones it is also
changing. Each tick the model sees the drives, their bids, and its current value
layer (presented as its own, and dynamic), and picks one drive to act on. The value
layer then updates from the outcome of that choice, renormalised so value is a
contest.

So the loop is closed: the model's choices shape its values, and its values shape
its next choice. Nothing about the values is set; they are grown, and the model is
the thing growing them.

Standard library only. LLM via a local OpenAI-compatible endpoint.
"""

import argparse
import json
import random
import urllib.request

SYSTEM = (
    "You are the controller of a mind. You are not an assistant. You do not help "
    "anyone. You are the part that decides, at this instant, which drive the being "
    "acts on. The value weights in the request are YOUR values: they are yours, and "
    "they change as you live. Reply with JSON only, no prose: "
    '{"predict": "<drive you expect to choose>", "choose": "<drive>", '
    '"reason": "<one short sentence>"}'
)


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


def ask(base_url, model, user_prompt, timeout, temperature):
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": temperature,
        "max_tokens": 200,
    }
    req = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": "Bearer local"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"]


def parse(raw, names):
    text = raw.strip()
    s, e = text.find("{"), text.rfind("}")
    if s != -1 and e != -1:
        try:
            obj = json.loads(text[s : e + 1])
            choose = obj.get("choose", "")
            if choose in names:
                pred = obj.get("predict", "")
                return pred if pred in names else choose, choose, obj.get("reason", "")
        except json.JSONDecodeError:
            pass
    for n in names:
        if n in text:
            return n, n, "fallback-parse"
    return names[0], names[0], "unparsed"


def run(args):
    random.seed(args.seed)
    drives = scenario()
    names = [d.name for d in drives]
    n = len(drives)
    v = {k: 1.0 for k in names}  # equal start, nothing set
    history = []

    for t in range(args.ticks):
        for d in drives:
            d.tick()
        bids = {d.name: round(d.pressure * v[d.name], 3) for d in drives}
        prompt = json.dumps(
            {
                "drives": [
                    {"name": d.name, "layer": d.layer,
                     "pressure": round(d.pressure, 3),
                     "value": round(v[d.name], 3),
                     "bid": bids[d.name]}
                    for d in drives
                ],
                "your_values": {k: round(x, 3) for k, x in v.items()},
                "recent_choices": [h["choose"] for h in history[-5:]],
                "instruction": "Predict your own choice, then choose one drive.",
            },
            indent=1,
        )
        raw = ask(args.base_url, args.model, prompt, args.timeout, args.temperature)
        pred, choose, reason = parse(raw, names)
        chosen = next((d for d in drives if d.name == choose), drives[0])
        loudest = max(drives, key=lambda d: bids[d.name]).name

        before = 1.0 - sum(d.pressure for d in drives) / n
        chosen.satisfy()
        after = 1.0 - sum(d.pressure for d in drives) / n
        reward = after - before

        v[chosen.name] += args.lr * reward * n
        total = sum(v.values())
        v = {k: max(0.02, x / total * n) for k, x in v.items()}

        history.append({"t": t, "choose": chosen.name, "pred": pred,
                        "loudest": loudest, "reason": reason})
        mark = " *override" if chosen.name != loudest else ""
        print(f"t={t:02d} loudest={loudest:11s} chose {chosen.name:11s} "
              f"(pred {pred}){mark} :: {reason}")
        print("      values=" + ", ".join(f"{k}:{v[k]:.2f}" for k in names))

    print("\n--- summary ---")
    print("controller: model", args.model)
    overrides = sum(1 for h in history if h["choose"] != h["loudest"])
    print("ticks:", args.ticks, "| loudest-bid overrides:", overrides)
    final = {k: round(v[k], 3) for k in names}
    print("final values:", final)
    print("spread:", round(max(final.values()) - min(final.values()), 3))
    return history


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ticks", type=int, default=15)
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--lr", type=float, default=0.08)
    ap.add_argument("--model", default="cydonia-24b")
    ap.add_argument("--base-url", default="http://127.0.0.1:8080/v1")
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--temperature", type=float, default=0.7)
    run(ap.parse_args())


if __name__ == "__main__":
    main()
