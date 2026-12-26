"""Simulation and audit code for "Chance-Corrected Agreement for Model-Generated Labels".

All data here is simulated, except published_pairs(), which rebuilds the 2x2 counts
behind Table H.17 of arXiv 2604.18805 from its printed kappa, PABAK, agreement and n.
Needs numpy. Run: python chance-corrected-agreement.py
"""
import numpy as np

RNG = np.random.default_rng(20261226)
HUMAN = dict(sens=0.95, spec=0.95)     # each human annotator
MODEL = dict(sens=0.90, spec=0.90)     # the working model labeller
STRICT = dict(sens=0.80, spec=0.99)    # a labeller that rarely says yes
ALWAYS_NO = dict(sens=0.0, spec=1.0)   # the empty labeller


def cells(prev, a, b):
    """Joint shares [a+b+, a+b-, a-b+, a-b-] for raters whose errors are independent given the truth."""
    pp = prev * a["sens"] * b["sens"] + (1 - prev) * (1 - a["spec"]) * (1 - b["spec"])
    pn = prev * a["sens"] * (1 - b["sens"]) + (1 - prev) * (1 - a["spec"]) * b["spec"]
    np_ = prev * (1 - a["sens"]) * b["sens"] + (1 - prev) * a["spec"] * (1 - b["spec"])
    return np.array([pp, pn, np_, 1 - pp - pn - np_])


def stats(table, n=None):
    """Agreement statistics from a 2x2 table of counts or shares (last axis: ++, +-, -+, --)."""
    t = np.asarray(table, float)
    t = t / t.sum(-1, keepdims=True)
    pp, pn, np_, nn = np.moveaxis(t, -1, 0)
    po, a, b = pp + nn, pp + pn, pp + np_
    q = (a + b) / 2
    with np.errstate(all="ignore"):
        pe = a * b + (1 - a) * (1 - b)
        scott = 1 - (1 - po) / (2 * q * (1 - q))
        ac = 2 * q * (1 - q)
        return dict(
            agreement=po,
            pabak=2 * po - 1,
            ac1=(po - ac) / (1 - ac),
            kappa=(po - pe) / (1 - pe),
            alpha=scott if n is None else 1 - (2 * n - 1) / (2 * n) * (1 - scott),
            rare=2 * pp / (a + b),
        )


def audit(model, human, share_yes=None, reps=5000):
    """Kappa of model against human (0/1 arrays) with a 95% bootstrap interval.

    share_yes: the model's yes share over the full batch. Pass it when the audited
    items were drawn half from the model's yes pile and half from its no pile.
    """
    model, human = np.asarray(model), np.asarray(human)
    yes, no = human[model == 1], human[model == 0]
    w = model.mean() if share_yes is None else share_yes

    def kappa(hy, hn, w):
        return stats(np.stack([w * hy, w * (1 - hy), (1 - w) * hn, (1 - w) * (1 - hn)], -1))["kappa"]

    if share_yes is None:
        k = RNG.binomial(len(model), w, reps).clip(1, len(model) - 1)
        wb = k / len(model)
    else:
        k, wb = len(yes), w
    boot = kappa(RNG.binomial(k, yes.mean(), reps) / k,
                 RNG.binomial(len(model) - k, no.mean(), reps) / (len(model) - k), wb)
    return float(kappa(yes.mean(), no.mean(), w)), np.nanpercentile(boot, [2.5, 97.5])


def half_width(prev, n, labeller, stratified, reps=40000):
    """Half the 2.5 to 97.5 percentile spread of kappa over repeated samples of n items."""
    c = cells(prev, labeller, HUMAN)
    if not stratified:
        k = stats(RNG.multinomial(n, c, reps))["kappa"]
    else:
        w, n1 = c[0] + c[1], n // 2
        y = RNG.binomial(n1, c[0] / w, reps) / n1
        x = RNG.binomial(n - n1, c[2] / (1 - w), reps) / (n - n1)
        k = stats(np.stack([w * y, w * (1 - y), (1 - w) * x, (1 - w) * (1 - x)], -1))["kappa"]
    lo, hi = np.nanpercentile(k, [2.5, 97.5])
    return (hi - lo) / 2


def items_needed(prev, labeller, stratified, target=0.10):
    """Smallest sample that puts kappa within the target. n * width^2 is near constant, so fit it."""
    n = 400
    for _ in range(4):
        n = int(round(n * (half_width(prev, n, labeller, stratified) / target) ** 2))
    return n


def published_pairs():
    """Integer 2x2 tables that reproduce every printed figure to its last decimal."""
    printed = [("Nodes, 1 and 2", -.014, .841, 92.1, 542), ("Nodes, 1 and 3", .197, .889, 94.5, 416),
               ("Nodes, 2 and 3", -.006, .976, 98.8, 415), ("Edges, 1 and 2", -.005, .737, 86.8, 433),
               ("Edges, 1 and 3", .233, .761, 88.0, 343), ("Edges, 2 and 3", -.005, .913, 95.6, 343)]
    out = []
    for name, k, pab, pct, n in printed:
        both = set()
        for d in range(n + 1):
            if abs(2 * (n - d) / n - 1 - pab) > .00051 or abs(100 * (n - d) / n - pct) > .051:
                continue
            dis = d
            for a in range(0, (n - d) // 2 + 1):
                for b in range(d + 1):
                    s = stats([a, b, d - b, n - d - a])["kappa"]
                    if abs(s - k) <= .00051:
                        both.add(a)
        out.append((name, n, dis, sorted(both), pab, k))
    return out


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    for p in (.5, .3, .2, .1, .05, .02, .01):
        c = cells(p, MODEL, HUMAN)
        s, e = stats(c), stats(cells(p, ALWAYS_NO, HUMAN))
        h, st = stats(cells(p, HUMAN, HUMAN)), stats(cells(p, STRICT, HUMAN))
        pi, bi = c[0] - c[3], c[1] - c[2]
        assert abs(s["kappa"] - (s["pabak"] - pi**2 + bi**2) / (1 - pi**2 + bi**2)) < 1e-12
        print(f"{p:4.0%}", "working", {k: round(float(v), 3) for k, v in s.items()})
        print("     always-no", {k: round(float(v), 3) for k, v in e.items()})
        print("     human pair kappa %.3f | strict kappa %.3f | model says yes %.3f, of which right %.3f"
              % (h["kappa"], st["kappa"], c[0] + c[1], p * .9 / (c[0] + c[1])))
    for lab, name in ((MODEL, "working"), (STRICT, "strict")):
        for p in (.5, .3, .2, .1, .05, .02):
            print(name, f"{p:4.0%}", "random", items_needed(p, lab, False), "stratified", items_needed(p, lab, True))
    for row in published_pairs():
        print(row)
    miss = 1 - .05 ** (1 / 300)
    print("0 misses in 300: miss rate up to %.4f; recall at least %.3f if 1%% are labelled yes"
          % (miss, .01 / (.01 + .99 * miss)))
    # check the audit function: coverage of its interval, both designs
    for strat in (False, True):
        hit = 0
        c = cells(.05, MODEL, HUMAN)
        true, w = stats(c)["kappa"], c[0] + c[1]
        for _ in range(1000):
            if strat:
                m = np.r_[np.ones(180, int), np.zeros(180, int)]
                hu = np.r_[RNG.random(180) < c[0] / w, RNG.random(180) < c[2] / (1 - w)].astype(int)
                k, ci = audit(m, hu, share_yes=w, reps=1000)
            else:
                x = RNG.choice(4, 360, p=c)
                k, ci = audit((x < 2).astype(int), np.isin(x, (0, 2)).astype(int), reps=1000)
            hit += ci[0] <= true <= ci[1]
        print("audit() interval covers the true kappa, stratified" if strat else "audit() interval covers the true kappa, random", hit / 1000)
