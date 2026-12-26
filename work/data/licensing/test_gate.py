"""Run with: python3 test_gate.py"""
import csv
import unittest
from collections import Counter
from pathlib import Path

from gate import digest, fingerprint as fp, review

HERE = Path(__file__).parent


def text(name):
    return (HERE / "licences" / f"{name}.txt").read_bytes().decode("utf-8")


MIT, APACHE, K2 = text("mit-deepseek-v3-0324"), text("apache-2.0"), text("kimi-k2")

# name: (tag, parents, licence text). Short strings stand in for bespoke licences.
MODELS = {
    "qwen": ("apache-2.0", [], APACHE),
    "nemotron": ("other", [], "OPENMDW"),
    "m27": ("other", [], "NON-COMMERCIAL"),
    "quantised": ("mit", ["m27"], None),
    "k3": ("other", [], "K3"),
    "self-parent": ("apache-2.0", ["self-parent"], APACHE),
    "merge": ("other", ["qwen", "m27"], APACHE),
    "grandchild": ("apache-2.0", ["quantised"], None),
    "no-tag": (None, [], None),
    "unread": ("other", [], "A NEW TEXT"),
    "ms": ("mit", [], text("mit-florence-2-large")),
    "k2": ("other", [], K2),
    "hunyuan": ("other", [], "HUNYUAN"),
    "two-parents": ("mit", ["k2", "hunyuan"], None),
}


class Hub:
    def card(self, name):
        tag, parents, _ = MODELS[name]
        return {"commit": "c0", "tag": tag, "parents": parents}

    def licence_text(self, name, commit):
        return MODELS[name][2]


keep = lambda use: ("ADMIT", ["keep the licence text"])
REVIEWED = {
    fp(APACHE): keep,
    fp(MIT): keep,
    fp(text("mit-florence-2-large")): keep,
    fp("OPENMDW"): keep,
    fp("NON-COMMERCIAL"): lambda use: ("BLOCK", ["get written authorisation"]),
    fp("K3"): lambda use: ("HOLD", ["sign an agreement"]) if use == "model-api" else ("ADMIT", []),
    fp(K2): lambda use: ("ADMIT", ["show the model name"]),
    fp("HUNYUAN"): lambda use: ("ADMIT", ["not in the EU, UK or South Korea"]),
}
STANDARD = {"mit": MIT, "apache-2.0": APACHE}

CASES = [
    ("permissive base model", "qwen", "model-api", "ADMIT"),
    ("permissive licence behind the tag other", "nemotron", "model-api", "ADMIT"),
    ("mislabelled copy of a restricted parent", "quantised", "model-api", "BLOCK"),
    ("hosting clause, model sold as an API", "k3", "model-api", "HOLD"),
    ("hosting clause, internal use", "k3", "internal", "ADMIT"),
    ("card that names itself as parent", "self-parent", "product", "ADMIT"),
    ("merge with one restricted parent", "merge", "product", "BLOCK"),
    ("restriction two steps up", "grandchild", "product", "BLOCK"),
    ("no file and no tag", "no-tag", "product", "HOLD"),
    ("text that has not been reviewed", "unread", "product", "HOLD"),
    ("second MIT version", "ms", "product", "ADMIT"),
    ("two parents with different duties", "two-parents", "product", "ADMIT"),
]


class GateCases(unittest.TestCase):
    def test_cases(self):
        self.assertEqual(len(CASES), 12)
        for title, name, use, expected in CASES:
            with self.subTest(title):
                self.assertEqual(review(name, use, Hub(), REVIEWED, STANDARD)[0], expected)

    def test_duties_add_up(self):
        duties = review("two-parents", "product", Hub(), REVIEWED, STANDARD)[1]
        self.assertIn("show the model name", duties)
        self.assertIn("not in the EU, UK or South Korea", duties)


class Fingerprints(unittest.TestCase):
    def test_eleven_mit_files(self):
        files = [text(p.stem) for p in sorted((HERE / "licences").glob("mit-*.txt"))]
        self.assertEqual(len(files), 11)
        self.assertEqual(len({digest(t) for t in files}), 7)
        self.assertEqual(len({fp(t) for t in files}), 2)

    def test_added_clause_changes_the_fingerprint(self):
        self.assertEqual(len({fp(MIT), fp(K2), fp(text("kimi-k2.5"))}), 3)


class Derivatives(unittest.TestCase):
    def test_counts(self):
        rows = list(csv.DictReader((HERE / "m27-derivatives.csv").read_text().splitlines()))
        tags = Counter(r["declared_licence"] for r in rows)
        self.assertEqual(len(rows), 141)
        self.assertEqual(tags["mit"] + tags["apache-2.0"], 15)
        self.assertEqual(tags["none declared"], 9)


if __name__ == "__main__":
    unittest.main()
