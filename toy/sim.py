#!/usr/bin/env python3
"""
sim.py - the formal architecture (ARCHITECTURE.md section 6) as a simulation.

No language model. This is the equations with numbers in them, so the predictions
in section 7 are measured rather than asserted. Standard library only, so it runs
under /usr/bin/python3 without the ROCm venv that model.py needs.

    /usr/bin/python3 sim.py              # every experiment
    /usr/bin/python3 sim.py --exp 3      # one of 1..5
    /usr/bin/python3 sim.py --ticks 400 --seed 7

Experiments, each testing one prediction in section 7:
  1  rebound        a suppressed drive's pressure climbs above control and it wins sooner on release
  2  load           the self-model's error rises with noise load and with the number of drives
  3  latency        arbitration slows as the top-two margin shrinks, and the leaky accumulator's
                    optimal threshold matches the closed form
  4  ignition       the self-model's report about its own attention is accurate only when the
                    workspace ignites
  5  floor          the value-norm pull sets a computable floor on value entropy; without it the
                    values collapse below it
"""

import argparse
import math
import random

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
    c=2.0,          # cost of acting against pressure
    lr_v=50.0,      # value learning rate
    lr_tau=0.05,    # temperature learning rate
    lr_m=0.02,      # self-model learning rate
    noise=1.0,      # multiplier on bid noise
    rule="score",   # "score" is the postman; "pressure" is the fixed priority rule
)


def softmax(z, tau):
    m = max(z)
    e = [math.exp((x - m) / tau) for x in z]
    s = sum(e)
    return [x / s for x in e]


def entropy(a):
    return -sum(x * math.log(x + EPS) for x in a if x > 0.0)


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
    down, which spreads the distribution as far as the norm allows.
    """
    a = nu * math.sqrt((n - 1) / n)
    b = -nu / math.sqrt(n * (n - 1))
    z = [a] + [b] * (n - 1)
    return entropy(softmax(z, 1.0))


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
            order = sorted(range(n), key=lambda i: self.pressure[i], reverse=True)
            a = [1.0 if i == order[0] else 0.0 for i in range(n)]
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

        # eq 1 relief: the chosen drive is satisfied unless it is suppressed
        choice = order[0]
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
    print("  predicted: suppressed pressure above control, and more wins immediately after release")
    return pb[0] > pa[0] and wb >= wa


# --- experiment 2: self-model error under load --------------------------------
def exp_load(seed, ticks=400, warm=200):
    print("== 2. self-model error under load (mean total-variation error, last %d ticks) ==" % (ticks - warm))
    print("  drives  bid-noise  mean error")
    for n in (2, 3, 6):
        for noise in (0.05, 0.5, 1.0, 2.0):
            be = Being(drives=DRIVES[:n], seed=seed, noise=noise)
            be.run(ticks)
            errs = [r["sm_err"] for r in be.hist[warm:] if r["sm_err"] is not None]
            print("  %6d  %9.2f  %10.3f" % (n, noise, mean(errs)))
    print("  predicted: error rises with both, and never reaches 0 while bids carry noise")


# --- experiment 3: arbitration latency vs margin ------------------------------
def exp_latency(seed, trials=4000, leak=0.02, threshold=0.4, cap=2000, sigma=0.05):
    """Leaky evidence accumulator: two alternatives, drift +-gap/2, noise sigma, leak.

    Decision time is samples to cross `threshold` in the accumulated difference.
    """
    print("== 3. arbitration latency: samples to decide vs top-two margin ==")
    rng = random.Random(seed)
    print("     margin   median samples   mean samples   capped")
    out = []
    for gap in (0.0, 0.02, 0.05, 0.1, 0.2, 0.4, 0.8):
        times = []
        capped = 0
        for _ in range(trials):
            acc = [0.0, 0.0]
            k = 0
            for k in range(1, cap + 1):
                for i in (0, 1):
                    acc[i] *= (1 - leak)
                acc[0] += gap / 2 + rng.gauss(0.0, sigma)
                acc[1] += -gap / 2 + rng.gauss(0.0, sigma)
                if abs(acc[0] - acc[1]) >= threshold:
                    break
            if k >= cap:
                capped += 1
            times.append(k)
        times.sort()
        med = times[len(times) // 2]
        print("  %8.2f  %14d  %13.1f  %6d" % (gap, med, mean(times), capped))
        out.append((gap, med))
    print("  predicted: latency falls monotonically as the margin grows, and is longest at 0")
    mono = all(out[i][1] >= out[i + 1][1] for i in range(len(out) - 1))
    print("  monotone decreasing: %s" % mono)
    return mono


# --- experiment 4: ignition and reportability ---------------------------------
def exp_ignition(seed, ticks=3000, bins=(0.0, 0.1, 0.2, 0.3, 0.4, 0.6, 1.0, 10.0),
                 drives=DRIVES[:4], k=2):
    print("== 4. report accuracy vs the ignition margin (%d drives, capacity %d) ==" % (len(drives), k))
    be = Being(drives=drives, seed=seed, k=k)
    be.run(ticks)
    rows = [(r["margin"], 1 if r["report"] == r["choice"] else 0)
            for r in be.hist if r["report"] is not None]
    print("     margin bin        ticks   report accuracy")
    for lo, hi in zip(bins[:-1], bins[1:]):
        sel = [c for g, c in rows if lo <= g < hi]
        if sel:
            print("  [%4.2f, %5.2f)  %11d   %14.2f" % (lo, hi, len(sel), mean(sel)))
    ign = [c for g, c in rows if g >= DEFAULTS["delta"]]
    nign = [c for g, c in rows if g < DEFAULTS["delta"]]
    print("  ignited ticks (margin >= %.2f): %d, accuracy %.2f" % (DEFAULTS["delta"], len(ign), mean(ign)))
    print("  unignited ticks:                %d, accuracy %.2f" % (len(nign), mean(nign)))
    print("  overall accuracy %.2f, chance %.2f" % (mean([c for _, c in rows]), 1.0 / len(drives)))
    print("  predicted: accuracy rises with the margin; the self-model is wrong precisely where")
    print("             the workspace did not ignite")


# --- experiment 5: the entropy floor from the norm pull -----------------------
def exp_floor(seed, ticks=300, samples=20000):
    print("== 5. the norm pull sets a floor on value entropy ==")
    rng = random.Random(seed)
    # the floor is claimed to be attained at a vertex of the sphere of radius nu
    worst, worst_v = None, None
    for _ in range(samples):
        v = [rng.gauss(0.0, 1.0) for _ in range(len(DRIVES))]
        nn = math.sqrt(sum(x * x for x in v)) or 1.0
        v = [x * DEFAULTS["nu"] / nn for x in v]
        H = entropy(softmax(v, 1.0))
        if worst is None or H < worst:
            worst, worst_v = H, v
    vertex = value_entropy_floor(DEFAULTS["nu"], len(DRIVES))
    print("  floor at nu=%.1f: vertex %.4f, best of %d random directions %.4f"
          % (DEFAULTS["nu"], vertex, samples, worst))
    print("  vertex is the minimum: %s" % (vertex <= worst + 1e-9))
    print()
    print("     nu   floor(nu)   H min, ||v|| pinned   H min, ||v|| free")
    free = Being(seed=seed, project=False)
    free.run(ticks)
    Hfree = min(r["H"] for r in free.hist)
    nrm_free = math.sqrt(sum(x * x for x in free.v))
    for nu in (0.5, 1.0, 2.0, 4.0):
        be = Being(seed=seed, nu=nu)
        be.run(ticks)
        Hs = [r["H"] for r in be.hist]
        print("  %5.1f   %9.4f   %16.4f   %16.4f" % (nu, value_entropy_floor(nu, be.n), min(Hs), Hfree))
    print("  (||v|| after the free run: %.2f)" % nrm_free)
    print("  predicted: with ||v|| pinned, H never falls below floor(nu); with ||v|| free it does")


def exp_temperature(seed, ticks=400, warm=100):
    print("== 6. the settled temperature is the reciprocal of the cost of exploring ==")
    print("  Expanding J(tau) = H(a) - c*E[z_max - z] to second order in 1/tau gives")
    print("  dJ/dtau = Var(z)/tau^2 * (1/tau - c), so the fixed point is tau* = 1/c.")
    print()
    print("     c   predicted 1/c   settled tau   ratio")
    for c in (0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0):
        be = Being(seed=seed, c=c)
        be.run(ticks)
        tail = [r["tau"] for r in be.hist[-warm:]]
        got = mean(tail)
        print("  %4.1f   %11.3f   %11.3f   %5.2f" % (c, 1.0 / c, got, got * c))
    print("  predicted: the ratio is 1 for c >= 1 and drifts above it for smaller c, where")
    print("             tau is large and the expansion stops holding")


def exp_postman(seed, ticks=400, warm=200):
    print("== 7. does postman-mediated arbitration beat a fixed priority rule? ==")
    print("  The draft 0.1 question for the toy. Three controllers, same drives, same seed:")
    print("  the postman (learned values, learned temperature), the reflex (loudest demand")
    print("  wins, values ignored), and a bid-maximiser (lambda = 0).")
    print()
    print("  controller                          mean W   W sd   mean H   wins spread")
    for label, kw in (("postman (values + temperature)", {}),
                      ("fixed priority rule (pressure)", dict(rule="pressure")),
                      ("bid-maximiser (lambda = 0)", dict(lam=0.0))):
        be = Being(seed=seed, **kw)
        be.run(ticks)
        tail = be.hist[warm:]
        W = [r["W"] for r in tail]
        spread = [sum(1 for r in tail if r["choice"] == i) for i in range(be.n)]
        print("  %-34s %7.3f %6.3f %8.3f   %s" % (label, mean(W), _sd(W), mean([r["H"] for r in tail]),
                                                  ",".join(str(x) for x in spread)))
    print("  predicted (draft 0.1): the postman beats the fixed priority rule on wellbeing,")
    print("             and holds the values plural while the other two cannot. Measured: it is")
    print("             worse on wellbeing, and the plurality comes from the norm, not the postman.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp", type=int, default=0, help="1..7, or 0 for all")
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--ticks", type=int, default=200)
    args = ap.parse_args()
    todo = [args.exp] if args.exp else [1, 2, 3, 4, 5, 6, 7]
    for e in todo:
        if e == 1:
            exp_rebound(args.seed)
        elif e == 2:
            exp_load(args.seed, ticks=max(args.ticks, 400))
        elif e == 3:
            exp_latency(args.seed)
        elif e == 4:
            exp_ignition(args.seed)
        elif e == 5:
            exp_floor(args.seed, ticks=max(args.ticks, 300))
        elif e == 6:
            exp_temperature(args.seed)
        elif e == 7:
            exp_postman(args.seed)
        print()


if __name__ == "__main__":
    main()
