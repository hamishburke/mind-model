#!/usr/bin/env python3
"""
sim.py - the formal architecture (ARCHITECTURE.md section 6) as a simulation.

No language model. This is the equations with numbers in them, so the predictions
in section 7 are measured rather than asserted. Standard library only, so it runs
under /usr/bin/python3 without the torch install that model.py needs.

    /usr/bin/python3 sim.py              # every experiment
    /usr/bin/python3 sim.py --exp 3      # one of 1..8
    /usr/bin/python3 sim.py --seed 7
    /usr/bin/python3 sim.py --check      # exit non-zero if any verdict differs from EXPECTED

`--ticks` only lengthens experiments 2 and 5; the others run at fixed lengths.

Experiments, each testing one prediction in section 7:
  1  rebound        a suppressed drive's pressure climbs above control and it wins more on release
  2  load           the self-model's error rises with noise load and with the number of drives
  3  latency        a leaky two-way accumulator slows as the margin shrinks (standalone: it does
                    not run a Being, so it illustrates P3 rather than measuring the architecture)
  4  ignition       the self-model's report about its own attention is accurate only when the
                    workspace ignites
  5  floor          the value-norm projection sets a computable floor on value entropy; without it
                    the values collapse below it
  6  temperature    the settled temperature is 1/c for c >= 1
  7  postman        the postman against a fixed priority rule, averaged over seeds
  8  neglect        the same controllers scored on the slow drives instead of on W
"""

import argparse
import math
import random
import sys

EPS = 1e-6

# name, layer, growth g_i, relief r_i, baseline salience w_i, bid noise sigma_i
DRIVES = [
    ("fear", "L0", 0.20, 0.90, 1.00, 0.10),
    ("hunger", "L1", 0.28, 0.80, 0.90, 0.10),
    ("rest", "L1", 0.18, 0.80, 0.80, 0.10),
    ("finish_work", "L2", 0.12, 0.60, 0.70, 0.08),
    ("health", "L3", 0.05, 0.50, 0.60, 0.05),
    ("honesty", "L3", 0.03, 0.40, 0.50, 0.05),
]
NAMES = [d[0] for d in DRIVES]

DEFAULTS = dict(
    kappa=1.0,      # pressure -> urgency gain (eq 2)
    lam=0.8,        # value endorsement gain (eq 3)
    k=3,            # workspace capacity
    theta_i=0.5,    # ignition threshold on the winning score
    delta=0.35,     # ignition margin between the top two scores
    alpha=0.05,     # outcome baseline EMA
    gamma_f=0.02,   # choice-frequency EMA for IPS
    mu=0.02,        # norm-pull strength (used when project=False)
    nu=2.0,         # target norm of the value vector
    project=True,   # hold ||v|| at nu exactly rather than pulling softly
    c=2.0,          # cost of choosing below the best-scoring drive (eq 7)
    lr_v=50.0,      # value learning rate
    lr_tau=0.05,    # temperature learning rate
    lr_m=0.02,      # self-model learning rate
    noise=1.0,      # multiplier on bid noise
    rule="score",   # "score" is the postman; "pressure" is the fixed priority rule
)

# The verdict each check is recorded with in ARCHITECTURE.md section 7, at seed 11.
EXPECTED = {
    1: {"suppressed pressure above control": True, "more wins after release": False},
    2: {"error rises with drives": True, "error rises with noise": False},
    3: {"latency monotone in margin": True},
    4: {"ignited more accurate than unignited": True, "accuracy rises across margin bins": True},
    5: {"closed form is the minimum": True, "pinned H never below floor": True,
        "free H falls below floor": True},
    6: {"tau* = 1/c for c >= 1": True, "tau* != 1/c for c < 1": True},
    7: {"postman beats fixed rule on W": False},
    8: {"postman lower L3 pressure than fixed rule": False,
        "postman shorter L3 neglect than fixed rule": False},
}


def softmax(z, tau):
    m = max(z)
    e = [math.exp((x - m) / tau) for x in z]
    s = sum(e)
    return [x / s for x in e]


def entropy(a):
    return -sum(x * math.log(x) for x in a if x > 0.0)


def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")


def _sd(xs):
    if len(xs) < 2:
        return float("nan")
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def value_entropy_floor(nu, n):
    """Lowest entropy of softmax(v) with ||v|| = nu.

    Maximising phi_1 subject to ||v|| = nu gives v_1 = a and v_j = b for j > 1 with
    a = nu*sqrt((n-1)/n) and b = -nu/sqrt(n(n-1)): one coordinate up, the rest equally
    down, which concentrates the distribution as far as the norm allows.
    """
    a = nu * math.sqrt((n - 1) / n)
    b = -nu / math.sqrt(n * (n - 1))
    z = [a] + [b] * (n - 1)
    return entropy(softmax(z, 1.0))


def min_entropy_on_sphere(nu, n, rng, restarts=20, iters=1500, step=0.05):
    """Lowest entropy of softmax(v) on ||v|| = nu found by projected gradient descent."""
    best = None
    for _ in range(restarts):
        v = [rng.gauss(0.0, 1.0) for _ in range(n)]
        for _ in range(iters):
            nrm = math.sqrt(sum(x * x for x in v))
            v = [x * nu / nrm for x in v]
            ph = softmax(v, 1.0)
            H = entropy(ph)
            v = [v[j] + step * ph[j] * (math.log(ph[j]) + H) for j in range(n)]
        nrm = math.sqrt(sum(x * x for x in v))
        H = entropy(softmax([x * nu / nrm for x in v], 1.0))
        if best is None or H < best:
            best = H
    return best


class Being:
    """One being: drives, a workspace, a value vector and a self-model."""

    def __init__(self, drives=DRIVES, seed=0, **params):
        self.drives = list(drives)
        self.n = len(self.drives)
        self.p = dict(DEFAULTS)
        self.p.update(params)
        self.rng = random.Random(seed)
        self.pressure = [0.0] * self.n
        self.v = [0.5] * self.n          # value weights (the endorsement, eq 6)
        self.tau = 1.0                   # workspace temperature (eq 7)
        self.freq = [1.0 / self.n] * self.n
        self.wbar = None
        self.Wm = [[0.0] * self.n for _ in range(self.n)]   # self-model, eq 8
        self.bm = [0.0] * self.n
        self.a_prev = None
        self.z_prev = None
        self.hist = []

    # --- eq 2: bids -----------------------------------------------------------
    def bids(self):
        p = self.p
        out = []
        for i, (name, layer, g, r, w, sig) in enumerate(self.drives):
            # a drive at zero pressure is silent, not infinitely silent: floor the log
            b = w + p["kappa"] * math.log(max(self.pressure[i], 0.02))
            b += self.rng.gauss(0.0, sig * p["noise"])
            out.append(b)
        return out

    def sample(self, probs):
        r = self.rng.random()
        acc = 0.0
        for i, x in enumerate(probs):
            acc += x
            if r < acc:
                return i
        return max(range(len(probs)), key=lambda i: probs[i])

    def tick(self, suppressed=()):
        p = self.p
        n = self.n

        # eq 1: pressure accumulates, saturating at 1
        for i, (name, layer, g, r, w, sig) in enumerate(self.drives):
            self.pressure[i] = min(1.0, self.pressure[i] + g * (1.0 - self.pressure[i]))

        b = self.bids()
        z = [b[i] + p["lam"] * self.v[i] for i in range(n)]      # eq 3
        a = softmax(z, self.tau)                                  # eq 3
        if p["rule"] == "pressure":
            # the fixed priority rule: the loudest demand wins, values ignored
            top = max(range(n), key=lambda i: self.pressure[i])
            a = [1.0 if i == top else 0.0 for i in range(n)]
        else:
            order = sorted(range(n), key=lambda i: a[i], reverse=True)
            keep = set(order[:int(p["k"])])
            a = [a[i] if i in keep else 0.0 for i in range(n)]    # eq 4, capacity
            s = sum(a)
            a = [x / s for x in a]
        zs = sorted(z, reverse=True)
        margin = zs[0] - zs[1]
        ignited = 1 if (zs[0] >= p["theta_i"] and margin >= p["delta"]) else 0   # eq 4

        # eq 8: the self-model reports on this tick, reading only what was broadcast last tick
        report, sm_err = None, None
        if self.a_prev is not None:
            zhat = [sum(self.Wm[i][j] * self.a_prev[j] for j in range(n)) + self.bm[i]
                    for i in range(n)]
            m = softmax(zhat, self.tau)
            report = max(range(n), key=lambda i: m[i])
            sm_err = 0.5 * sum(abs(m[i] - a[i]) for i in range(n))
            err = [zhat[i] - z[i] for i in range(n)]
            for i in range(n):
                for j in range(n):
                    self.Wm[i][j] -= p["lr_m"] * err[i] * self.a_prev[j]
                self.bm[i] -= p["lr_m"] * err[i]
        self.a_prev = list(a)

        # eq 9: the choice is drawn from the broadcast policy a*, so tau sets how sharply
        choice = self.sample(a)
        if self.drives[choice][0] not in suppressed:
            self.pressure[choice] = max(0.0, self.pressure[choice] - self.drives[choice][3])

        # eq 5: outcome as deviation from the running baseline
        W = 1.0 - sum(self.pressure) / n
        if self.wbar is None:
            self.wbar = W
        u = W - self.wbar
        self.wbar = (1 - p["alpha"]) * self.wbar + p["alpha"] * W

        # eq 6: value update, IPS weighted, then the norm pull
        phi = softmax(self.v, 1.0)
        for i in range(n):
            self.freq[i] *= (1 - p["gamma_f"])
        self.freq[choice] += p["gamma_f"]
        ips = (1.0 / n) / (self.freq[choice] + 1e-3)
        for i in range(n):
            grad = (1.0 if i == choice else 0.0) - phi[i]
            self.v[i] += p["lr_v"] * u * ips * grad
        nrm = math.sqrt(sum(x * x for x in self.v))
        if nrm > EPS:
            if p["project"]:
                # eq 6b: hold ||v|| at nu exactly, which puts a floor under H (experiment 5)
                self.v = [x * p["nu"] / nrm for x in self.v]
            else:
                pull = p["mu"] * (nrm - p["nu"])
                self.v = [x - pull * x / nrm for x in self.v]

        # eq 7: temperature maximises plurality minus the expected cost of exploring,
        # where the cost of a choice is how far below the best-scoring drive it sits
        regret = [max(z) - z[i] for i in range(n)]

        def obj(tau):
            aa = softmax(z, tau)
            return entropy(aa) - p["c"] * sum(aa[i] * regret[i] for i in range(n))

        h = 0.02
        grad_tau = (obj(self.tau + h) - obj(self.tau - h)) / (2 * h)
        self.tau = min(10.0, max(0.05, self.tau + p["lr_tau"] * grad_tau))

        self.z_prev = z
        rec = dict(H=entropy(phi), margin=margin, ignited=ignited, choice=choice,
                   report=report, sm_err=sm_err, tau=self.tau, u=u, W=W,
                   v=list(self.v), pressure=list(self.pressure), z=list(z))
        self.hist.append(rec)
        return rec

    def run(self, ticks, suppressed=(), suppress_until=0):
        for t in range(ticks):
            self.tick(suppressed=suppressed if t < suppress_until else ())


# --- experiment 1: rebound ----------------------------------------------------
def exp_rebound(seed, ticks=200, hold=100):
    print("== 1. rebound: suppress `honesty` for %d ticks, then release ==" % hold)
    a = Being(seed=seed)
    b = Being(seed=seed)
    a.run(ticks)
    b.run(ticks, suppressed={"honesty"}, suppress_until=hold)
    hi = NAMES.index("honesty")
    pa = [r["pressure"][hi] for r in a.hist[hold - 10:hold]]
    pb = [r["pressure"][hi] for r in b.hist[hold - 10:hold]]
    wa = sum(1 for r in a.hist[hold:] if r["choice"] == hi)
    wb = sum(1 for r in b.hist[hold:] if r["choice"] == hi)
    pre_a = sum(1 for r in a.hist[:hold] if r["choice"] == hi)
    pre_b = sum(1 for r in b.hist[:hold] if r["choice"] == hi)
    print("  control      pressure(honesty) at release = %.3f   wins before %d / after %d"
          % (mean(pa), pre_a, wa))
    print("  suppressed   pressure(honesty) at release = %.3f   wins before %d / after %d"
          % (mean(pb), pre_b, wb))
    print("  value weight of honesty: control %.3f, suppressed %.3f"
          % (a.hist[-1]["v"][hi], b.hist[-1]["v"][hi]))
    print("  mean score z(honesty) in the 50 ticks after release: control %.3f, suppressed %.3f"
          % (mean([r["z"][hi] for r in a.hist[hold:hold + 50]]),
             mean([r["z"][hi] for r in b.hist[hold:hold + 50]])))
    print("  predicted: suppressed pressure above control, and more wins after release")
    return {"suppressed pressure above control": mean(pb) > mean(pa),
            "more wins after release": wb > wa}


# --- experiment 2: self-model error under load --------------------------------
def exp_load(seed, ticks=400, warm=200):
    print("== 2. self-model error under load (mean total-variation error, last %d ticks) ==" % (ticks - warm))
    print("  drives  bid-noise  mean error")
    drive_counts, noises = (2, 3, 6), (0.05, 0.5, 1.0, 2.0)
    err = {}
    for n in drive_counts:
        for noise in noises:
            be = Being(drives=DRIVES[:n], seed=seed, noise=noise)
            be.run(ticks)
            errs = [r["sm_err"] for r in be.hist[warm:] if r["sm_err"] is not None]
            err[n, noise] = mean(errs)
            print("  %6d  %9.2f  %10.3f" % (n, noise, err[n, noise]))
    print("  predicted: error rises with both, and never reaches 0 while bids carry noise")
    def rising(xs):
        return all(a < b for a, b in zip(xs, xs[1:]))

    return {"error rises with drives": all(rising([err[n, s] for n in drive_counts]) for s in noises),
            "error rises with noise": all(rising([err[n, s] for s in noises]) for n in drive_counts)}


# --- experiment 3: arbitration latency vs margin ------------------------------
def exp_latency(seed, trials=4000, leak=0.02, threshold=0.4, cap=2000, sigma=0.05):
    """Leaky evidence accumulator: two alternatives, drift +-gap/2, noise sigma, leak.

    Decision time is samples to cross `threshold` in the accumulated difference. This
    does not run a Being: tick() decides within one step, so P3 is illustrated here
    with the standard accumulator rather than measured in the architecture.
    """
    print("== 3. arbitration latency: samples to decide vs top-two margin (standalone accumulator) ==")
    rng = random.Random(seed)
    print("     margin   median samples   mean samples   capped")
    out = []
    for gap in (0.0, 0.02, 0.05, 0.1, 0.2, 0.4, 0.8):
        times = []
        capped = 0
        for _ in range(trials):
            acc = [0.0, 0.0]
            for k in range(1, cap + 1):
                for i in (0, 1):
                    acc[i] *= (1 - leak)
                acc[0] += gap / 2 + rng.gauss(0.0, sigma)
                acc[1] += -gap / 2 + rng.gauss(0.0, sigma)
                if abs(acc[0] - acc[1]) >= threshold:
                    break
            else:
                capped += 1
            times.append(k)
        times.sort()
        med = times[len(times) // 2]
        print("  %8.2f  %14d  %13.1f  %6d" % (gap, med, mean(times), capped))
        out.append((gap, mean(times)))
    print("  predicted: latency falls monotonically as the margin grows, and is longest at 0")
    mono = all(out[i][1] >= out[i + 1][1] for i in range(len(out) - 1))
    print("  mean latency monotone decreasing: %s" % mono)
    return {"latency monotone in margin": mono}


# --- experiment 4: ignition and reportability ---------------------------------
def exp_ignition(seed, ticks=3000, bins=(0.0, 0.1, 0.2, 0.3, 0.4, 0.6, 1.0, 10.0),
                 drives=DRIVES[:4], k=2):
    print("== 4. report accuracy vs the ignition margin (%d drives, capacity %d) ==" % (len(drives), k))
    be = Being(drives=drives, seed=seed, k=k)
    be.run(ticks)
    rows = [(r["margin"], r["ignited"], 1 if r["report"] == r["choice"] else 0)
            for r in be.hist if r["report"] is not None]
    print("     margin bin        ticks   report accuracy")
    accs = []
    for lo, hi in zip(bins[:-1], bins[1:]):
        sel = [c for g, _, c in rows if lo <= g < hi]
        if sel:
            accs.append(mean(sel))
            print("  [%4.2f, %5.2f)  %11d   %14.2f" % (lo, hi, len(sel), accs[-1]))
    ign = [c for _, i, c in rows if i]
    nign = [c for _, i, c in rows if not i]
    print("  ignited ticks (eq 4: top score >= %.2f and margin >= %.2f): %d, accuracy %.2f"
          % (DEFAULTS["theta_i"], DEFAULTS["delta"], len(ign), mean(ign)))
    print("  unignited ticks:  %d, accuracy %.2f" % (len(nign), mean(nign)))
    print("  overall accuracy %.2f, chance %.2f" % (mean([c for _, _, c in rows]), 1.0 / len(drives)))
    print("  predicted: accuracy rises with the margin; the self-model is wrong precisely where")
    print("             the workspace did not ignite")
    return {"ignited more accurate than unignited": mean(ign) > mean(nign),
            "accuracy rises across margin bins": accs[-1] > accs[0]}


# --- experiment 5: the entropy floor from the norm projection -----------------
def exp_floor(seed, ticks=300):
    print("== 5. the norm projection sets a floor on value entropy ==")
    n, nu0 = len(DRIVES), DEFAULTS["nu"]
    closed = value_entropy_floor(nu0, n)
    found = min_entropy_on_sphere(nu0, n, random.Random(seed))
    print("  floor at nu=%.1f: closed form %.4f, projected descent from 20 random starts %.4f"
          % (nu0, closed, found))
    is_min = closed <= found + 1e-6
    print("  closed form is the minimum: %s" % is_min)
    print()
    print("     nu   floor(nu)   H min, ||v|| pinned")
    pinned_ok = True
    for nu in (0.5, 1.0, 2.0, 4.0):
        be = Being(seed=seed, nu=nu)
        be.run(ticks)
        Hmin = min(r["H"] for r in be.hist)
        floor = value_entropy_floor(nu, be.n)
        pinned_ok = pinned_ok and Hmin >= floor - 1e-9
        print("  %5.1f   %9.4f   %16.4f" % (nu, floor, Hmin))
    free = Being(seed=seed, project=False)
    free.run(ticks)
    Hfree = min(r["H"] for r in free.hist)
    nrm_free = math.sqrt(sum(x * x for x in free.v))
    print("  ||v|| free (soft pull, mu=%.2f): H min %.4f, ||v|| at the end %.2f"
          % (DEFAULTS["mu"], Hfree, nrm_free))
    print("  predicted: with ||v|| pinned, H never falls below floor(nu); with ||v|| free it does")
    return {"closed form is the minimum": is_min,
            "pinned H never below floor": pinned_ok,
            "free H falls below floor": Hfree < closed}


def exp_temperature(seed, ticks=400, warm=100):
    print("== 6. the settled temperature is the reciprocal of the cost of exploring ==")
    print("  Expanding J(tau) = H(a) - c*E[z_max - z] to second order in 1/tau gives")
    print("  dJ/dtau = Var(z)/tau^2 * (1/tau - c), so the fixed point is tau* = 1/c.")
    print()
    print("     c   predicted 1/c   settled tau   ratio")
    ratios = {}
    for c in (0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0):
        be = Being(seed=seed, c=c)
        be.run(ticks)
        tail = [r["tau"] for r in be.hist[-warm:]]
        got = mean(tail)
        ratios[c] = got * c
        print("  %4.1f   %11.3f   %11.3f   %5.2f" % (c, 1.0 / c, got, ratios[c]))
    print("  predicted: the ratio is 1 for c >= 1 and drifts away from it for smaller c, where")
    print("             tau is large and the expansion stops holding")
    return {"tau* = 1/c for c >= 1": all(abs(r - 1) < 0.1 for c, r in ratios.items() if c >= 1),
            "tau* != 1/c for c < 1": all(abs(r - 1) >= 0.1 for c, r in ratios.items() if c < 1)}


def exp_postman(seed, ticks=400, warm=200, seeds=10):
    print("== 7. does postman-mediated arbitration beat a fixed priority rule? ==")
    print("  The draft 0.1 question for the toy. Same drives, seeds %d..%d, mean over the last %d"
          % (seed, seed + seeds - 1, ticks - warm))
    print("  of %d ticks; sd is across seeds." % ticks)
    print()
    print("  controller                          mean W   W sd   mean H   choice share")
    out = {}
    for label, kw in (("postman (values + temperature)", {}),
                      ("postman, tau frozen at 1", dict(lr_tau=0.0)),
                      ("fixed priority rule (pressure)", dict(rule="pressure")),
                      ("bid-maximiser (lambda = 0)", dict(lam=0.0))):
        Ws, Hs, share = [], [], [0] * len(DRIVES)
        for s in range(seed, seed + seeds):
            be = Being(seed=s, **kw)
            be.run(ticks)
            tail = be.hist[warm:]
            Ws.append(mean([r["W"] for r in tail]))
            Hs.append(mean([r["H"] for r in tail]))
            for r in tail:
                share[r["choice"]] += 1
        total = sum(share)
        out[label] = mean(Ws)
        print("  %-34s %7.3f %6.3f %8.3f   %s" % (label, mean(Ws), _sd(Ws), mean(Hs),
                                                  ",".join("%.2f" % (x / total) for x in share)))
    print("  predicted (draft 0.1): the postman beats the fixed priority rule on wellbeing,")
    print("             and holds the values plural while the other two cannot")
    return {"postman beats fixed rule on W":
            out["postman (values + temperature)"] > out["fixed priority rule (pressure)"]}


def longest_gap(choices, i):
    best = run = 0
    for c in choices:
        run = 0 if c == i else run + 1
        best = max(best, run)
    return best


def exp_neglect(seed, ticks=400, warm=200, seeds=10):
    print("== 8. does the postman look after the slow drives better than a fixed rule? ==")
    print("  W is mean pressure, which the fixed rule minimises directly, so experiment 7 scores")
    print("  the rule on its own objective. This scores the slow L3 drives instead, seeds %d..%d,"
          % (seed, seed + seeds - 1))
    print("  last %d of %d ticks." % (ticks - warm, ticks))
    print()
    slow = [i for i, d in enumerate(DRIVES) if d[1] == "L3"]
    print("  slow drives: %s" % ", ".join(NAMES[i] for i in slow))
    print("  controller                          L3 pressure   longest L3 gap   ticks in crisis")
    out = {}
    for label, kw in (("postman (values + temperature)", {}),
                      ("postman, tau frozen at 1", dict(lr_tau=0.0)),
                      ("fixed priority rule (pressure)", dict(rule="pressure")),
                      ("bid-maximiser (lambda = 0)", dict(lam=0.0))):
        press, gaps, crisis = [], [], []
        for s in range(seed, seed + seeds):
            be = Being(seed=s, **kw)
            be.run(ticks)
            tail = be.hist[warm:]
            choices = [r["choice"] for r in tail]
            press.append(mean([r["pressure"][i] for r in tail for i in slow]))
            gaps.append(max(longest_gap(choices, i) for i in slow))
            crisis.append(mean([1 if max(r["pressure"]) >= 0.9 else 0 for r in tail]))
        out[label] = (mean(press), mean(gaps))
        print("  %-34s %11.3f   %14.1f   %15.2f" % (label, mean(press), mean(gaps), mean(crisis)))
    print("  'longest L3 gap' is the longest run of ticks in which a slow drive was never chosen;")
    print("  'in crisis' is the share of ticks with any drive at pressure 0.9 or above")
    print("  predicted (P9): the postman keeps the slow drives better met than the fixed rule")
    post, rule = out["postman (values + temperature)"], out["fixed priority rule (pressure)"]
    return {"postman lower L3 pressure than fixed rule": post[0] < rule[0],
            "postman shorter L3 neglect than fixed rule": post[1] < rule[1]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp", type=int, default=0, help="1..8, or 0 for all")
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--ticks", type=int, default=200,
                    help="lengthens experiments 2 and 5 only (each uses at least its default)")
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if any verdict differs from EXPECTED (the recorded verdicts)")
    args = ap.parse_args()
    todo = [args.exp] if args.exp else [1, 2, 3, 4, 5, 6, 7, 8]
    results = {}
    for e in todo:
        if e == 1:
            results[e] = exp_rebound(args.seed)
        elif e == 2:
            results[e] = exp_load(args.seed, ticks=max(args.ticks, 400))
        elif e == 3:
            results[e] = exp_latency(args.seed)
        elif e == 4:
            results[e] = exp_ignition(args.seed)
        elif e == 5:
            results[e] = exp_floor(args.seed, ticks=max(args.ticks, 300))
        elif e == 6:
            results[e] = exp_temperature(args.seed)
        elif e == 7:
            results[e] = exp_postman(args.seed)
        elif e == 8:
            results[e] = exp_neglect(args.seed)
        print()

    print("== verdicts ==")
    mismatches = 0
    for e, checks in results.items():
        for name, got in checks.items():
            want = EXPECTED[e][name]
            flag = "" if got == want else "   <-- differs from EXPECTED (%s)" % want
            mismatches += got != want
            print("  %d  %-40s %s%s" % (e, name, got, flag))
    if args.check and mismatches:
        print("%d verdict(s) differ from EXPECTED" % mismatches)
        sys.exit(1)


if __name__ == "__main__":
    main()
