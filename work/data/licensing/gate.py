import re
from hashlib import sha256

ORDER = ["ADMIT", "HOLD", "BLOCK"]
COPYRIGHT = re.compile(r"\s*copyright\s*(\(c\)|©|\d{4})", re.I)
digest = lambda s: sha256(s.encode()).hexdigest()

def fingerprint(text):
    """Hash the terms, ignoring layout, case and copyright lines."""
    lines = [l for l in text.splitlines() if not COPYRIGHT.match(l)]
    words = re.findall(r"[a-z0-9$%.]+", " ".join(lines).lower())
    return digest(" ".join(w.strip(".") for w in words))

def review(repo, use, hub, reviewed, standard):
    """reviewed: fingerprint -> rule(use).  standard: tag -> full text."""
    chain, queue = {}, [repo]
    while queue:
        name = queue.pop()
        if name in chain:                  # merges can share a parent
            continue
        card = hub.card(name)              # commit, tag, parents
        text = hub.licence_text(name, card["commit"])
        source = "file" if text else "tag"
        text = text or standard.get(card["tag"])
        rule = reviewed.get(fingerprint(text)) if text else None
        verdict, duties = rule(use) if rule else ("HOLD", ["read the terms"])
        chain[name] = {**card, "source": source, "verdict": verdict,
                       "sha256": digest(text) if text else None,
                       "duties": duties}
        queue += card["parents"]
    verdict = max((c["verdict"] for c in chain.values()), key=ORDER.index)
    duties = sorted({d for c in chain.values() for d in c["duties"]})
    return verdict, duties, chain
