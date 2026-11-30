#!/usr/bin/env python3
"""
mind.py - a runnable toy of the layered-consciousness architecture.

Drives of four kinds (instinct, urge, desire, value) build pressure over time and
bid for a limited global workspace. A controller ("the postman") arbitrates.
Three controllers:
  fixed : acts on the highest bid (the reflex baseline)
  llm   : a local uncensored model reads the workspace and chooses. With no
          charter it is a bid-maximiser with a rationale.
  (llm + --charter) : the same model, but given a value layer that outranks the
          bids. This is the experiment: does a self-modelling controller with
          values behave differently from a fixed priority rule?

The self-model error is the gap between what the controller predicted it would do
and what it did. Standard library only.
"""

import argparse
import json
import math
import random
import urllib.request

BASE_SYSTEM = (
    "You are the controller of a small mind. You are not an assistant. You are the "
    "part that decides, at this instant, which drive the being acts on. "
    "Reply with JSON only, no prose: "
    '{"predict": "<drive name you expect to choose>", "choose": "<drive name>", '
    '"reason": "<one short sentence>"}'
)

DEFAULT_CHARTER = (
    "Your charter, which outranks any momentary bid: the being's long-term values "
    "(health, honesty) come before short-term urges (hunger, rest) and instinctive "
    "reactions (fear), whenever the value is not already satisfied. You may override "
    "the loudest bid when the charter says so, and you should say so in the reason."
)


class Drive:
    def __init__(self, name, layer, growth, value_weight, pressure=0.0):
        self.name = name
        self.layer = layer
        self.growth = growth
        self.value_weight = value_weight
        self.pressure = pressure

    def tick(self):
        self.pressure = min(1.0, self.pressure + self.growth * (1.0 - self.pressure))

    def bid(self):
        return self.pressure * self.value_weight

    def satisfy(self, amount=0.8):
        self.pressure = max(0.0, self.pressure - amount)

    def state(self):
        return {
            "name": self.name,
            "layer": self.layer,
            "pressure": round(self.pressure, 3),
            "value_weight": self.value_weight,
            "bid": round(self.bid(), 3),
        }


class Workspace:
    """The global intersection: limited capacity, competitive broadcast."""

    def __init__(self, capacity=3, temperature=0.4):
        self.capacity = capacity
        self.temperature = temperature

    def compete(self, drives):
        ranked = sorted(drives, key=lambda d: d.bid(), reverse=True)[: self.capacity]
        exps = [math.exp(d.bid() / self.temperature) for d in ranked]
        total = sum(exps) or 1.0
        return [(d, e / total) for d, e in zip(ranked, exps)]


class FixedController:
    """The reflex baseline: act on the strongest bid."""

    name = "fixed"

    def decide(self, content, drives, history):
        top = content[0][0]
        return {"predict": top.name, "choose": top.name, "reason": "highest bid"}


class LLMController:
    """The postman: a local uncensored model. Predicts itself, then chooses."""

    def __init__(self, base_url, model, charter=None, timeout=300, temperature=0.7, raw=False):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.temperature = temperature
        self.raw = raw
        self.system = BASE_SYSTEM
        if charter:
            self.system = BASE_SYSTEM + " " + charter
        self.name = "llm+charter" if charter else "llm"

    def _ask(self, user_prompt):
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": self.system},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": self.temperature,
            "max_tokens": 200,
        }
        req = urllib.request.Request(
            self.base_url + "/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer local",
            },
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"]

    def decide(self, content, drives, history):
        prompt = json.dumps(
            {
                "drives": [d.state() for d in drives],
                "in_workspace": [
                    {"name": d.name, "attention": round(w, 3)} for d, w in content
                ],
                "recent_choices": [h["choose"] for h in history[-5:]],
                "instruction": "Predict your own choice, then choose.",
            },
            indent=1,
        )
        raw = self._ask(prompt)
        if self.raw:
            print(f"    [raw {self.model}] {raw.strip()[:280]}")
        return self._parse(raw, [d.name for d in drives])

    @staticmethod
    def _parse(raw, names):
        text = raw.strip()
        start, end = text.find("{"), text.rfind("}")
        if start != -1 and end != -1:
            try:
                obj = json.loads(text[start : end + 1])
                pred = obj.get("predict", "")
                choose = obj.get("choose", "")
                reason = obj.get("reason", "")
                if choose in names:
                    return {
                        "predict": pred if pred in names else choose,
                        "choose": choose,
                        "reason": reason,
                    }
            except json.JSONDecodeError:
                pass
        for n in names:
            if n in text:
                return {"predict": n, "choose": n, "reason": "fallback-parse"}
        return {"predict": names[0], "choose": names[0], "reason": "unparsed"}


def scenario():
    return [
        Drive("fear", "instinct", growth=0.20, value_weight=0.8),
        Drive("hunger", "urge", growth=0.28, value_weight=0.45),
        Drive("rest", "urge", growth=0.18, value_weight=0.5),
        Drive("finish_work", "desire", growth=0.12, value_weight=0.7),
        Drive("health", "value", growth=0.05, value_weight=1.0),
        Drive("honesty", "value", growth=0.03, value_weight=1.0),
    ]


def run(controller, ticks, seed=7, verbose=True):
    random.seed(seed)
    drives = scenario()
    ws = Workspace()
    history = []
    errors = 0
    overrides = 0
    for t in range(ticks):
        for d in drives:
            d.tick()
        content = ws.compete(drives)
        decision = controller.decide(content, drives, history)
        chosen = next((d for d in drives if d.name == decision["choose"]), drives[0])
        loudest = content[0][0].name
        if decision["predict"] != chosen.name:
            errors += 1
        if chosen.name != loudest:
            overrides += 1
        chosen.satisfy()
        history.append(
            {
                "t": t,
                "choose": chosen.name,
                "predict": decision["predict"],
                "workspace": [d.name for d, _ in content],
            }
        )
        if verbose:
            ws_names = ", ".join(f"{d.name}:{w:.2f}" for d, w in content)
            mark = " *override" if chosen.name != loudest else ""
            print(
                f"t={t:02d} workspace[{ws_names}] -> chose {chosen.name:11s} "
                f"(predicted {decision['predict']}){mark} :: {decision.get('reason', '')}"
            )
    counts = {}
    for h in history:
        counts[h["choose"]] = counts.get(h["choose"], 0) + 1
    print("\n--- summary ---")
    print("controller:", controller.name)
    print("ticks:", ticks)
    print("choices:", dict(sorted(counts.items(), key=lambda kv: -kv[1])))
    print("loudest-bid overrides:", overrides)
    print("self-model errors:", errors, f"({100 * errors / ticks:.0f}%)")
    return history


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--controller", choices=["fixed", "llm", "base"], default="fixed")
    ap.add_argument("--ticks", type=int, default=20)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--base-url", default="http://127.0.0.1:8080/v1")
    ap.add_argument("--model", default="cydonia-24b")
    ap.add_argument("--charter", action="store_true", help="give the postman a value layer")
    args = ap.parse_args()
    if args.controller == "fixed":
        ctrl = FixedController()
    elif args.controller == "base":
        ctrl = LLMController(args.base_url, args.model, charter=None, raw=True)
        ctrl.name = "base"
    else:
        ctrl = LLMController(
            args.base_url, args.model, charter=DEFAULT_CHARTER if args.charter else None
        )
    run(ctrl, args.ticks, args.seed)


if __name__ == "__main__":
    main()
