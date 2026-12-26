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


def weighted_kappa(x, y, w):
    """Cohen's kappa for two 0/1 arrays with a weight on each item."""
    a, b = np.average(x, weights=w), np.average(y, weights=w)
    chance = a * b + (1 - a) * (1 - b)
    return (np.average(x == y, weights=w) - chance) / (1 - chance)


def audit(model, h1, h2, share_yes=None, reps=2000):
    """Model kappa, human-pair kappa and the shortfall, with 95% bootstrap intervals.

    0/1 labels from the model and two people for the audited items. share_yes: the
    model's yes share over the full batch. Pass it when the sample was drawn half
    from the model's yes pile and half from its no pile.
    """
    m, h1, h2 = (np.asarray(x) for x in (model, h1, h2))
    yes, no, n = np.flatnonzero(m == 1), np.flatnonzero(m == 0), len(m)
    w = np.ones(n)
    if share_yes is not None:
        w[yes], w[no] = share_yes / len(yes), (1 - share_yes) / len(no)

    def score(i):
        people = weighted_kappa(h1[i], h2[i], w[i])
        mine = (weighted_kappa(m[i], h1[i], w[i]) + weighted_kappa(m[i], h2[i], w[i])) / 2
        return mine, people, people - mine

    def draw():
        if share_yes is None:
            return RNG.integers(0, n, n)
        return np.r_[RNG.choice(yes, len(yes)), RNG.choice(no, len(no))]

    boot = [score(draw()) for _ in range(reps)]
    return np.array(score(np.arange(n))), np.nanpercentile(boot, [2.5, 97.5], axis=0)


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


def shared_errors(prev, share, human=0.95, model=0.90):
    """Model-human table when the model repeats this share of the person's errors."""
    both = (1 - human) * share
    m, h = (1 - model) - both, (1 - human) - both
    ok = 1 - both - m - h
    return np.array([prev * ok + (1 - prev) * both, prev * h + (1 - prev) * m,
                     prev * m + (1 - prev) * h, prev * both + (1 - prev) * ok])


def joint(prev, model):
    """Shares of every (model, person 1, person 2) answer pattern."""
    j = np.zeros((2, 2, 2))
    for truth, share in ((1, prev), (0, 1 - prev)):
        for i in np.ndindex(2, 2, 2):
            acc = (model, HUMAN["sens"], HUMAN["sens"])
            j[i] += share * np.prod([a if v == truth else 1 - a for a, v in zip(acc, i)])
    return j


def shortfall(j):
    """Model kappa, human-pair kappa and the gap, from shares with axes (..., model, 1, 2)."""
    def k(drop):
        m = j.sum(axis=j.ndim - 3 + drop)
        return stats(np.stack([m[..., 1, 1], m[..., 1, 0], m[..., 0, 1], m[..., 0, 0]], -1))["kappa"]
    people, mine = k(0), (k(1) + k(2)) / 2
    return mine, people, people - mine


def decisions(prev, model, n, margin=0.10, reps=20000):
    """How often an audit of n items, half from each pile, clears, stops or leaves open a labeller.

    Two people label every item. The 95% interval for the shortfall is taken at the
    width the design gives over repeated audits.
    """
    rng = np.random.default_rng(20261226)
    j = joint(prev, model)
    w = j[1].sum()
    s = np.zeros((reps, 2, 2, 2))
    s[:, 1] = w * rng.multinomial(n // 2, (j[1] / w).ravel(), reps).reshape(-1, 2, 2) / (n // 2)
    s[:, 0] = (1 - w) * rng.multinomial(n // 2, (j[0] / (1 - w)).ravel(), reps).reshape(-1, 2, 2) / (n // 2)
    d = shortfall(s)[2]
    half = (np.percentile(d, 97.5) - np.percentile(d, 2.5)) / 2
    clear, stop = np.mean(d + half < margin), np.mean(d - half > margin)
    return float(shortfall(j)[2]), float(clear), float(1 - clear - stop), float(stop)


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
    for m in (.95, .90, .85, .80):
        for n in (200, 350, 700, 1000):
            print("decision at 10%%, model right %.0f%%, n %d: shortfall %.3f clear %.2f open %.2f stop %.2f"
                  % ((100 * m, n) + decisions(.10, m, n)))
    for p in (.5, .1):
        print("shared errors at", p, [(s, round(float(stats(shared_errors(p, s))["kappa"]), 3),
                                       round(float(stats(shared_errors(p, s))["agreement"]), 3)) for s in (.1, .25, .5, .75, 1)])
    for row in published_pairs():
        print(row)
    miss = 1 - .05 ** (1 / 300)
    print("0 misses in 300: miss rate up to %.4f; recall at least %.3f if 1%% are labelled yes"
          % (miss, .01 / (.01 + .99 * miss)))
    # check audit(): how often its three intervals hold the true values, at 10% true yes
    j = joint(.10, MODEL["sens"])
    truth, w = np.array(shortfall(j)), j[1].sum()
    for strat in (False, True):
        hit = np.zeros(3)
        for _ in range(500):
            if strat:
                x = np.r_[4 + RNG.choice(4, 175, p=j[1].ravel() / w), RNG.choice(4, 175, p=j[0].ravel() / (1 - w))]
            else:
                x = RNG.choice(8, 350, p=j.ravel())
            _, ci = audit(x // 4, x // 2 % 2, x % 2, share_yes=w if strat else None, reps=400)
            hit += (ci[0] <= truth) & (truth <= ci[1])
        print("audit() coverage (model, people, shortfall),", "stratified" if strat else "random", hit / 500)
