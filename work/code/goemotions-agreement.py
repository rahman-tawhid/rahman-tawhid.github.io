"""Real-data check for "Chance-Corrected Agreement for Model-Generated Labels".

Data: GoEmotions (Demszky et al., 2020, arXiv 2005.00547), Apache 2.0 licence.
Reads the three raw files from the current folder, downloading any that are missing.
Prints counts only. Needs numpy, pandas and scikit-learn. Takes about two minutes.
"""
import importlib.util
import os
import urllib.request
import warnings

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_union

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("cca", os.path.join(here, "chance-corrected-agreement.py"))
cca = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cca)
warnings.filterwarnings("ignore", category=FutureWarning)
URL = "https://storage.googleapis.com/gresearch/goemotions/data/full_dataset/goemotions_%d.csv"
rng = np.random.default_rng(20261226)


def load():
    """Two raters per comment, drawn at random from those who labelled it."""
    parts = []
    for i in (1, 2, 3):
        name = "goemotions_%d.csv" % i
        if not os.path.exists(name):
            urllib.request.urlretrieve(URL % i, name)
        parts.append(pd.read_csv(name))
    d = pd.concat(parts)
    labels = list(d.columns[9:])
    d = d[~d.example_very_unclear.astype(bool)].drop_duplicates(["id", "rater_id"])
    d = d.iloc[rng.permutation(len(d))]
    d["k"] = d.groupby("id").cumcount()
    second = d[d.k == 1].set_index("id")
    first = d[d.k == 0].set_index("id").loc[second.index]
    return labels, first, second


def table(x, y):
    return np.array([(x & y).sum(), (x & (1 - y)).sum(), ((1 - x) & y).sum(), ((1 - x) & (1 - y)).sum()])


def people(labels, first, second):
    rows = []
    for e in labels:
        t = table(first[e].values, second[e].values)
        s = cca.stats(t)
        prev = (2 * t[0] + t[1] + t[2]) / (2 * t.sum())
        rows.append(dict(label=e, prev=prev, agreement=s["agreement"], kappa=s["kappa"],
                         always_no=1 - prev, both=t[0], one=t[1] + t[2], confirmed=s["rare"]))
    return pd.DataFrame(rows)


def kappa8(n, i, j):
    """Kappa between raters i and j from counts indexed (model, person 1, person 2)."""
    m = n.reshape(n.shape[:-1] + (2, 2, 2)).sum(axis=n.ndim - 1 + ({0, 1, 2} - {i, j}).pop())
    return cca.stats(np.stack([m[..., 1, 1], m[..., 1, 0], m[..., 0, 1], m[..., 0, 0]], -1))["kappa"]


def model(labels, first, second):
    """A word-count classifier trained on one rater's labels, checked on comments it never saw."""
    text = first.text.str.lower().str.strip()
    unique = np.array(text.unique(), dtype=object)
    rng.shuffle(unique)
    test = text.isin(set(unique[:len(unique) // 5])).values
    vec = make_union(TfidfVectorizer(ngram_range=(1, 2), min_df=3, sublinear_tf=True),
                     TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=5, sublinear_tf=True))
    train_x, test_x = vec.fit_transform(first.text[~test]), vec.transform(first.text[test])
    rows = []
    for e in labels:
        y = first[e].values[~test]
        p = LogisticRegression(C=2, solver="liblinear").fit(train_x, y).predict_proba(test_x)[:, 1]
        m = (p > np.quantile(p, 1 - y.mean())).astype(int)
        h1, h2 = first[e].values[test], second[e].values[test]
        n = np.bincount(4 * m + 2 * h1 + h2, minlength=8)
        boot = rng.multinomial(n.sum(), n / n.sum(), 4000)
        gap = kappa8(boot, 1, 2) - (kappa8(boot, 0, 1) + kappa8(boot, 0, 2)) / 2
        t1, t2 = table(m, h1), table(m, h2)
        rows.append(dict(label=e, items=n.sum(), human=kappa8(n, 1, 2),
                         model=(kappa8(n, 0, 1) + kappa8(n, 0, 2)) / 2,
                         agreement=(cca.stats(t1)["agreement"] + cca.stats(t2)["agreement"]) / 2,
                         gap_lo=np.nanpercentile(gap, 2.5), gap_hi=np.nanpercentile(gap, 97.5),
                         random=needed(t1, False), stratified=needed(t1, True)))
    return pd.DataFrame(rows)


def needed(t, strat, target=.10):
    """Items for kappa within the target, using the observed table as the population."""
    c, n = t / t.sum(), 600
    w = c[0] + c[1]
    for _ in range(4):
        if strat:
            a, b = rng.binomial(n // 2, c[0] / w, 20000) / (n // 2), rng.binomial(n // 2, c[2] / (1 - w), 20000) / (n // 2)
            k = cca.stats(np.stack([w * a, w * (1 - a), (1 - w) * b, (1 - w) * (1 - b)], -1))["kappa"]
        else:
            k = cca.stats(rng.multinomial(n, c, 20000))["kappa"]
        lo, hi = np.nanpercentile(k, [2.5, 97.5])
        n = max(20, int(n * ((hi - lo) / 2 / target) ** 2))
    return n


if __name__ == "__main__":
    pd.set_option("display.width", 160)
    labels, first, second = load()
    a = people(labels, first, second).sort_values("kappa", ascending=False)
    print(len(first), "comments with two raters")
    print(a.round(3).to_string(index=False))
    print("always-no agrees more often than a second person on", int((a.always_no > a.agreement).sum()), "of", len(a))
    # the same test in another form: 2 * both > one, or a yes confirmed more often than not
    assert ((a.always_no > a.agreement) == (a.confirmed < .5)).all()
    print("a yes from one person is confirmed by the other more often than not on",
          ", ".join(a.label[a.confirmed > .5]))
    ranks = a.drop(columns="label").rank()
    print("rank correlation with prevalence: agreement %.2f, kappa %.2f"
          % (ranks.agreement.corr(ranks.prev), ranks.kappa.corr(ranks.prev)))
    b = model(labels, first, second)
    print(b.round(3).to_string(index=False))
    a.to_csv("people.csv", index=False)
    b.to_csv("model.csv", index=False)
